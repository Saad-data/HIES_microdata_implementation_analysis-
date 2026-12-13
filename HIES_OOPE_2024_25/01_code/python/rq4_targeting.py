"""
RQ4: can households facing catastrophic out-of-pocket spending be identified
from information a targeting programme holds, and how many does
poverty-based targeting miss?

Unit: household (all 30,123 completed households; no Section 3D row = zero OOPE).

Outcomes (WHO SDG 3.8.2 budget-share definition)
  che10      household OOPE / total consumption > 10%
  che25      household OOPE / total consumption > 25%
  che10_out  outpatient + self-medication OOPE / total consumption > 10%
             (the spending the main scheme does not pay for)
Numerator: Section 3D (all care types). Denominator: Section 6 total
consumption (paid + unpaid, parts A-D). A Section 6 health-item numerator is
reported as a concordance check because Section 3D holds one main illness
per person.

Features
  Tier A  information a poverty registry holds: household composition, head's
          age, sex, marital status and education, disability, employment,
          dwelling, assets, water and sanitation, province, urban/rural.
          No consumption, income or health spending.
  Tier B  Tier A + reported chronic illness in the household (a member whose
          main illness in Section 3D is a chronic condition). Section 3D rows
          exist only where money was spent, so Tier B overstates what a
          registry would know; this is stated as a limitation.

Models  L2 logistic regression (interpretable baseline) and gradient
        boosting (HistGradientBoosting). All fitted with survey weights.
Validation
        5-fold cross-fitting grouped by PSU (out-of-fold predictions);
        leave-one-province-out transport test;
        PSU bootstrap within strata. Fixed predictions use N_BOOT_FIXED replicates.
Comparators for the targeting curves
        random selection; proxy means test (PMT: ridge regression of log
        per-capita non-health consumption on Tier A, cross-fitted, poorest
        first); actual poorest by per-capita non-health consumption (an
        oracle no programme has); any hospitalised member (the reach of an
        inpatient-only benefit); any chronic illness (one-question rule).

Outputs
  04_tables/rq4_outcome_prevalence.csv
  04_tables/rq4_model_metrics.csv
  04_tables/rq4_lopo_metrics.csv
  04_tables/rq4_targeting_curves.csv
  04_tables/rq4_subgroup_capture.csv
  04_tables/rq4_permutation_importance.csv
  05_figures/rq4_targeting_<outcome>.png, rq4_calibration.png,
  05_figures/rq4_importance.png, rq4_lopo.png
  06_logs/rq4_targeting.log
"""

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import bootstrap_folds as folds
import oope_config as C
from svy import Design

OUTCOMES = ["che10", "che25", "che10_out"]
MAIN_BUDGET = 0.20
N_BOOT = C.N_BOOT_FIXED

# Data
def household_frame(log):
    r = pd.read_stata(C.ROSTER, convert_categoricals=False)
    m = pd.read_stata(C.MASTER, convert_categoricals=False)
    cons = pd.read_stata(C.HH_CONSUMPTION, convert_categoricals=False)
    q = pd.read_stata(C.HH_QUINTILES, convert_categoricals=False)

    hh = (r.groupby("hhcode")
          .agg(prcode=(C.PSU, "first"), pbs_stratum=(C.STRATUM, "first"),
               weight=(C.WEIGHT, "first"), province=("province", "first"),
               region=("region", "first"), hhsize=("hhsize", "first"),
               n_listed=("s3dq03", "size"))
          .reset_index())
    r = r.copy()
    r["u5"] = r["s1aq51"] < 5
    r["k5_14"] = r["s1aq51"].between(5, 14)
    r["o60"] = r["s1aq51"] >= 60
    r["fem"] = r["s1aq03"] == 2
    comp = r.groupby("hhcode").agg(n_u5=("u5", "sum"), n_5_14=("k5_14", "sum"),
                                   n_60plus=("o60", "sum"), n_female=("fem", "sum")).reset_index()
    head = (r.loc[r["s1aq02"] == 1, ["hhcode", "s3dq03", "s1aq51", "s1aq03", "s1aq06"]]
            .drop_duplicates("hhcode")
            .rename(columns={"s3dq03": "head_id", "s1aq51": "head_age",
                             "s1aq03": "head_sex", "s1aq06": "head_marital"}))
    hh = hh.merge(comp, on="hhcode", how="left").merge(head, on="hhcode", how="left")
    hh["share_female"] = hh["n_female"] / hh["n_listed"]
    hh["dependency"] = (hh["n_u5"] + hh["n_5_14"] + hh["n_60plus"]) / hh["n_listed"]

    # Head's schooling and the highest rank in the household. The raw grade
    # code is not ordered, and current students do not have s2bq05.
    try:
        ed_cols = ["hhcode", "idc", "s2bq01", "s2bq05"]
        ed = pd.read_stata(C.EDUCATION, convert_categoricals=False)
        if "s2bq10" not in ed.columns:
            ed["s2bq10"] = np.nan
        ed = ed[ed_cols + ["s2bq10"]].copy()
        ed["grade_rank"] = C.schooling_rank(ed["s2bq01"], ed["s2bq05"], ed["s2bq10"])
        hh = hh.merge(ed.rename(columns={"idc": "head_id", "s2bq01": "head_school",
                                         "grade_rank": "head_grade"})
                      [["hhcode", "head_id", "head_school", "head_grade"]],
                      on=["hhcode", "head_id"], how="left")
        hh = hh.merge(ed.groupby("hhcode")["grade_rank"].max().rename("max_grade").reset_index(),
                      on="hhcode", how="left")
    except FileNotFoundError:
        log("education file not found; education features skipped")
    # employment and disability
    try:
        em = pd.read_stata(C.EMPLOYMENT, convert_categoricals=False)[["hhcode", "idc", "s1bq01", "s1bq02"]]
        hh = hh.merge(em.groupby("hhcode").agg(
            n_working=("s1bq01", lambda s: int((s == 1).sum())),
            any_disabled=("s1bq02", lambda s: int((s == C.DISABLED_STATUS).any()))).reset_index(),
            on="hhcode", how="left")
        hh = hh.merge(em.rename(columns={"idc": "head_id", "s1bq02": "head_status"})
                      [["hhcode", "head_id", "head_status"]], on=["hhcode", "head_id"], how="left")
    except FileNotFoundError:
        log("employment file not found; employment features skipped")

    housing_cat, housing_num, own, water_cat = [], [], [], []
    try:
        hs = pd.read_stata(C.HOUSING, convert_categoricals=False)
        housing_cat = [c for c in C.HOUSING_CAT if c in hs.columns]
        housing_num = [c for c in C.HOUSING_NUM if c in hs.columns]
        own = [c for c in C.HOUSING_OWN if c in hs.columns]
        hh = hh.merge(hs[["hhcode"] + housing_cat + housing_num + own], on="hhcode", how="left")
        for c in own:
            hh[c] = (hh[c] == 1).astype(float)
        if "s5m1q04" in housing_num:
            hh["rooms_pp"] = hh["s5m1q04"] / hh["n_listed"]
            housing_num = housing_num + ["rooms_pp"]
    except FileNotFoundError:
        log("housing file not found; housing features skipped")
    try:
        wt = pd.read_stata(C.WATER, convert_categoricals=False)
        water_cat = [c for c in C.WATER_CAT if c in wt.columns]
        hh = hh.merge(wt[["hhcode"] + water_cat], on="hhcode", how="left")
    except FileNotFoundError:
        log("water file not found; water features skipped")

    # health spending, by care type
    m["oope_out"] = np.where(m["care_path"].isin([2, 4]), m[C.TOTAL], 0.0)
    m["inpatient"] = (m["care_path"] == 1).astype(int)
    m["chronic"] = m["disease"].isin(C.CHRONIC_CODES).astype(int)
    h = m.groupby("hhcode").agg(hh_oope=(C.TOTAL, "sum"), hh_oope_out=("oope_out", "sum"),
                                any_inpatient=("inpatient", "max"), n_chronic=("chronic", "sum")
                                ).reset_index()
    hh = hh.merge(h, on="hhcode", how="left")
    for c in ["hh_oope", "hh_oope_out", "any_inpatient", "n_chronic"]:
        hh[c] = hh[c].fillna(0)
    hh["any_chronic"] = (hh["n_chronic"] > 0).astype(int)

    hh = hh.merge(cons[["hhcode", "cons_total", "cons_health", "cons_nonhealth"]], on="hhcode", how="left")
    hh = hh.merge(q[["hhcode", "cons_q_nonhealth"]], on="hhcode", how="left")
    ok = hh["cons_total"] > 0
    log(f"households: {len(hh):,}; with positive total consumption: {int(ok.sum()):,}")
    hh = hh.loc[ok].copy()
    hh["share_3d"] = hh["hh_oope"] / hh["cons_total"]
    hh["che10"] = (hh["share_3d"] > 0.10).astype(int)
    hh["che25"] = (hh["share_3d"] > 0.25).astype(int)
    hh["che10_out"] = (hh["hh_oope_out"] / hh["cons_total"] > 0.10).astype(int)
    hh["che10_s6"] = (hh["cons_health"] / hh["cons_total"] > 0.10).astype(int)
    hh["pc_nonhealth"] = hh["cons_nonhealth"] / 12 / hh["hhsize"]
    hh["log_pc_nonhealth"] = np.log(hh["pc_nonhealth"].clip(lower=1))

    cat_a = (["province", "region", "head_sex", "head_marital"]
             + [c for c in ["head_school", "head_status"] if c in hh.columns]
             + housing_cat + water_cat)
    num_a = (["hhsize", "n_listed", "n_u5", "n_5_14", "n_60plus", "share_female",
              "dependency", "head_age"]
             + [c for c in ["head_grade", "max_grade", "n_working", "any_disabled"] if c in hh.columns]
             + housing_num + own)
    tiers = {"A": (cat_a, num_a), "B": (cat_a, num_a + ["any_chronic", "n_chronic"])}
    return hh, tiers

# Models
def make_model(kind, cat, num):
    if kind == "gbm":
        return "gbm"
    pre = ColumnTransformer([
        ("cat", make_pipeline(SimpleImputer(strategy="constant", fill_value=-9),
                              OneHotEncoder(handle_unknown="ignore", min_frequency=20)), cat),
        ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), num)])
    clf = LogisticRegression(C=1.0, max_iter=2000)
    return make_pipeline(pre, clf)

def gbm_matrix(df, cat, num):
    X = pd.DataFrame(index=df.index)
    for c in cat:
        codes, _ = pd.factorize(df[c], sort=True)
        X[c] = np.where(codes < 0, np.nan, codes).astype(float)
    for c in num:
        X[c] = df[c].astype(float)
    return X, [True] * len(cat) + [False] * len(num)

def fit_predict(kind, cat, num, train, test, y, w):
    if kind == "gbm":
        Xtr, mask = gbm_matrix(train, cat, num)
        Xte, _ = gbm_matrix(test, cat, num)
        clf = HistGradientBoostingClassifier(categorical_features=mask, learning_rate=0.05,
                                             max_iter=500, max_leaf_nodes=15, min_samples_leaf=50,
                                             l2_regularization=1.0, early_stopping=True,
                                             validation_fraction=0.15, n_iter_no_change=30,
                                             random_state=C.SEED)
        clf.fit(Xtr, y, sample_weight=w)
        return clf.predict_proba(Xte)[:, 1], clf
    mdl = make_model(kind, cat, num)
    mdl.fit(train[cat + num], y, logisticregression__sample_weight=w)
    return mdl.predict_proba(test[cat + num])[:, 1], mdl

def metrics(y, p, w):
    if y.min() == y.max():
        return {"auc": np.nan, "pr_auc": np.nan, "brier": np.nan, "prevalence": float(np.average(y, weights=w))}
    return {"auc": roc_auc_score(y, p, sample_weight=w),
            "pr_auc": average_precision_score(y, p, sample_weight=w),
            "brier": brier_score_loss(y, p, sample_weight=w),
            "prevalence": float(np.average(y, weights=w))}

def psu_bootstrap(hh, y, p, rng, n_boot=N_BOOT):
    """Within-stratum PSU bootstrap. Each stratum of n units is drawn n − 1 times.

    Predictions are held fixed. This is not the refit bootstrap.
    """
    psu = hh[C.PSU].to_numpy()
    strata = hh[C.STRATUM].to_numpy()
    w = hh[C.WEIGHT].to_numpy(float)
    out = []
    for _ in range(n_boot):
        wr = folds.replicate_weights(psu, strata, w, rng)
        keep = wr > 0
        if y[keep].min() == y[keep].max():
            continue
        out.append(metrics(y[keep], p[keep], wr[keep]))
    b = pd.DataFrame(out)
    return {f"{k}_lo": b[k].quantile(0.025) for k in b} | {f"{k}_hi": b[k].quantile(0.975) for k in b}

def capture_curve(score, y, w, budgets):
    """Share of weighted outcome households reached when the top-scored households,
    up to a weighted share b of all households, are enrolled."""
    o = np.argsort(-score, kind="stable")
    cw = np.cumsum(w[o]) / w.sum()
    cy = np.cumsum((w * y)[o]) / (w * y).sum()
    return [float(cy[np.searchsorted(cw, b, side="right") - 1]) if b >= cw[0] else 0.0
            for b in budgets]

# Main
def main():
    C.require_real_unlock("rq4_targeting.py")
    C.ensure_dirs()
    lines = []

    def log(s):
        print(s, flush=True)
        lines.append(s)

    rng = np.random.default_rng(C.SEED)
    hh, tiers = household_frame(log)
    r = pd.read_stata(C.ROSTER, convert_categoricals=False)
    all_psus = (r[[C.PSU, C.STRATUM]].drop_duplicates()
                .rename(columns={C.PSU: "psu", C.STRATUM: "stratum"}))
    des = Design(hh[C.PSU], hh[C.STRATUM], hh[C.WEIGHT], all_psus, singleunit="centered")
    w = hh[C.WEIGHT].to_numpy(float)

    # prevalence with design-based CIs, and concordance with the Section 6 numerator
    prev_rows = []
    for o in OUTCOMES + ["che10_s6", "any_inpatient", "any_chronic"]:
        est = des.mean(hh[o].to_numpy(float))
        prev_rows.append({"outcome": o, "households": int(hh[o].sum()), **est})
        log(f"{o:14s} weighted prevalence {100*est['estimate']:5.2f}% "
            f"[{100*est['ci_low']:.2f}, {100*est['ci_high']:.2f}]")
    both = des.mean((hh["che10"] * hh["che10_s6"]).to_numpy(float))["estimate"]
    log(f"che10 by Section 3D and by Section 6 health items, both: {100*both:.2f}%")
    pd.DataFrame(prev_rows).to_csv(C.TABLES / "rq4_outcome_prevalence.csv", index=False)

    groups = hh[C.PSU].to_numpy()
    folds = list(GroupKFold(n_splits=C.N_FOLDS).split(hh, hh["che10"], groups))

    # proxy means test: cross-fitted ridge of log pc non-health consumption on Tier A
    cat_a, num_a = tiers["A"]
    pmt = np.zeros(len(hh))
    for tr, te in folds:
        pre = ColumnTransformer([
            ("cat", make_pipeline(SimpleImputer(strategy="constant", fill_value=-9),
                                  OneHotEncoder(handle_unknown="ignore", min_frequency=20)), cat_a),
            ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), num_a)])
        mdl = make_pipeline(pre, Ridge(alpha=1.0))
        mdl.fit(hh.iloc[tr][cat_a + num_a], hh.iloc[tr]["log_pc_nonhealth"],
                ridge__sample_weight=w[tr])
        pmt[te] = mdl.predict(hh.iloc[te][cat_a + num_a])
    r2 = 1 - np.average((hh["log_pc_nonhealth"] - pmt) ** 2, weights=w) / \
        np.average((hh["log_pc_nonhealth"] - np.average(hh["log_pc_nonhealth"], weights=w)) ** 2, weights=w)
    log(f"PMT out-of-fold weighted R2 for log per-capita non-health consumption: {r2:.3f}")

    metric_rows, curve_rows, lopo_rows, sub_rows, imp_rows = [], [], [], [], []
    calib = {}
    oof = hh[["hhcode", C.PSU, C.STRATUM, C.WEIGHT, "province", "region", "cons_q_nonhealth",
              "any_chronic", "any_inpatient"] + OUTCOMES].copy()
    oof["pmt_score"] = -pmt
    for outcome in OUTCOMES:
        y = hh[outcome].to_numpy(int)
        log(f"\n=== {outcome}: weighted prevalence {100*np.average(y, weights=w):.2f}%")
        preds = {}
        for tier in ("A", "B"):
            cat, num = tiers[tier]
            for kind in ("logit", "gbm"):
                p = np.zeros(len(hh))
                for tr, te in folds:
                    p[te], _ = fit_predict(kind, cat, num, hh.iloc[tr], hh.iloc[te], y[tr], w[tr])
                preds[(tier, kind)] = p
                mt = metrics(y, p, w)
                ci = psu_bootstrap(hh, y, p, rng) if kind == "gbm" else {}
                metric_rows.append({"outcome": outcome, "tier": tier, "model": kind, **mt, **ci})
                ci_txt = f" [{ci['auc_lo']:.3f}, {ci['auc_hi']:.3f}]" if ci else ""
                log(f"tier {tier} {kind:5s} AUC {mt['auc']:.3f}{ci_txt}"
                    f"  PR-AUC {mt['pr_auc']:.3f}  Brier {mt['brier']:.4f}")
        calib[outcome] = (y, preds[("B", "gbm")], preds[("A", "gbm")])
        for (tier, kind), p in preds.items():
            oof[f"p_{outcome}_{tier}_{kind}"] = p
        oof.to_csv(C.WORK / "rq4_oof_predictions.csv", index=False)

        rules = {"Random": rng.random(len(hh)),
                 "PMT (poorest predicted)": -pmt,
                 "Poorest actual (oracle)": -hh["log_pc_nonhealth"].to_numpy(),
                 "Tier A gradient boosting": preds[("A", "gbm")],
                 "Tier B gradient boosting": preds[("B", "gbm")],
                 "Any chronic illness": hh["any_chronic"].to_numpy() + 1e-6 * rng.random(len(hh))}
        for name, s in rules.items():
            cap = capture_curve(s, y, w, C.BUDGETS)
            for b, c in zip(C.BUDGETS, cap):
                curve_rows.append({"outcome": outcome, "rule": name, "budget": b, "capture": c})
        hosp = hh["any_inpatient"].to_numpy() == 1
        curve_rows.append({"outcome": outcome, "rule": "Any hospitalised member (point)",
                           "budget": float(w[hosp].sum() / w.sum()),
                           "capture": float((w * y)[hosp].sum() / (w * y).sum())})

        # capture at the main budget by subgroup
        for name in ("PMT (poorest predicted)", "Tier A gradient boosting", "Tier B gradient boosting"):
            s = rules[name]
            o = np.argsort(-s, kind="stable")
            cw = np.cumsum(w[o]) / w.sum()
            sel = np.zeros(len(hh), bool)
            sel[o[cw <= MAIN_BUDGET]] = True
            for var, lab in [("province", C.PROVINCE), ("region", {1: "Rural", 2: "Urban"}),
                             ("cons_q_nonhealth", {i: f"Q{i}" for i in range(1, 6)})]:
                for val, g in hh.groupby(var):
                    gi = hh.index.get_indexer(g.index)
                    den = (w[gi] * y[gi]).sum()
                    sub_rows.append({"outcome": outcome, "rule": name, "group": var,
                                     "level": lab.get(val, val),
                                     "capture": float((w[gi] * y[gi] * sel[gi]).sum() / den) if den > 0 else np.nan,
                                     "outcome_households": int(y[gi].sum())})

        # leave one province out
        for prov in sorted(hh["province"].dropna().unique()):
            tr = np.flatnonzero(hh["province"].to_numpy() != prov)
            te = np.flatnonzero(hh["province"].to_numpy() == prov)
            for tier in ("A", "B"):
                cat, num = tiers[tier]
                cat_l = [c for c in cat if c != "province"]
                for kind in ("logit", "gbm"):
                    if y[tr].min() == y[tr].max():
                        continue
                    p, _ = fit_predict(kind, cat_l, num, hh.iloc[tr], hh.iloc[te], y[tr], w[tr])
                    lopo_rows.append({"outcome": outcome, "held_out": C.PROVINCE.get(prov, prov),
                                      "tier": tier, "model": kind, **metrics(y[te], p, w[te])})

        # permutation importance (tier B, gradient boosting), drop in PR-AUC, main outcome only
        if outcome != "che10":
            continue
        cat, num = tiers["B"]
        feats = cat + num
        drops = {f: [] for f in feats}
        for tr, te in folds:
            p, clf = fit_predict("gbm", cat, num, hh.iloc[tr], hh.iloc[te], y[tr], w[tr])
            Xte, _ = gbm_matrix(hh.iloc[te], cat, num)
            base = average_precision_score(y[te], p, sample_weight=w[te]) if y[te].max() > 0 else np.nan
            for f in feats:
                Xp = Xte.copy()
                Xp[f] = rng.permutation(Xp[f].to_numpy())
                pp = clf.predict_proba(Xp)[:, 1]
                drops[f].append(base - average_precision_score(y[te], pp, sample_weight=w[te]))
        for f in feats:
            imp_rows.append({"outcome": outcome, "feature": f, "pr_auc_drop": float(np.nanmean(drops[f])),
                             "sd_over_folds": float(np.nanstd(drops[f]))})

    pd.DataFrame(metric_rows).to_csv(C.TABLES / "rq4_model_metrics.csv", index=False)
    curves = pd.DataFrame(curve_rows)
    curves.to_csv(C.TABLES / "rq4_targeting_curves.csv", index=False)
    pd.DataFrame(lopo_rows).to_csv(C.TABLES / "rq4_lopo_metrics.csv", index=False)
    pd.DataFrame(sub_rows).to_csv(C.TABLES / "rq4_subgroup_capture.csv", index=False)
    imp = pd.DataFrame(imp_rows)
    imp.to_csv(C.TABLES / "rq4_permutation_importance.csv", index=False)

    main_cap = curves[(curves["budget"] == MAIN_BUDGET)].pivot(index="rule", columns="outcome", values="capture")
    log(f"\ncapture of outcome households when {int(100*MAIN_BUDGET)}% of households are enrolled:\n"
        + main_cap.round(3).to_string())

    # Figures
    styles = {"Random": ("#9e9e9e", ":"), "PMT (poorest predicted)": ("#3f5f7f", "-"),
              "Poorest actual (oracle)": ("#7f9fbf", "--"), "Tier A gradient boosting": ("#b0485a", "-"),
              "Tier B gradient boosting": ("#7a1f2b", "-"), "Any chronic illness": ("#5b7b4a", "-.")}
    for outcome in OUTCOMES:
        fig, ax = plt.subplots(figsize=(6.2, 4.6))
        cu = curves[curves["outcome"] == outcome]
        for rule, (col, ls) in styles.items():
            s = cu[cu["rule"] == rule]
            ax.plot(100 * s["budget"], 100 * s["capture"], color=col, ls=ls, marker="o", ms=3, label=rule)
        pt = cu[cu["rule"].str.startswith("Any hospitalised")]
        ax.scatter(100 * pt["budget"], 100 * pt["capture"], color="black", marker="s", zorder=5,
                   label="Any hospitalised member")
        ax.axvline(100 * MAIN_BUDGET, color="k", lw=0.5, ls=":")
        ax.set_xlabel("Households enrolled (% of all households, weighted)")
        ax.set_ylabel("Catastrophic-spending households reached (%)")
        ax.set_title(outcome, fontsize=10)
        ax.legend(fontsize=7, frameon=False, loc="lower right")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        fig.tight_layout()
        fig.savefig(C.FIGURES / f"rq4_targeting_{outcome}.png", dpi=200)
        plt.close(fig)

    fig, axes = plt.subplots(1, len(OUTCOMES), figsize=(4 * len(OUTCOMES), 3.8))
    for ax, outcome in zip(axes, OUTCOMES):
        y, pb, pa = calib[outcome]
        for p, lab, col in [(pa, "Tier A", "#b0485a"), (pb, "Tier B", "#7a1f2b")]:
            edges = np.unique(np.quantile(p, np.linspace(0, 1, 11)))
            b = np.clip(np.digitize(p, edges[1:-1]), 0, len(edges) - 2)
            mp = [np.average(p[b == i], weights=w[b == i]) for i in range(len(edges) - 1) if (b == i).any()]
            my = [np.average(y[b == i], weights=w[b == i]) for i in range(len(edges) - 1) if (b == i).any()]
            ax.plot(mp, my, marker="o", ms=3, color=col, label=lab)
        lim = max(max(mp), max(my)) * 1.05
        ax.plot([0, lim], [0, lim], color="grey", lw=0.7, ls=":")
        ax.set_title(outcome, fontsize=9)
        ax.set_xlabel("Predicted probability (decile mean)")
        ax.set_ylabel("Observed weighted rate")
        ax.legend(fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(C.FIGURES / "rq4_calibration.png", dpi=200)
    plt.close(fig)

    top = (imp[imp["outcome"] == "che10"].sort_values("pr_auc_drop", ascending=False).head(15))
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.barh(top["feature"], top["pr_auc_drop"], xerr=top["sd_over_folds"], color="#7a1f2b")
    ax.invert_yaxis()
    ax.set_xlabel("Drop in weighted PR-AUC when the feature is permuted (che10, tier B)")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(C.FIGURES / "rq4_importance.png", dpi=200)
    plt.close(fig)

    lp = pd.DataFrame(lopo_rows)
    if not lp.empty:
        s = lp[(lp["outcome"] == "che10") & (lp["model"] == "gbm")]
        fig, ax = plt.subplots(figsize=(6, 3.5))
        xs = np.arange(s["held_out"].nunique())
        for j, (tier, col) in enumerate([("A", "#b0485a"), ("B", "#7a1f2b")]):
            t = s[s["tier"] == tier]
            ax.bar(xs + 0.38 * j, t["auc"], width=0.38, color=col, label=f"Tier {tier}")
        ax.set_xticks(xs + 0.19)
        ax.set_xticklabels(s[s["tier"] == "A"]["held_out"], fontsize=8)
        ax.set_ylabel("AUC in held-out province (che10)")
        ax.set_ylim(0.5, 1.0)
        ax.legend(frameon=False, fontsize=8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        fig.tight_layout()
        fig.savefig(C.FIGURES / "rq4_lopo.png", dpi=200)
        plt.close(fig)

    (C.LOGS / "rq4_targeting.log").write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
