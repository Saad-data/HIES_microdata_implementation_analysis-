"""
RQ5: shock illnesses and drain illnesses, and how households cope.

RQ5a  Illness cost profile (records with inpatient, outpatient or
      self-medication care), for the five focal illnesses, cancer
      (descriptive) and flu/fever (acute comparison):
        annual cost (weighted mean with CI, weighted median)
        burden: weighted mean of record OOPE / household non-health consumption
        concentration: share of weighted spending held by the top 10% of records
        inpatient share, outside-inpatient share, medicine share (ratios, CIs)
        catastrophic link: share of these persons living in a che10 household
      Classification (point estimates; plan v3):
        shock  inpatient share >= 50%
        drain  medicine share >= 70% and outside-inpatient share >= 80%
        mixed  neither, or both
      Sensitivity: the inpatient cut-off at 40% and 60%.

RQ5b  Coping (households). Dominant illness = illness on the household's largest
      illness bill. Primary reference: households whose largest bill was flu/fever.
      Secondary reference: households with no Section 3D row.
        withdrew savings for consumption   line 954 c02 > 0
        sold gold, silver or jewellery     line 956 c02 > 0
        borrowed for household spending    line 964 c02 > 0 and line 967 c02 == 1
        any of the three
        food-insecurity marker (secondary) any yes (1) on FIES q4-q8; not the official rate
      For each dominant illness: prevalence; raw difference from the flu/fever
      reference; adjusted difference (logistic regression on household head's
      age band, household size, quintile, province, region; standardised to
      the illness group's own households) and odds ratio; raw prevalence and
      difference among che10 households.

All estimates are design-based (svy.py: all PSUs, centred singletons).
Language: associations only ("households whose largest bill was for stroke
more often borrowed").

Usage
  python rq5_illness_profiles.py                 primary
  python rq5_illness_profiles.py --copy 10a      copied-bill sensitivity (10a, 10b, 10c)

Outputs (suffix _<version> for sensitivities)
  04_tables/rq5a_illness_profiles.csv, rq5a_classification_sensitivity.csv
  04_tables/rq5b_coping.csv, rq5b_coping_adjusted.csv
  05_figures/rq5_illness_map.png
  06_logs/rq5_illness_profiles.log
"""

import argparse

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

import copy_rule
import household as H
import oope_config as C
from svy import Design, weighted_quantile

ILLNESSES = {**C.FOCAL, 28: "Cancer", C.FLU_CODE: "Flu/fever"}
MARKERS = {"withdrew_savings": "Withdrew savings", "sold_gold": "Sold gold/jewellery",
           "borrowed_hh": "Borrowed for household spending", "any_coping": "Any of the three",
           "food_marker": "Food-insecurity marker (FIES q4-q8)"}


def classify(inp, med, outside, shock_cut=C.SHOCK_INPATIENT):
    shock = inp >= shock_cut
    drain = (med >= C.DRAIN_MEDICINE) and (outside >= C.DRAIN_OUTSIDE_INPATIENT)
    if shock and not drain:
        return "shock"
    if drain and not shock:
        return "drain"
    return "mixed"


def top10_share(y, w):
    o = np.argsort(-y)
    cw = np.cumsum(w[o]) / w.sum()
    return float((w[o] * y[o])[cw <= 0.10].sum() / (w * y).sum())


def diff_of_means(des, y, d1, d0):
    """Difference of two domain means with linearised SE (same design)."""
    w = des.w
    W1, W0 = (w * d1).sum(), (w * d0).sum()
    m1, m0 = (w * d1 * y).sum() / W1, (w * d0 * y).sum() / W0
    z = w * (d1 * (y - m1) / W1 - d0 * (y - m0) / W0)
    return m1 - m0, float(np.sqrt(des.variance_of_scores(z)))


def logistic_fit(Z, y, w, iters=100):
    b = np.zeros(Z.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(Z @ b, -30, 30)))
        H_ = (Z * (w * p * (1 - p))[:, None]).T @ Z
        step = np.linalg.solve(H_ + 1e-9 * np.eye(len(b)), Z.T @ (w * (y - p)))
        b += step
        if np.max(np.abs(step)) < 1e-10:
            break
    p = 1 / (1 + np.exp(-np.clip(Z @ b, -30, 30)))
    H_ = (Z * (w * p * (1 - p))[:, None]).T @ Z
    IF = (Z * (y - p)[:, None]) @ np.linalg.inv(H_)
    return b, IF


def coping_markers(hh, log):
    b = pd.read_stata(C.SEC9B, convert_categoricals=False)[["hhcode", "code", "c02"]]
    dup = int(b.duplicated(["hhcode", "code"]).sum())
    if dup:
        log(f"warning: {dup} duplicate household-line rows in sec_9b; amounts summed, purpose takes the first")
    amt = (b[b["code"].isin([C.LINE_SAVINGS_WITHDRAWN, C.LINE_GOLD_SOLD, C.LINE_BORROWED])]
           .groupby(["hhcode", "code"])["c02"].sum().unstack())
    purpose = b[b["code"] == C.LINE_LOAN_PURPOSE].drop_duplicates("hhcode").set_index("hhcode")["c02"]
    hh = hh.set_index("hhcode")
    get = lambda code: amt[code].reindex(hh.index) if code in amt.columns else pd.Series(np.nan, index=hh.index)
    # a blank line is not a positive marker
    hh["withdrew_savings"] = (get(C.LINE_SAVINGS_WITHDRAWN).fillna(0) > 0).astype(float)
    hh["sold_gold"] = (get(C.LINE_GOLD_SOLD).fillna(0) > 0).astype(float)
    hh["borrowed_hh"] = ((get(C.LINE_BORROWED).fillna(0) > 0)
                         & (purpose.reindex(hh.index) == 1)).astype(float)
    hh["any_coping"] = hh[["withdrew_savings", "sold_gold", "borrowed_hh"]].max(axis=1)
    f = pd.read_stata(C.FIES, convert_categoricals=False).set_index("hhcode")
    hh["food_marker"] = (f[C.FIES_SEVERE_ITEMS].reindex(hh.index) == 1).any(axis=1).astype(float)
    log(f"coping lines: households with line 964 filled {int(get(C.LINE_BORROWED).notna().sum()):,}; "
        f"line 967 = 1 {int((purpose == 1).sum()):,}; FIES rows matched {int(f.index.isin(hh.index).sum()):,}")
    return hh.reset_index()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--copy", choices=copy_rule.VERSIONS, default="primary")
    version = ap.parse_args().copy
    sfx = "" if version == "primary" else f"_{version}"
    C.ensure_dirs()
    lines = []

    def log(s=""):
        print(s, flush=True)
        lines.append(s)

    m0, r, cons, q, all_psus = H.load_base()
    m = copy_rule.apply(copy_rule.flag_copies(m0), version)
    log(f"version {version}: records {len(m):,} of {len(m0):,}")
    hh = H.add_spending(H.household_frame(r, cons, q), m)

    # ============================================================ RQ5a
    m = m.merge(hh[["hhcode", "cons_nonhealth", "che10"]], on="hhcode", how="left")
    des = Design(m[C.PSU], m[C.STRATUM], m[C.WEIGHT], all_psus, singleunit="centered")
    tc = stats.t.ppf(0.975, des.df)
    y = m[C.TOTAL].to_numpy(float)
    w = m[C.WEIGHT].to_numpy(float)
    illness = (m["care_path"].isin([1, 2, 4]) & m["disease"].notna()).to_numpy()
    burden = np.where(m["cons_nonhealth"] > 0, y / m["cons_nonhealth"], np.nan)
    rows = []
    for code, name in ILLNESSES.items():
        dom = illness & (m["disease"].to_numpy() == code)
        if dom.sum() == 0:
            continue
        domf = dom.astype(float)
        cost = des.mean(y, domf)
        bur_ok = dom & ~np.isnan(burden)
        bur = des.mean(np.nan_to_num(burden), bur_ok.astype(float))
        inp = des.ratio(y * (m["care_path"].to_numpy() == 1), y, domf)
        out = des.ratio(y * (m["care_path"].to_numpy() != 1), y, domf)
        med = des.ratio(m["c_medicine"].to_numpy(float), y, domf)
        che_ok = dom & m["che10"].notna().to_numpy()
        link = des.mean(m["che10"].fillna(0).to_numpy(float), che_ok.astype(float))
        row = {"illness": name, "code": code, "records": int(dom.sum()),
               "mean_cost_rs": cost["estimate"], "mean_cost_lo": cost["ci_low"], "mean_cost_hi": cost["ci_high"],
               "median_cost_rs": weighted_quantile(y[dom], w[dom], 0.5),
               "burden": bur["estimate"], "burden_lo": bur["ci_low"], "burden_hi": bur["ci_high"],
               "top10_share": top10_share(y[dom], w[dom]),
               "inpatient_share": inp["estimate"], "inpatient_lo": inp["ci_low"], "inpatient_hi": inp["ci_high"],
               "outside_inpatient_share": out["estimate"],
               "medicine_share": med["estimate"], "medicine_lo": med["ci_low"], "medicine_hi": med["ci_high"],
               "che10_link": link["estimate"], "che10_link_lo": link["ci_low"], "che10_link_hi": link["ci_high"],
               "rse_cost": cost["se"] / cost["estimate"] if cost["estimate"] else np.nan}
        row["class"] = classify(row["inpatient_share"], row["medicine_share"], row["outside_inpatient_share"])
        row["descriptive_only"] = code == 28
        rows.append(row)
        log(f"{name:22s} n={row['records']:>6}  mean Rs {row['mean_cost_rs']:>9,.0f}  burden {100*row['burden']:5.1f}%  "
            f"inpatient {100*row['inpatient_share']:5.1f}%  medicines {100*row['medicine_share']:5.1f}%  "
            f"top10 {100*row['top10_share']:5.1f}%  che10 link {100*row['che10_link']:5.1f}%  -> {row['class']}")
    prof = pd.DataFrame(rows)
    prof.to_csv(C.TABLES / f"rq5a_illness_profiles{sfx}.csv", index=False)

    sens = prof[["illness", "inpatient_share", "medicine_share", "outside_inpatient_share", "class"]].copy()
    for cut in C.SHOCK_SENSITIVITY:
        sens[f"class_inpatient_{int(cut*100)}"] = [classify(a, b_, c, cut) for a, b_, c in
                                                  zip(sens["inpatient_share"], sens["medicine_share"],
                                                      sens["outside_inpatient_share"])]
    sens["changes_class"] = (sens[[c for c in sens.columns if c.startswith("class_")]]
                             .ne(sens["class"], axis=0).any(axis=1))
    sens.to_csv(C.TABLES / f"rq5a_classification_sensitivity{sfx}.csv", index=False)
    log(f"classes changing at 40%/60% inpatient cut-off: {int(sens['changes_class'].sum())}")

    # Figure 5: illness map
    if version == "primary":
        colours = {"shock": "#7a1f2b", "drain": "#3f5f7f", "mixed": "#8c6d46"}
        fig, ax = plt.subplots(figsize=(6.6, 4.8))
        for _, rr in prof.iterrows():
            ax.scatter(100 * rr["burden"], 100 * rr["top10_share"], s=60 + 2500 * rr["che10_link"],
                       color=colours[rr["class"]], alpha=0.75, edgecolor="white")
            ax.annotate(rr["illness"] + (" (descriptive)" if rr["descriptive_only"] else ""),
                        (100 * rr["burden"], 100 * rr["top10_share"]), fontsize=7,
                        xytext=(6, 4), textcoords="offset points")
        for k, c in colours.items():
            ax.scatter([], [], color=c, label=k.capitalize(), s=40)
        ax.set_xlabel("Burden: mean annual spending as % of household non-health consumption")
        ax.set_ylabel("Concentration: % of spending in the top 10% of bills")
        ax.legend(frameon=False, fontsize=8, title="Class (point size = share in che10 households)",
                  title_fontsize=7, loc="lower right")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        fig.tight_layout()
        fig.savefig(C.FIGURES / "rq5_illness_map.png", dpi=200)
        plt.close(fig)

    # ============================================================ RQ5b
    ill = m.loc[illness, ["hhcode", "disease", C.TOTAL]].sort_values(["hhcode", C.TOTAL, "disease"],
                                                                         ascending=[True, False, True])
    dominant = ill.drop_duplicates("hhcode").set_index("hhcode")["disease"]
    hh = coping_markers(hh, log)
    hh["dominant"] = hh["hhcode"].map(dominant)
    has_row = hh["hhcode"].isin(set(m["hhcode"]))
    groups = {name: (hh["dominant"] == code) for code, name in ILLNESSES.items()}
    groups["Other illness"] = hh["dominant"].notna() & ~hh["dominant"].isin(list(ILLNESSES))
    groups["Only visits unrelated to illness"] = has_row & hh["dominant"].isna()
    groups["No Section 3D row (secondary reference)"] = ~has_row
    ref = groups["Flu/fever"].to_numpy(float)
    ref2 = groups["No Section 3D row (secondary reference)"].to_numpy(float)
    hdes = Design(hh[C.PSU], hh[C.STRATUM], hh[C.WEIGHT], all_psus, singleunit="centered")
    che = (hh["che10"] == 1).to_numpy(float)

    rows = []
    for g, mask in groups.items():
        d1 = mask.to_numpy(float)
        for mk, mlabel in MARKERS.items():
            yk = hh[mk].to_numpy(float)
            prev = hdes.mean(yk, d1)
            dd, se = diff_of_means(hdes, yk, d1, ref)
            dd2, se2 = diff_of_means(hdes, yk, d1, ref2)
            pc = hdes.mean(yk, d1 * che)
            dc, sec = diff_of_means(hdes, yk, d1 * che, ref * che)
            rows.append({"group": g, "marker": mlabel, "households": int(mask.sum()),
                         "prevalence": prev["estimate"], "prev_lo": prev["ci_low"], "prev_hi": prev["ci_high"],
                         "diff_vs_flu": dd, "diff_vs_flu_lo": dd - tc * se, "diff_vs_flu_hi": dd + tc * se,
                         "diff_vs_no_row": dd2, "diff_vs_no_row_lo": dd2 - tc * se2, "diff_vs_no_row_hi": dd2 + tc * se2,
                         "che10_households": int((mask & (hh["che10"] == 1)).sum()),
                         "prevalence_in_che10": pc["estimate"],
                         "diff_vs_flu_in_che10": dc, "diff_vs_flu_in_che10_lo": dc - tc * sec,
                         "diff_vs_flu_in_che10_hi": dc + tc * sec})
    cop = pd.DataFrame(rows)
    cop.to_csv(C.TABLES / f"rq5b_coping{sfx}.csv", index=False)
    show = cop[cop["marker"] == "Any of the three"]
    for _, rr in show.iterrows():
        log(f"{rr['group']:42s} n={rr['households']:>6}  any coping {100*rr['prevalence']:5.1f}%  "
            f"vs flu {100*rr['diff_vs_flu']:+5.1f} pp [{100*rr['diff_vs_flu_lo']:+.1f}, {100*rr['diff_vs_flu_hi']:+.1f}]")

    # adjusted: logistic on group dummies (reference flu/fever) + covariates,
    # among households with an illness bill; standardised to each group's households
    adj_groups = [g for g in groups if g not in ("Flu/fever", "No Section 3D row (secondary reference)",
                                                  "Only visits unrelated to illness")]
    keep = hh["dominant"].notna() & hh[["head_ageband", "hhsize", "cons_q_nonhealth", "province", "region"]].notna().all(axis=1)
    sub = hh.loc[keep].copy()
    log(f"adjusted model: {len(sub):,} households with an illness bill and complete covariates")
    gcols = []
    for g in adj_groups:
        sub[f"g_{g}"] = groups[g][keep].astype(float).to_numpy()
        gcols.append(f"g_{g}")
    covd = []
    for c in ["head_ageband", "cons_q_nonhealth", "province", "region"]:
        for lev in sorted(sub[c].unique())[1:]:
            sub[f"{c}_{lev:g}"] = (sub[c] == lev).astype(float)
            covd.append(f"{c}_{lev:g}")
    sub["hhsize_c"] = sub["hhsize"] - sub["hhsize"].mean()
    cols = ["const"] + gcols + covd + ["hhsize_c"]
    sub["const"] = 1.0
    Z = sub[cols].to_numpy(float)
    wz = sub[C.WEIGHT].to_numpy(float)
    pos = hh.index.get_indexer(sub.index)
    adj_rows, fit_rows = [], []
    for mk, mlabel in MARKERS.items():
        yk = sub[mk].to_numpy(float)
        if yk.sum() == 0:
            continue
        b, IF = logistic_fit(Z, yk, wz)
        # out-of-fold fit check: 5 folds grouped by PSU
        p_oof = np.zeros(len(yk))
        for tr, te in GroupKFold(n_splits=C.N_FOLDS).split(Z, yk, sub[C.PSU].to_numpy()):
            bt, _ = logistic_fit(Z[tr], yk[tr], wz[tr])
            p_oof[te] = 1 / (1 + np.exp(-np.clip(Z[te] @ bt, -30, 30)))
        p_oof = np.clip(p_oof, 1e-6, 1 - 1e-6)
        lg = np.log(p_oof / (1 - p_oof))
        slope = logistic_fit(np.column_stack([np.ones_like(lg), lg]), yk, wz)[0][1]
        fit_rows.append({"marker": mlabel, "oof_auc": roc_auc_score(yk, p_oof, sample_weight=wz),
                         "oof_calibration_slope": slope, "households": len(yk)})
        for j, g in enumerate(adj_groups):
            gi = 1 + j
            dg = sub[f"g_{g}"].to_numpy(float)
            Wg = (wz * dg).sum()
            if Wg == 0:
                continue
            Z1 = Z.copy(); Z1[:, 1:1 + len(adj_groups)] = 0; Z1[:, gi] = 1
            Z0 = Z.copy(); Z0[:, 1:1 + len(adj_groups)] = 0
            p1 = 1 / (1 + np.exp(-Z1 @ b)); p0 = 1 / (1 + np.exp(-Z0 @ b))
            delta = (wz * dg * (p1 - p0)).sum() / Wg
            G = ((Z1 * (p1 * (1 - p1))[:, None] - Z0 * (p0 * (1 - p0))[:, None]) * (wz * dg)[:, None]).sum(0) / Wg
            u = dg * (p1 - p0 - delta) / Wg + IF @ G
            uf = np.zeros(len(hh)); uf[pos] = u * wz
            se = float(np.sqrt(hdes.variance_of_scores(uf)))
            uf2 = np.zeros(len(hh)); uf2[pos] = IF[:, gi] * wz
            se_b = float(np.sqrt(hdes.variance_of_scores(uf2)))
            adj_rows.append({"group": g, "marker": mlabel,
                             "adjusted_diff_vs_flu": delta, "adj_lo": delta - tc * se, "adj_hi": delta + tc * se,
                             "odds_ratio": float(np.exp(b[gi])), "or_lo": float(np.exp(b[gi] - tc * se_b)),
                             "or_hi": float(np.exp(b[gi] + tc * se_b))})
    adj = pd.DataFrame(adj_rows)
    adj.to_csv(C.TABLES / f"rq5b_coping_adjusted{sfx}.csv", index=False)
    fit = pd.DataFrame(fit_rows)
    fit.to_csv(C.TABLES / f"rq5b_model_fit{sfx}.csv", index=False)
    log("adjusted coping models (out-of-fold fit check, 5 PSU-grouped folds):\n" + fit.round(3).to_string(index=False))
    (C.LOGS / f"rq5_illness_profiles{sfx}.log").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
