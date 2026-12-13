"""
Validation and evaluation suite for the HIES 2024-25 OOPE analysis.

Stages
  --stage glm   (default) Only the gamma model, whose outputs are already
                declared as seen. Safe to run before registration.
  --stage all --confirm-registered
                Everything below. Run only after the analysis plan is
                registered on OSF; it reads RQ1-RQ4 outputs.

Part B  Gamma-log GLM (Manning & Mullahy 2001 battery, design-based)
        B1 modified Park test (variance family)
        B2 Pregibon link test (eta-hat squared)
        B3 Pearson correlation test (raw residual vs fitted)
        B4 modified Hosmer-Lemeshow test (mean residual by decile of fitted)
        B5 cross-validated family comparison, 5 PSU-grouped folds:
           gamma-log, Poisson-log, OLS on levels, log-OLS with smearing
        B6 linearised PSU influence on each pre-specified cell gap
Part A  Design diagnostics for RQ1 and RQ2 estimates: SE, relative SE,
        design effect, Kish weighting effect, effective n, centred vs scaled
        singleton SE, reliability flag (RSE > 30% unreliable, 20-30% caution)
Part C  AIPW (RQ3 decomposition): covariate balance before and after
        inverse-probability weighting (standardised mean differences),
        effective sample size by arm, overlap, out-of-fold fit of each
        nuisance model, agreement between AIPW and the GLM by cell
Part D  Targeting models (RQ4): AUC, PR-AUC, Brier and Brier skill score,
        calibration-in-the-large and calibration slope, expected calibration
        error, operating characteristics at 20% enrolment, and paired PSU
        bootstrap CIs for Tier B - Tier A and model - PMT differences
Report  06_logs/validation_report.md collecting every parameter, plus tables
        in 04_tables/val_*.csv and figures in 05_figures/val_*.png

Needs from the analysis scripts (stage all): rq3_aipw_records.csv and
rq4_oof_predictions.csv in 02_work, rq3_gap_cells.csv and rq3_glm_cells.csv
(or rq3_glm_check_cells.csv) in 04_tables.
"""

import argparse

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import GroupKFold

import oope_config as C
import rq3_glm_check as G
from svy import Design

BUDGET = 0.20
N_BOOT = 300
REPORT = []


def say(s=""):
    print(s, flush=True)
    REPORT.append(s)


def md_table(df, floatfmt="{:,.3f}"):
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    for r in df.astype(object).itertuples(index=False):
        cells = []
        for v in r:
            if isinstance(v, (float, np.floating)):
                cells.append("" if np.isnan(v) else floatfmt.format(v))
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def wald_f(b, V, df):
    """Design-adjusted Wald F for H0: b = 0 (Stata's adjusted F)."""
    k = len(b)
    W = float(b @ np.linalg.solve(V, b))
    F = (df - k + 1) / (df * k) * W
    return F, k, df - k + 1, float(stats.f.sf(F, k, df - k + 1))


# =================================================================== setup
def load_glm_domain():
    m = pd.read_stata(C.MASTER, convert_categoricals=False)
    r = pd.read_stata(C.ROSTER, convert_categoricals=False)
    all_psus = (r[[C.PSU, C.STRATUM]].drop_duplicates()
                .rename(columns={C.PSU: "psu", C.STRATUM: "stratum"}))
    if "cons_q_nonhealth" not in m.columns:
        q = pd.read_stata(C.HH_QUINTILES, convert_categoricals=False)[["hhcode", "cons_q_nonhealth"]]
        m = m.merge(q, on="hhcode", how="left", validate="m:1")
    C.add_ageband(m)
    base = ((m["primary_sample"] == 1) & m["disease"].isin(list(C.FOCAL))
            & m["provider_sector"].isin([0, 1]) & m["care_path"].isin([1, 2]) & (m[C.TOTAL] > 0))
    dom = (base & m[G.COVS_CAT + ["hhsize"]].notna().all(axis=1)).to_numpy()
    return m, all_psus, dom


class Lin:
    """Linearised variance for domain-level scores, using the full design."""

    def __init__(self, m, all_psus, dom, singleunit="centered"):
        self.des = Design(m[C.PSU], m[C.STRATUM], m[C.WEIGHT], all_psus, singleunit=singleunit)
        self.pos = np.flatnonzero(dom)
        self.n = len(m)
        self.wfull = m[C.WEIGHT].to_numpy(float)

    def _full(self, U):
        U = np.asarray(U, float)
        Z = np.zeros((self.n,) + U.shape[1:])
        Z[self.pos] = U
        return Z * (self.wfull[:, None] if Z.ndim == 2 else self.wfull)

    def se(self, u):
        return float(np.sqrt(self.des.variance_of_scores(self._full(u))))

    def cov(self, U):
        return self.des.covariance_of_scores(self._full(U))

    @property
    def df(self):
        return self.des.df


def wls_if(Z, y, w):
    """Weighted least squares and its influence matrix (sum w*IF = b - beta)."""
    A = (Z * w[:, None]).T @ Z
    b = np.linalg.solve(A, (Z * w[:, None]).T @ y)
    IF = (Z * (y - Z @ b)[:, None]) @ np.linalg.inv(A)
    return b, IF


def fit_family(X, y, w, family):
    if family == "gamma_log":
        b, _ = G.irls_gamma_log(X, y, w)
        return lambda Xn: np.exp(Xn @ b)
    if family == "poisson_log":
        b = np.linalg.lstsq(X * np.sqrt(w)[:, None], np.log(y) * np.sqrt(w), rcond=None)[0]
        for _ in range(200):
            eta = X @ b
            mu = np.exp(eta)
            z = eta + (y - mu) / mu
            ww = w * mu
            b_new = np.linalg.lstsq(X * np.sqrt(ww)[:, None], z * np.sqrt(ww), rcond=None)[0]
            if np.max(np.abs(b_new - b)) < 1e-9:
                b = b_new
                break
            b = b_new
        return lambda Xn: np.exp(Xn @ b)
    if family == "ols_levels":
        b = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
        return lambda Xn: Xn @ b
    if family == "log_ols_smearing":
        ly = np.log(y)
        b = np.linalg.lstsq(X * np.sqrt(w)[:, None], ly * np.sqrt(w), rcond=None)[0]
        smear = np.average(np.exp(ly - X @ b), weights=w)
        return lambda Xn: np.exp(Xn @ b) * smear
    raise ValueError(family)


# ================================================================ Part B
def part_b(m, all_psus, dom):
    say("## B. Gamma-log GLM diagnostics\n")
    lin = Lin(m, all_psus, dom)
    tc = stats.t.ppf(0.975, lin.df)
    d = m.loc[dom].copy()
    levels = {c: sorted(d[c].unique()) for c in G.COVS_CAT}
    Xdf = G.design_matrix(d, d["provider_sector"], levels)
    X = Xdf.to_numpy()
    y = d[C.TOTAL].to_numpy(float)
    w = d[C.WEIGHT].to_numpy(float)
    b, it = G.irls_gamma_log(X, y, w)
    eta = X @ b
    mu = np.exp(eta)
    A = (X * w[:, None]).T @ X
    IFb = (X * ((y - mu) / mu)[:, None]) @ np.linalg.inv(A)
    say(f"Domain {len(d):,} records; {X.shape[1]} parameters; IRLS iterations {it}; "
        f"design {lin.des.describe()}\n")
    rows = []

    # B1 Park
    lr2 = np.log(np.maximum((y - mu) ** 2, 1e-8))
    Zp = np.column_stack([np.ones_like(mu), np.log(mu)])
    g, IFg = wls_if(Zp, lr2, w)
    se = lin.se(IFg[:, 1])
    rows.append({"test": "B1 modified Park: lambda", "estimate": g[1], "ci_low": g[1] - tc * se,
                 "ci_high": g[1] + tc * se, "p_value": np.nan,
                 "reading": "1 Poisson, 2 gamma, 3 inverse Gaussian"})

    # B2 Pregibon link test: gamma-log fit of y on [1, eta, eta^2]
    Zl = np.column_stack([np.ones_like(eta), eta, eta ** 2])
    bl, _ = G.irls_gamma_log(Zl, y, w)
    mul = np.exp(Zl @ bl)
    Al = (Zl * w[:, None]).T @ Zl
    IFl = (Zl * ((y - mul) / mul)[:, None]) @ np.linalg.inv(Al)
    se = lin.se(IFl[:, 2])
    rows.append({"test": "B2 Pregibon link test: eta-hat squared", "estimate": bl[2],
                 "ci_low": bl[2] - tc * se, "ci_high": bl[2] + tc * se,
                 "p_value": 2 * stats.t.sf(abs(bl[2] / se), lin.df),
                 "reading": "p > 0.05: no evidence against the log link"})

    # B3 Pearson correlation test: slope of raw residual on fitted value
    res = y - mu
    Zc = np.column_stack([np.ones_like(mu), mu])
    gc, IFc = wls_if(Zc, res, w)
    se = lin.se(IFc[:, 1])
    rows.append({"test": "B3 Pearson test: slope of residual on fitted", "estimate": gc[1],
                 "ci_low": gc[1] - tc * se, "ci_high": gc[1] + tc * se,
                 "p_value": 2 * stats.t.sf(abs(gc[1] / se), lin.df),
                 "reading": "p > 0.05: residuals not related to fitted values"})

    # B4 modified Hosmer-Lemeshow: weighted deciles of fitted values
    order = np.argsort(mu)
    cw = np.cumsum(w[order]) / w.sum()
    dec = np.empty(len(mu), int)
    dec[order] = np.minimum((cw * 10).astype(int), 9)
    D = np.eye(10)[dec]
    Wd = (D * w[:, None]).sum(0)
    mres = (D * (w * res)[:, None]).sum(0) / Wd
    IFh = D * (res[:, None] - mres[None, :]) / Wd[None, :]
    Vh = lin.cov(IFh)
    F, k1, k2, p = wald_f(mres, Vh, lin.df)
    rows.append({"test": "B4 modified Hosmer-Lemeshow (10 deciles), F", "estimate": F,
                 "ci_low": np.nan, "ci_high": np.nan, "p_value": p,
                 "reading": f"F({k1}, {k2}); p > 0.05: no systematic misfit by decile"})
    hl = pd.DataFrame({"decile": np.arange(1, 11), "mean_fitted": (D * (w * mu)[:, None]).sum(0) / Wd,
                       "mean_observed": (D * (w * y)[:, None]).sum(0) / Wd, "mean_residual": mres,
                       "se": np.sqrt(np.diag(Vh)), "records": D.sum(0).astype(int)})
    hl.to_csv(C.TABLES / "val_b4_hosmer_lemeshow.csv", index=False)

    tests = pd.DataFrame(rows)
    tests.to_csv(C.TABLES / "val_b_glm_tests.csv", index=False)
    say(md_table(tests, "{:,.4f}"))
    say("\nMean residual by decile of fitted spending (B4):\n")
    say(md_table(hl, "{:,.1f}"))

    # B5 cross-validated family comparison
    folds = list(GroupKFold(n_splits=C.N_FOLDS).split(X, y, d[C.PSU].to_numpy()))
    fams = ["gamma_log", "poisson_log", "ols_levels", "log_ols_smearing"]
    preds = {f: np.zeros(len(y)) for f in fams}
    for tr, te in folds:
        for f in fams:
            preds[f][te] = fit_family(X[tr], y[tr], w[tr], f)(X[te])
    cv = []
    for f in fams:
        e = y - preds[f]
        dbias = [(w[dec == j] * e[dec == j]).sum() / Wd[j] for j in range(10)]
        cv.append({"family": f,
                   "rmse_rs": np.sqrt(np.average(e ** 2, weights=w)),
                   "mae_rs": np.average(np.abs(e), weights=w),
                   "mean_bias_rs": np.average(e, weights=w),
                   "max_abs_decile_bias_rs": np.max(np.abs(dbias)),
                   "negative_predictions": int((preds[f] < 0).sum())})
    cvdf = pd.DataFrame(cv)
    cvdf.to_csv(C.TABLES / "val_b5_family_cv.csv", index=False)
    say("\nB5. Out-of-fold prediction error by model family (5 PSU-grouped folds):\n")
    say(md_table(cvdf, "{:,.1f}"))

    # B6 linearised PSU influence on cell gaps
    X1 = G.design_matrix(d, pd.Series(1, index=d.index), levels).to_numpy()
    X0 = G.design_matrix(d, pd.Series(0, index=d.index), levels).to_numpy()
    mu1, mu0 = np.exp(X1 @ b), np.exp(X0 @ b)
    infl = []
    psu_of = d[C.PSU].to_numpy()
    for code, p, pre in G.CELLS:
        if not pre:
            continue
        cell = ((d["disease"] == code) & (d["care_path"] == p)).to_numpy().astype(float)
        W = (w * cell).sum()
        E1, E0 = (w * cell * mu1).sum() / W, (w * cell * mu0).sum() / W
        G1 = (X1 * (w * cell * mu1)[:, None]).sum(0) / W
        G0 = (X0 * (w * cell * mu0)[:, None]).sum(0) / W
        u = cell * (mu1 - E1 - (mu0 - E0)) / W + IFb @ (G1 - G0)
        se = lin.se(u)
        t = pd.Series(w * u).groupby(psu_of).sum()
        top = t.abs().sort_values(ascending=False).head(5)
        for psu, val in top.items():
            infl.append({"cell": f"{C.FOCAL[code]} / {C.CARE[p]}", "psu": psu,
                         "influence_rs": float(t[psu]), "influence_in_se": float(t[psu] / se),
                         "gap_rs": E1 - E0, "gap_se": se,
                         "records_in_cell_in_psu": int(cell[psu_of == psu].sum())})
    inf = pd.DataFrame(infl)
    inf.to_csv(C.TABLES / "val_b6_psu_influence.csv", index=False)
    worst = inf.loc[inf.groupby("cell")["influence_in_se"].apply(lambda s: s.abs().idxmax())]
    say("\nB6. Most influential PSU per cell (linearised change in the gap, in SE units; "
        "values above 1 deserve a look):\n")
    say(md_table(worst[["cell", "psu", "influence_rs", "influence_in_se", "records_in_cell_in_psu"]], "{:,.2f}"))

    # figures
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    ax = axes[0]
    ax.errorbar(hl["mean_fitted"], hl["mean_residual"], yerr=tc * hl["se"], fmt="o", color="#7a1f2b", capsize=3)
    ax.axhline(0, color="k", lw=0.7)
    ax.set_xscale("log")
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlabel("Mean fitted spending in decile (Rs, log scale)")
    ax.set_ylabel("Mean residual (Rs), 95% CI")
    ax.set_title("B4 calibration by decile", fontsize=9)
    ax = axes[1]
    ax.hexbin(np.log(mu), lr2, gridsize=40, cmap="Greys", mincnt=1)
    xs = np.linspace(np.log(mu).min(), np.log(mu).max(), 50)
    ax.plot(xs, g[0] + g[1] * xs, color="#7a1f2b")
    ax.set_xlabel("log fitted spending")
    ax.set_ylabel("log squared residual")
    ax.set_title(f"B1 Park test, lambda = {g[1]:.2f}", fontsize=9)
    ax = axes[2]
    ax.barh(cvdf["family"], cvdf["rmse_rs"], color="#3f5f7f")
    ax.set_xlabel("Out-of-fold weighted RMSE (Rs)")
    ax.set_title("B5 family comparison", fontsize=9)
    for a in axes:
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(C.FIGURES / "val_b_glm_diagnostics.png", dpi=200)
    plt.close(fig)


# ================================================================ Part A
def part_a(m, all_psus):
    say("\n## A. Design diagnostics for RQ1 and RQ2 estimates\n")
    comp_sum = m[C.COMPONENTS].fillna(0).sum(axis=1)
    y = m[C.TOTAL].fillna(0).to_numpy(float)
    w = m[C.WEIGHT].to_numpy(float)
    dc = Design(m[C.PSU], m[C.STRATUM], w, all_psus, singleunit="centered")
    ds = Design(m[C.PSU], m[C.STRATUM], w, all_psus, singleunit="scaled")
    srs = Design(np.arange(len(m)), np.zeros(len(m)), w)

    def row(label, est_fn, dom):
        rc, rs, r0 = est_fn(dc), est_fn(ds), est_fn(srs)
        n = int(dom.sum())
        wd = w[dom.astype(bool)]
        kish = 1 + (wd.std() / wd.mean()) ** 2 if n > 1 else np.nan
        deff = (rc["se"] / r0["se"]) ** 2 if r0["se"] > 0 else np.nan
        rse = rc["se"] / abs(rc["estimate"]) if rc["estimate"] else np.nan
        return {"estimate": label, "value": rc["estimate"], "se": rc["se"], "rse": rse,
                "deff": deff, "kish_weight_deff": kish, "records": n,
                "effective_n": n / deff if deff and deff > 0 else np.nan,
                "se_scaled_over_centred": rs["se"] / rc["se"],
                "flag": "unreliable" if rse > 0.30 else ("caution" if rse > 0.20 else "")}

    rows = []
    illness = (m["care_path"].isin([1, 2, 4]) & m["disease"].notna()).to_numpy()
    for code, name in {**C.FOCAL, **C.DESCRIPTIVE_ONLY}.items():
        dom = illness & (m["disease"].to_numpy() == code)
        num = y * (m["care_path"].to_numpy() != 1)
        rows.append(row(f"RQ1 share outside inpatient: {name}",
                        lambda des, dom=dom, num=num: des.ratio(num, y, dom), dom))
    prim = (m["primary_sample"] == 1).to_numpy()
    for code, name in {**C.FOCAL, **C.DESCRIPTIVE_ONLY}.items():
        for p in (2, 1):
            for s in (0, 1):
                dom = prim & (m["disease"].to_numpy() == code) & (m["care_path"].to_numpy() == p) \
                    & (m["provider_sector"].to_numpy() == s)
                if dom.sum() < 2:
                    continue
                lab = f"{name} / {C.CARE[p]} / {C.SECTOR[s]}"
                rows.append(row(f"RQ2 mean: {lab}", lambda des, dom=dom: des.mean(y, dom), dom))
                med = m["c_medicine"].fillna(0).to_numpy(float)
                rows.append(row(f"RQ2 medicine share: {lab}",
                                lambda des, dom=dom, med=med: des.ratio(med, y, dom), dom))
    t = pd.DataFrame(rows)
    t.to_csv(C.TABLES / "val_a_design_diagnostics.csv", index=False)
    say(f"{len(t)} estimates. Median design effect {t['deff'].median():.2f} "
        f"(IQR {t['deff'].quantile(.25):.2f}-{t['deff'].quantile(.75):.2f}); "
        f"flagged unreliable {int((t['flag'] == 'unreliable').sum())}, caution {int((t['flag'] == 'caution').sum())}; "
        f"scaled/centred SE ratio range {t['se_scaled_over_centred'].min():.3f}-{t['se_scaled_over_centred'].max():.3f}.\n")
    flagged = t[t["flag"] != ""]
    if not flagged.empty:
        say("Estimates with relative SE above 20%:\n")
        say(md_table(flagged[["estimate", "value", "rse", "deff", "records", "flag"]], "{:,.3f}"))


# ================================================================ Part C
def smd(x, a, wt):
    m1, m0 = np.average(x[a == 1], weights=wt[a == 1]), np.average(x[a == 0], weights=wt[a == 0])
    v1 = np.average((x[a == 1] - m1) ** 2, weights=wt[a == 1])
    v0 = np.average((x[a == 0] - m0) ** 2, weights=wt[a == 0])
    return m1, m0, v1, v0


def part_c():
    say("\n## C. AIPW decomposition diagnostics (RQ3)\n")
    rec = pd.read_csv(C.WORK / "rq3_aipw_records.csv")
    A = rec["provider_sector"].to_numpy(int)
    w = rec[C.WEIGHT].to_numpy(float)
    e = rec["e_hat"].to_numpy(float)
    ec = np.clip(e, *C.PROPENSITY_CLIP)
    ipw = w * (A / ec + (1 - A) / (1 - ec))
    say(f"Propensity: out-of-fold AUC {roc_auc_score(A, e, sample_weight=w):.3f}; "
        f"records outside [0.1, 0.9]: {int(((e < 0.1) | (e > 0.9)).sum())}; "
        f"clipped to {C.PROPENSITY_CLIP}: {int(((e < C.PROPENSITY_CLIP[0]) | (e > C.PROPENSITY_CLIP[1])).sum())}\n")

    cov_cols = []
    Xc = pd.DataFrame(index=rec.index)
    for c in C.RQ3_COVARIATES_CAT:
        for lev in sorted(rec[c].dropna().unique()):
            Xc[f"{c}={lev:g}"] = (rec[c] == lev).astype(float)
    for c in C.RQ3_COVARIATES_NUM:
        Xc[c] = rec[c].astype(float).fillna(rec[c].median())
    cov_cols = list(Xc.columns)

    bal_rows, cell_rows, love = [], [], {}
    for code, path in C.DECOMPOSE_CELLS:
        ic = ((rec["disease"] == code) & (rec["care_path"] == path)).to_numpy()
        if (A[ic] == 1).sum() < 20 or (A[ic] == 0).sum() < 20:
            continue
        name = f"{C.FOCAL[code]} / {C.CARE[path]}"
        raw_s, adj_s = [], []
        for c in cov_cols:
            x = Xc[c].to_numpy()[ic]
            m1, m0, v1, v0 = smd(x, A[ic], w[ic])
            sd = np.sqrt((v1 + v0) / 2)
            a1, a0, _, _ = smd(x, A[ic], ipw[ic])
            raw = (m1 - m0) / sd if sd > 0 else 0.0
            adj = (a1 - a0) / sd if sd > 0 else 0.0
            raw_s.append(raw)
            adj_s.append(adj)
            bal_rows.append({"cell": name, "covariate": c, "smd_raw": raw, "smd_weighted": adj})
        love[name] = (np.array(raw_s), np.array(adj_s))
        ess = {}
        for arm in (0, 1):
            ww = ipw[ic & (A == arm)]
            ess[arm] = ww.sum() ** 2 / (ww ** 2).sum()
        cell_rows.append({"cell": name, "records": int(ic.sum()),
                          "max_abs_smd_raw": np.max(np.abs(raw_s)),
                          "max_abs_smd_weighted": np.max(np.abs(adj_s)),
                          "covariates_abs_smd_gt_0.1_weighted": int((np.abs(adj_s) > 0.1).sum()),
                          "ess_private": ess[1], "ess_public": ess[0],
                          "n_private": int((A[ic] == 1).sum()), "n_public": int((A[ic] == 0).sum()),
                          "e_min_private": float(e[ic & (A == 1)].min()),
                          "e_max_public": float(e[ic & (A == 0)].max())})
    pd.DataFrame(bal_rows).to_csv(C.TABLES / "val_c_balance_by_covariate.csv", index=False)
    cells = pd.DataFrame(cell_rows)
    cells.to_csv(C.TABLES / "val_c_balance_cells.csv", index=False)
    say("Balance and effective sample size by cell (|SMD| < 0.1 after weighting is the usual target):\n")
    say(md_table(cells, "{:,.3f}"))

    # nuisance fit: out-of-fold Poisson deviance explained
    fit_rows = []
    for k in C.COMPONENTS + ["c_unalloc", C.TOTAL]:
        if f"g_{k}" not in rec.columns:
            continue
        yk = rec[k].fillna(0).to_numpy(float)
        gk = np.maximum(rec[f"g_{k}"].to_numpy(float), 1e-9)
        if yk.sum() <= 0:
            continue
        ybar = np.average(yk, weights=w)

        def dev(mu):
            t = np.where(yk > 0, yk * np.log(np.where(yk > 0, yk, 1) / mu), 0.0)
            return 2 * np.sum(w * (t - (yk - mu)))
        fit_rows.append({"outcome": C.COMPONENT_LABELS.get(k, "Total (direct model)"),
                         "share_nonzero": float(np.average(yk > 0, weights=w)),
                         "deviance_explained": 1 - dev(gk) / dev(np.full_like(yk, ybar)),
                         "weighted_mean_rs": ybar, "mean_prediction_rs": np.average(gk, weights=w)})
    fit = pd.DataFrame(fit_rows)
    fit.to_csv(C.TABLES / "val_c_nuisance_fit.csv", index=False)
    say("\nOut-of-fold fit of the spending models (Poisson deviance explained):\n")
    say(md_table(fit, "{:,.3f}"))

    # agreement with the GLM
    aipw_path = C.TABLES / "rq3_gap_cells.csv"
    glm_path = C.TABLES / "rq3_glm_cells.csv"
    if not glm_path.exists():
        glm_path = C.TABLES / "rq3_glm_check_cells.csv"
    if aipw_path.exists() and glm_path.exists():
        a = pd.read_csv(aipw_path)[["cell", "gap_rs", "gap_lo", "gap_hi", "RV", "RV_ci"]]
        g = pd.read_csv(glm_path)[["cell", "gap_rs", "gap_lo", "gap_hi"]]
        j = a.merge(g, on="cell", suffixes=("_aipw", "_glm"))
        j["difference_rs"] = j["gap_rs_aipw"] - j["gap_rs_glm"]
        j["cis_overlap"] = (j["gap_lo_aipw"] <= j["gap_hi_glm"]) & (j["gap_lo_glm"] <= j["gap_hi_aipw"])
        j["same_sign"] = np.sign(j["gap_rs_aipw"]) == np.sign(j["gap_rs_glm"])
        j.to_csv(C.TABLES / "val_c_aipw_vs_glm.csv", index=False)
        say("\nAIPW against the gamma GLM, adjusted private - public gap (Rs):\n")
        say(md_table(j[["cell", "gap_rs_aipw", "gap_rs_glm", "difference_rs", "cis_overlap",
                        "same_sign", "RV", "RV_ci"]], "{:,.2f}"))

    if love:
        n = len(love)
        fig, axes = plt.subplots(1, n, figsize=(2.6 * n, 0.18 * len(cov_cols) + 1.5), sharey=True)
        axes = np.atleast_1d(axes)
        yy = np.arange(len(cov_cols))
        for ax, (name, (r0, r1)) in zip(axes, love.items()):
            ax.scatter(np.abs(r0), yy, s=10, color="#9e9e9e", label="Unweighted")
            ax.scatter(np.abs(r1), yy, s=10, color="#7a1f2b", label="IP-weighted")
            ax.axvline(0.1, ls=":", color="k", lw=0.7)
            ax.set_title(name, fontsize=7)
            ax.set_xlabel("|SMD|", fontsize=7)
        axes[0].set_yticks(yy)
        axes[0].set_yticklabels(cov_cols, fontsize=6)
        axes[0].legend(fontsize=6, frameon=False)
        fig.tight_layout()
        fig.savefig(C.FIGURES / "val_c_balance_love_plot.png", dpi=200)
        plt.close(fig)


# ================================================================ Part D
def logistic_fit(Z, y, w, offset=None, iters=50):
    off = np.zeros(len(y)) if offset is None else offset
    b = np.zeros(Z.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(Z @ b + off)))
        H = (Z * (w * p * (1 - p))[:, None]).T @ Z
        g = Z.T @ (w * (y - p))
        step = np.linalg.solve(H + 1e-10 * np.eye(len(b)), g)
        b += step
        if np.max(np.abs(step)) < 1e-10:
            break
    return b


def eval_scores(y, p, w, is_prob=True):
    out = {"auc": roc_auc_score(y, p, sample_weight=w),
           "pr_auc": average_precision_score(y, p, sample_weight=w)}
    prev = np.average(y, weights=w)
    if is_prob:
        pc = np.clip(p, 1e-6, 1 - 1e-6)
        brier = np.average((pc - y) ** 2, weights=w)
        lg = np.log(pc / (1 - pc))
        slope = logistic_fit(np.column_stack([np.ones_like(lg), lg]), y, w)[1]
        citl = logistic_fit(np.ones((len(y), 1)), y, w, offset=lg)[0]
        order = np.argsort(pc)
        cw = np.cumsum(w[order]) / w.sum()
        b10 = np.empty(len(pc), int)
        b10[order] = np.minimum((cw * 10).astype(int), 9)
        ece = sum(w[b10 == j].sum() / w.sum()
                  * abs(np.average(pc[b10 == j], weights=w[b10 == j]) - np.average(y[b10 == j], weights=w[b10 == j]))
                  for j in range(10) if (b10 == j).any())
        out.update(brier=brier, brier_skill=1 - brier / (prev * (1 - prev)), calib_slope=slope,
                   calib_in_large=citl, ece=ece)
    o = np.argsort(-p, kind="stable")
    cw = np.cumsum(w[o]) / w.sum()
    sel = np.zeros(len(p), bool)
    sel[o[cw <= BUDGET]] = True
    tp = (w * y * sel).sum()
    out.update(sensitivity_at_20=tp / (w * y).sum(),
               specificity_at_20=(w * (1 - y) * ~sel).sum() / (w * (1 - y)).sum(),
               ppv_at_20=tp / (w * sel).sum(),
               npv_at_20=(w * (1 - y) * ~sel).sum() / (w * ~sel).sum(),
               prevalence=prev)
    return out


def part_d():
    say("\n## D. Targeting model evaluation (RQ4)\n")
    oof = pd.read_csv(C.WORK / "rq4_oof_predictions.csv")
    w = oof[C.WEIGHT].to_numpy(float)
    rng = np.random.default_rng(C.SEED)
    psu = oof[C.PSU].to_numpy()
    strata = oof[C.STRATUM].to_numpy()
    rows_by_psu = pd.Series(np.arange(len(oof))).groupby(psu).apply(np.array).to_dict()
    psus_by_stratum = pd.Series(psu).groupby(strata).unique().to_dict()
    boot_idx = []
    for _ in range(N_BOOT):
        idx = []
        for s, ps in psus_by_stratum.items():
            pick = ps if len(ps) == 1 else rng.choice(ps, size=len(ps), replace=True)
            idx.extend(rows_by_psu[x] for x in pick)
        boot_idx.append(np.concatenate(idx))

    metrics, contrasts = [], []
    for outcome in ["che10", "che25", "che10_out"]:
        if outcome not in oof.columns:
            continue
        y = oof[outcome].to_numpy(int)
        scores = {k: oof[f"p_{outcome}_{k}"].to_numpy(float)
                  for k in ("A_logit", "A_gbm", "B_logit", "B_gbm") if f"p_{outcome}_{k}" in oof.columns}
        for name, p in scores.items():
            metrics.append({"outcome": outcome, "model": name, **eval_scores(y, p, w)})
        metrics.append({"outcome": outcome, "model": "PMT ranking",
                        **eval_scores(y, oof["pmt_score"].to_numpy(float), w, is_prob=False)})
        pairs = [("B_gbm", "A_gbm"), ("A_gbm", "A_logit"), ("B_gbm", "B_logit")]
        rank_pairs = [("A_gbm", "pmt"), ("B_gbm", "pmt")]

        def cap(sc, yy, ww):
            o = np.argsort(-sc, kind="stable")
            cw = np.cumsum(ww[o]) / ww.sum()
            return (ww[o] * yy[o])[cw <= BUDGET].sum() / (ww * yy).sum()

        get = lambda k: oof["pmt_score"].to_numpy(float) if k == "pmt" else scores[k]
        for a_, b_ in pairs + rank_pairs:
            if (a_ != "pmt" and a_ not in scores) or (b_ != "pmt" and b_ not in scores):
                continue
            pa, pb = get(a_), get(b_)
            est = {"auc": roc_auc_score(y, pa, sample_weight=w) - roc_auc_score(y, pb, sample_weight=w),
                   "capture_at_20": cap(pa, y, w) - cap(pb, y, w)}
            bs = {k: [] for k in est}
            for idx in boot_idx:
                yy, ww = y[idx], w[idx]
                if yy.min() == yy.max():
                    continue
                bs["auc"].append(roc_auc_score(yy, pa[idx], sample_weight=ww)
                                 - roc_auc_score(yy, pb[idx], sample_weight=ww))
                bs["capture_at_20"].append(cap(pa[idx], yy, ww) - cap(pb[idx], yy, ww))
            for k in est:
                arr = np.array(bs[k])
                contrasts.append({"outcome": outcome, "contrast": f"{a_} - {b_}", "metric": k,
                                  "difference": est[k], "ci_low": np.quantile(arr, 0.025),
                                  "ci_high": np.quantile(arr, 0.975),
                                  "share_boot_le_0": float((arr <= 0).mean())})
    mt = pd.DataFrame(metrics)
    ct = pd.DataFrame(contrasts)
    mt.to_csv(C.TABLES / "val_d_model_evaluation.csv", index=False)
    ct.to_csv(C.TABLES / "val_d_paired_contrasts.csv", index=False)
    say("Discrimination, calibration and operating characteristics at 20% enrolment "
        "(calibration slope 1 and calibration-in-the-large 0 are ideal):\n")
    say(md_table(mt, "{:,.3f}"))
    say(f"\nPaired PSU-bootstrap contrasts ({N_BOOT} replicates, within strata):\n")
    say(md_table(ct, "{:,.3f}"))

    sub = ct[ct["outcome"] == "che10"]
    if not sub.empty:
        fig, ax = plt.subplots(figsize=(6.5, 0.45 * len(sub) + 1))
        lab = sub["contrast"] + " (" + sub["metric"] + ")"
        ax.errorbar(sub["difference"], lab, xerr=[sub["difference"] - sub["ci_low"], sub["ci_high"] - sub["difference"]],
                    fmt="o", color="#7a1f2b", capsize=3)
        ax.axvline(0, color="k", lw=0.7)
        ax.set_xlabel("Difference (che10), 95% PSU-bootstrap CI")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        fig.tight_layout()
        fig.savefig(C.FIGURES / "val_d_paired_contrasts.png", dpi=200)
        plt.close(fig)


# ================================================================ Part E
def part_e():
    say("\n## E. Illness profiles and coping (RQ5)\n")
    prof = pd.read_csv(C.TABLES / "rq5a_illness_profiles.csv")
    tc = 1.961
    rows = []
    for _, r in prof.iterrows():
        for k, lo, hi in [("mean_cost_rs", "mean_cost_lo", "mean_cost_hi"), ("burden", "burden_lo", "burden_hi"),
                          ("inpatient_share", "inpatient_lo", "inpatient_hi"),
                          ("medicine_share", "medicine_lo", "medicine_hi"),
                          ("che10_link", "che10_link_lo", "che10_link_hi")]:
            se = (r[hi] - r[lo]) / (2 * tc)
            rse = se / abs(r[k]) if r[k] else np.nan
            rows.append({"illness": r["illness"], "metric": k, "value": r[k], "rse": rse,
                         "flag": "unreliable" if rse > 0.30 else ("caution" if rse > 0.20 else "")})
    t = pd.DataFrame(rows)
    t.to_csv(C.TABLES / "val_e_rq5_reliability.csv", index=False)
    near = prof[((prof["inpatient_lo"] < C.SHOCK_INPATIENT) & (prof["inpatient_hi"] > C.SHOCK_INPATIENT))
                | ((prof["medicine_lo"] < C.DRAIN_MEDICINE) & (prof["medicine_hi"] > C.DRAIN_MEDICINE))]
    sens = pd.read_csv(C.TABLES / "rq5a_classification_sensitivity.csv")
    say(f"Profile metrics with relative SE above 20%: {int((t['flag'] != '').sum())} of {len(t)}.")
    say(f"Illnesses whose class depends on a cut-off inside its 95% CI: "
        f"{', '.join(near['illness']) if len(near) else 'none'}.")
    say(f"Illnesses changing class at the 40% or 60% inpatient cut-off: "
        f"{', '.join(sens.loc[sens['changes_class'], 'illness']) if sens['changes_class'].any() else 'none'}.\n")
    say(md_table(prof[["illness", "class", "inpatient_share", "medicine_share", "outside_inpatient_share",
                       "burden", "top10_share", "che10_link"]], "{:,.3f}"))
    fit_path = C.TABLES / "rq5b_model_fit.csv"
    if fit_path.exists():
        say("\nAdjusted coping models, out-of-fold AUC and calibration slope (5 PSU-grouped folds):\n")
        say(md_table(pd.read_csv(fit_path), "{:,.3f}"))


# ================================================================ Part F
def part_f():
    say("\n## F. Benefit simulation checks (RQ6)\n")
    s = pd.read_csv(C.TABLES / "rq6_benefit_scenarios.csv")
    rows = []
    for v, g in s.groupby("version", sort=False):
        c = g.set_index("scenario")["cost_rs_bn"]
        rows.append({"version": v, "S1<=S2": bool(c["S1"] <= c["S2"] + 1e-9),
                     "S7<=S1": bool(c["S7"] <= c["S1"] + 1e-9), "S8<=S1": bool(c["S8"] <= c["S1"] + 1e-9),
                     "S4<=S5": bool(c["S4"] <= c["S5"] + 1e-9),
                     "che10_moved_never_negative": bool((g["households_out_che10"] >= -1e-6).all())})
    chk = pd.DataFrame(rows)
    chk.to_csv(C.TABLES / "val_f_rq6_checks.csv", index=False)
    say("Logical-order checks (the S5-to-RQ1 equality is in rq6_benefit_simulation.log):\n")
    say(md_table(chk))
    p = s[s["version"] == "primary"].set_index("scenario")
    spread = (s.pivot(index="scenario", columns="version", values="cost_per_household_out_che10_rs")
              .apply(lambda r: (r.max() - r.min()) / r["primary"] if r["primary"] else np.nan, axis=1))
    say("\nRank of scenarios by cost per household moved out of che10 (primary), and the spread across "
        "copied-bill versions as a share of the primary value:\n")
    tab = p[["benefit", "cost_rs_bn", "households_out_che10", "cost_per_household_out_che10_rs",
             "share_benefit_q1_q2"]].assign(spread_across_versions=spread).sort_values(
        "cost_per_household_out_che10_rs").reset_index()
    say(md_table(tab, "{:,.2f}"))


# ================================================================== main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["glm", "all"], default="glm")
    ap.add_argument("--confirm-registered", action="store_true")
    a = ap.parse_args()
    if a.stage == "all" and not a.confirm_registered:
        raise SystemExit("Stage 'all' reads RQ1-RQ4 outputs. Register the analysis plan first, "
                         "then rerun with --confirm-registered.")
    C.ensure_dirs()
    say(f"# Validation report (stage: {a.stage})\n")
    m, all_psus, dom = load_glm_domain()
    part_b(m, all_psus, dom)
    if a.stage == "all":
        part_a(m, all_psus)
        part_c()
        part_d()
        if (C.TABLES / "rq5a_illness_profiles.csv").exists():
            part_e()
        if (C.TABLES / "rq6_benefit_scenarios.csv").exists():
            part_f()
    (C.LOGS / f"validation_report_{a.stage}.md").write_text("\n".join(REPORT) + "\n")


if __name__ == "__main__":
    main()
