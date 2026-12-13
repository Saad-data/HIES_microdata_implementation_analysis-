"""
RQ3: where does the private-public spending difference come from?

Estimator
  Cross-fitted augmented inverse-probability weighting (AIPW, double machine
  learning). For each component k and record i:

      psi_ik = g_k(1,x) - g_k(0,x)
               + A (Y_k - g_k(1,x)) / e(x) - (1-A) (Y_k - g_k(0,x)) / (1-e(x))

  where A = 1 for a private provider, e(x) = P(private | x, illness, pathway),
  and g_k is the expected spending on component k. The adjusted gap for an
  illness-pathway cell is the survey-weighted mean of psi_ik in that cell.

  The total gap is defined as the sum of the component gaps, so component
  contributions add to 100% by construction. A separately modelled total gap
  is reported as a check.

Nuisance models
  Gradient-boosted trees (scikit-learn HistGradientBoosting), Poisson loss for
  spending (handles skew and zeros), log loss for provider choice. Five folds
  grouped by PSU, so no cluster is in both training and prediction folds.

Inference
  psi is treated as a fixed score after cross-fitting (the DML result), and
  its design-based variance uses the Taylor linearisation in svy.py with all
  PSUs, strata and centred singleton strata.

Sensitivity to unobserved confounding (e.g. illness severity)
  Chernozhukov, Cinelli, Newey, Sharma & Syrgkanis (2022), "Long story short:
  omitted variable bias in causal machine learning". For a confounder that
  explains a share cf_y of the residual variation in spending and a share
  cf_d of the variation in the Riesz representer, the bias is bounded by
      |bias| <= S * sqrt(cf_y * cf_d / (1 - cf_d)),  S^2 = E[(Y-g)^2] E[alpha^2].
  The robustness value RV is the cf_y = cf_d that would bring the gap to zero
  (RV) or bring the CI to include zero (RV_ci).

Language: the gap is an adjusted difference between people whose main
provider was private and people whose main provider was public. It is not
the effect of switching provider.

Outputs
  04_tables/rq3_gap_decomposition.csv     one row per cell x component
  04_tables/rq3_gap_cells.csv             one row per cell: totals, checks, overlap, RV
  05_figures/rq3_gap_decomposition.png
  05_figures/rq3_overlap.png
  06_logs/rq3_dml_gap.log
  02_work/rq3_aipw_records.csv            record scores for validate_eval.py
"""

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

import oope_config as C
from svy import Design

COMPS = C.COMPONENTS + ["c_unalloc"]
REG_PARAMS = dict(loss="poisson", learning_rate=0.05, max_iter=400, max_leaf_nodes=15,
                  min_samples_leaf=40, l2_regularization=1.0, early_stopping=True,
                  validation_fraction=0.15, n_iter_no_change=30)
CLF_PARAMS = dict(learning_rate=0.05, max_iter=400, max_leaf_nodes=15, min_samples_leaf=40,
                  l2_regularization=1.0, early_stopping=True, validation_fraction=0.15,
                  n_iter_no_change=30)

def load():
    m = pd.read_stata(C.MASTER, convert_categoricals=False)
    r = pd.read_stata(C.ROSTER, convert_categoricals=False)
    all_psus = (r[[C.PSU, C.STRATUM]].drop_duplicates()
                .rename(columns={C.PSU: "psu", C.STRATUM: "stratum"}))
    if "cons_q_nonhealth" not in m.columns:
        q = pd.read_stata(C.HH_QUINTILES, convert_categoricals=False)[["hhcode", "cons_q_nonhealth"]]
        m = m.merge(q, on="hhcode", how="left", validate="m:1")
    if "ageband" not in m.columns:
        C.add_ageband(m)
    comp_sum = m[C.COMPONENTS].fillna(0).sum(axis=1)
    m["c_unalloc"] = (m[C.TOTAL] - comp_sum).clip(lower=0)
    for c in C.COMPONENTS:
        m[c] = m[c].fillna(0)
    return m, all_psus

def encode(df, cat_cols, num_cols):
    """Integer-code categoricals for HistGradientBoosting; missing stays NaN."""
    X = pd.DataFrame(index=df.index)
    for c in cat_cols:
        codes, _ = pd.factorize(df[c], sort=True)
        X[c] = np.where(codes < 0, np.nan, codes).astype(float)
    for c in num_cols:
        X[c] = df[c].astype(float)
    mask = [True] * len(cat_cols) + [False] * len(num_cols)
    return X, mask

def robustness_value(theta, S):
    if not np.isfinite(theta) or S <= 0:
        return np.nan
    k = theta ** 2 / S ** 2
    return float((-k + np.sqrt(k ** 2 + 4 * k)) / 2)

def main():
    C.require_real_unlock("rq3_dml_gap.py")
    C.ensure_dirs()
    lines = []

    def log(s):
        print(s)
        lines.append(s)

    m, all_psus = load()
    des = Design(m[C.PSU], m[C.STRATUM], m[C.WEIGHT], all_psus, singleunit="centered")
    log(f"design: {des.describe()}")

    a_mask = ((m["primary_sample"] == 1) & m["disease"].isin(list(C.FOCAL))
              & m["provider_sector"].isin([0, 1]) & m["care_path"].isin([1, 2]))
    d = m.loc[a_mask].copy()
    missing_cov = d[C.RQ3_COVARIATES_CAT + C.RQ3_COVARIATES_NUM].isna().any(axis=1)
    log(f"analysis records (focal illnesses, inpatient/outpatient): {len(d):,}; "
        f"with a missing covariate (kept, trees handle NaN): {int(missing_cov.sum())}")
    d["cell"] = d["disease"].astype(int) * 10 + d["care_path"].astype(int)

    cat_cols = C.RQ3_COVARIATES_CAT + ["cell"]
    X, catmask = encode(d, cat_cols, C.RQ3_COVARIATES_NUM)
    A = d["provider_sector"].to_numpy(int)
    groups = d[C.PSU].to_numpy()
    folds = list(GroupKFold(n_splits=C.N_FOLDS).split(X, A, groups))

    # Propensity
    e = np.zeros(len(d))
    for tr, te in folds:
        clf = HistGradientBoostingClassifier(categorical_features=catmask, random_state=C.SEED,
                                             **CLF_PARAMS)
        clf.fit(X.iloc[tr], A[tr])
        e[te] = clf.predict_proba(X.iloc[te])[:, 1]
    auc = roc_auc_score(A, e)
    lo, hi = C.PROPENSITY_CLIP
    clipped = (e < lo) | (e > hi)
    log(f"propensity AUC (out of fold): {auc:.3f}; records clipped to [{lo}, {hi}]: {int(clipped.sum())}")
    e_c = np.clip(e, lo, hi)
    d["e_hat"] = e

    # Outcomes
    XA = X.copy()
    XA["A"] = A.astype(float)
    catmask_A = catmask + [True]
    psi = {}
    g_obs = {}
    for k in COMPS + [C.TOTAL]:
        y = d[k].to_numpy(float)
        g1 = np.zeros(len(d))
        g0 = np.zeros(len(d))
        for tr, te in folds:
            if y[tr].sum() <= 0:
                continue
            reg = HistGradientBoostingRegressor(categorical_features=catmask_A,
                                                random_state=C.SEED, **REG_PARAMS)
            reg.fit(XA.iloc[tr], y[tr])
            x1 = XA.iloc[te].copy(); x1["A"] = 1.0
            x0 = XA.iloc[te].copy(); x0["A"] = 0.0
            g1[te] = reg.predict(x1)
            g0[te] = reg.predict(x0)
        psi[k] = g1 - g0 + A * (y - g1) / e_c - (1 - A) * (y - g0) / (1 - e_c)
        g_obs[k] = np.where(A == 1, g1, g0)
    psi_sum = np.sum([psi[k] for k in COMPS], axis=0)
    g_sum = np.sum([g_obs[k] for k in COMPS], axis=0)
    alpha = A / e_c - (1 - A) / (1 - e_c)

    # record-level scores for validate_eval.py (balance, overlap, nuisance fit)
    rec = d[["hhcode", "s3dq03", C.PSU, C.STRATUM, C.WEIGHT, "disease", "care_path", "cell",
             "provider_sector"] + C.RQ3_COVARIATES_CAT + C.RQ3_COVARIATES_NUM + COMPS + [C.TOTAL]].copy()
    rec["e_hat"] = e
    for k in COMPS + [C.TOTAL]:
        rec[f"g_{k}"] = g_obs[k]
        rec[f"psi_{k}"] = psi[k]
    rec.to_csv(C.WORK / "rq3_aipw_records.csv", index=False)

    # Cell estimates
    n_full = len(m)
    pos = np.flatnonzero(a_mask.to_numpy())

    def full(v):
        out = np.zeros(n_full)
        out[pos] = v
        return out

    w_cell = d[C.WEIGHT].to_numpy(float)
    tcrit = stats.t.ppf(0.975, des.df)
    comp_rows, cell_rows = [], []
    for code, path in C.DECOMPOSE_CELLS:
        in_cell = ((d["disease"] == code) & (d["care_path"] == path)).to_numpy()
        dom = full(in_cell.astype(float))
        name = f"{C.FOCAL[code]} / {C.CARE[path]}"
        n_pri = int((A[in_cell] == 1).sum())
        n_pub = int((A[in_cell] == 0).sum())
        if n_pri < 20 or n_pub < 20:
            log(f"{name}: skipped, {n_pri} private and {n_pub} public records")
            continue

        tot = des.mean(full(psi_sum), dom)
        chk = des.mean(full(psi[C.TOTAL]), dom)
        y_tot = d[C.TOTAL].to_numpy(float)
        dom_full = dom.astype(bool)
        pri = dom_full & (m["provider_sector"].to_numpy() == 1)
        pub = dom_full & (m["provider_sector"].to_numpy() == 0)
        raw = (des.mean(m[C.TOTAL].to_numpy(float), pri)["estimate"]
               - des.mean(m[C.TOTAL].to_numpy(float), pub)["estimate"])

        wc = w_cell[in_cell]
        sigma2 = np.average((y_tot[in_cell] - g_sum[in_cell]) ** 2, weights=wc)
        nu2 = np.average(alpha[in_cell] ** 2, weights=wc)
        S = float(np.sqrt(sigma2 * nu2))
        theta = tot["estimate"]
        theta_ci = max(abs(theta) - tcrit * tot["se"], 0.0)
        cell_rows.append({
            "cell": name, "disease_code": code, "care_path": path,
            "records": int(in_cell.sum()), "private": n_pri, "public": n_pub,
            "clipped_propensity": int(clipped[in_cell].sum()),
            "e_min_private": float(e[in_cell & (A == 1)].min()),
            "e_max_public": float(e[in_cell & (A == 0)].max()),
            "raw_gap_rs": raw,
            "gap_rs": theta, "gap_lo": tot["ci_low"], "gap_hi": tot["ci_high"],
            "gap_direct_total_model_rs": chk["estimate"],
            "gap_direct_lo": chk["ci_low"], "gap_direct_hi": chk["ci_high"],
            "sens_S": S, "RV": robustness_value(theta, S),
            "RV_ci": robustness_value(theta_ci, S) if theta_ci > 0 else 0.0,
            **{f"bias_bound_cf{int(cf*100):02d}": S * np.sqrt(cf * cf / (1 - cf))
               for cf in (0.01, 0.02, 0.05, 0.10)},
        })
        log(f"{name:34s} raw {raw:>9,.0f}  adjusted {theta:>9,.0f} "
            f"[{tot['ci_low']:,.0f}, {tot['ci_high']:,.0f}]  direct {chk['estimate']:>9,.0f}  "
            f"RV {cell_rows[-1]['RV']:.3f}")

        for k in COMPS:
            ck = des.mean(full(psi[k]), dom)
            share = des.ratio(full(psi[k]), full(psi_sum), dom)
            yk = d[k].to_numpy(float)
            s2k = np.average((yk[in_cell] - g_obs[k][in_cell]) ** 2, weights=wc)
            Sk = float(np.sqrt(s2k * nu2))
            comp_rows.append({
                "cell": name, "component": C.COMPONENT_LABELS[k], "variable": k,
                "gap_rs": ck["estimate"], "gap_lo": ck["ci_low"], "gap_hi": ck["ci_high"],
                "contribution": share["estimate"], "contribution_lo": share["ci_low"],
                "contribution_hi": share["ci_high"], "RV": robustness_value(ck["estimate"], Sk),
            })

    comp_df = pd.DataFrame(comp_rows)
    cell_df = pd.DataFrame(cell_rows)
    comp_df.to_csv(C.TABLES / "rq3_gap_decomposition.csv", index=False)
    cell_df.to_csv(C.TABLES / "rq3_gap_cells.csv", index=False)
    # additivity check
    if not comp_df.empty:
        add = comp_df.groupby("cell")["gap_rs"].sum()
        diff = (add - cell_df.set_index("cell")["gap_rs"]).abs().max()
        log(f"additivity check, max |sum of component gaps - total gap|: Rs {diff:.6f}")

    # Figures
    if not cell_df.empty:
        fig, ax = plt.subplots(figsize=(10, 0.6 * len(cell_df) + 1.5))
        cells = cell_df["cell"].tolist()
        top = ["c_medicine", "c_doctor", "c_diagnostics", "c_surgery", "c_room",
               "c_admission", "c_transport"]
        colors = ["#7a1f2b", "#3f5f7f", "#5b7b4a", "#8c6d46", "#b0485a", "#7f9fbf", "#9cb88a"]
        pos_left = np.zeros(len(cells))
        neg_left = np.zeros(len(cells))
        for k, col in zip(top + ["rest"], colors + ["#9e9e9e"]):
            if k == "rest":
                v = np.array([comp_df[(comp_df["cell"] == c) & ~comp_df["variable"].isin(top)]
                              ["gap_rs"].sum() for c in cells])
                lab = "All other components"
            else:
                v = np.array([comp_df[(comp_df["cell"] == c) & (comp_df["variable"] == k)]
                              ["gap_rs"].sum() for c in cells])
                lab = C.COMPONENT_LABELS[k]
            left = np.where(v >= 0, pos_left, neg_left)
            ax.barh(cells, v, left=left, color=col, label=lab, height=0.6)
            pos_left += np.where(v >= 0, v, 0)
            neg_left += np.where(v < 0, v, 0)
        ax.errorbar(cell_df["gap_rs"], cells,
                    xerr=[cell_df["gap_rs"] - cell_df["gap_lo"], cell_df["gap_hi"] - cell_df["gap_rs"]],
                    fmt="o", color="black", ms=4, capsize=3, label="Total gap, 95% CI")
        ax.axvline(0, color="black", lw=0.8)
        ax.invert_yaxis()
        ax.set_xlabel("Adjusted private minus public spending per record (Rs)")
        ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        fig.tight_layout()
        fig.savefig(C.FIGURES / "rq3_gap_decomposition.png", dpi=200)
        plt.close(fig)

        ncol = 4
        nrow = int(np.ceil(len(cell_df) / ncol))
        fig, axes = plt.subplots(nrow, ncol, figsize=(3.2 * ncol, 2.4 * nrow), squeeze=False)
        for ax, (_, r) in zip(axes.flat, cell_df.iterrows()):
            ic = ((d["disease"] == r["disease_code"]) & (d["care_path"] == r["care_path"])).to_numpy()
            bins = np.linspace(0, 1, 26)
            ax.hist(e[ic & (A == 0)], bins=bins, alpha=0.6, color="#3f5f7f", label="Public")
            ax.hist(e[ic & (A == 1)], bins=bins, alpha=0.6, color="#7a1f2b", label="Private")
            ax.set_title(r["cell"], fontsize=8)
            ax.axvline(lo, ls=":", color="k", lw=0.7)
            ax.axvline(hi, ls=":", color="k", lw=0.7)
        for ax in list(axes.flat)[len(cell_df):]:
            ax.axis("off")
        axes.flat[0].legend(fontsize=7, frameon=False)
        fig.supxlabel("Cross-fitted probability of private provider")
        fig.tight_layout()
        fig.savefig(C.FIGURES / "rq3_overlap.png", dpi=200)
        plt.close(fig)

    (C.LOGS / "rq3_dml_gap.log").write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
