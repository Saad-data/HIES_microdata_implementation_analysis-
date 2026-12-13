"""
RQ6: if one benefit were added, which would move the most households out of
catastrophic spending per rupee, and who would gain?

Static microsimulation on the household file (all roster households). For each
scenario, the covered spending is removed from each household's Section 3D
total, the consumption denominator stays fixed, and che10, che25 and che10_out
are recomputed. First-round effect only: no change in use, and the cost is what
households now pay, not what the state would pay providers.

Scenarios (plan v3)
  S1  chronic outpatient medicines: c_medicine on outpatient and self-medication
      rows for the five focal illnesses
  S2  all outpatient medicines: c_medicine on all outpatient and self-medication rows
  S3  diagnostics: c_diagnostics on all illness rows
  S4  free public inpatient care: whole bill on public-provider inpatient rows
  S5  inpatient care at any provider (reach of the current design): whole bill on inpatient rows
  S6  transport for inpatient care: c_transport on inpatient rows
  S7  S1 for the highest 20% of households (weighted) by the out-of-fold Tier A
      gradient-boosting prediction for che10 (RQ4)
  S8  S1 for the poorest 20% of households (weighted) by the proxy means test (RQ4)

Outputs per scenario and copied-bill version (primary, 10a, 10b, 10c), with
design-based CIs: annual cost (Rs billion); households moved out of che10, che25
and che10_out (weighted count and percentage points); cost per household moved
out of che10; share of the benefit reaching quintiles 1-2 of non-health
consumption; share of che10 households that receive any benefit.

Internal checks: S5 cost equals the weighted inpatient illness total on the
same households (positive total consumption). Inpatient spending in
households with non-positive consumption is logged and is not part of that
comparison. cost(S1) <= cost(S2); cost(S7), cost(S8) <= cost(S1).

Requires 02_work/rq4_oof_predictions.csv (run rq4_targeting.py first). For a
copied-bill version, rq4_oof_predictions_<version>.csv is used if present.

Outputs
  04_tables/rq6_benefit_scenarios.csv
  05_figures/rq6_benefit_scenarios.png
  06_logs/rq6_benefit_simulation.log
"""

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

import copy_rule
import household as H
import oope_config as C
from svy import Design

BUDGET = 0.20
SCEN_LABEL = {
    "S1": "Chronic outpatient medicines (5 illnesses)",
    "S2": "All outpatient medicines",
    "S3": "Diagnostics",
    "S4": "Free public inpatient care",
    "S5": "Inpatient care at any provider (current design)",
    "S6": "Transport for inpatient care",
    "S7": "S1, highest 20% Tier A risk",
    "S8": "S1, poorest 20% by proxy means test",
}

def top_share(score, w, share):
    o = np.argsort(-score, kind="stable")
    cw = np.cumsum(w[o]) / w.sum()
    sel = np.zeros(len(score), bool)
    sel[o[cw <= share]] = True
    return sel

def removed_by_record(m, scen, enrolled):
    cp = m["care_path"].to_numpy()
    ill = m["disease"].notna().to_numpy()
    focal = m["disease"].isin(list(C.FOCAL)).to_numpy()
    outp = np.isin(cp, [2, 4])
    inp = cp == 1
    pub = (m["provider_sector"] == 0).to_numpy()
    med = m["c_medicine"].to_numpy(float)
    tot = m[C.TOTAL].to_numpy(float)
    if scen == "S1":
        return np.where(outp & focal, med, 0.0)
    if scen == "S2":
        return np.where(outp & ill, med, 0.0)
    if scen == "S3":
        return np.where(np.isin(cp, [1, 2, 4]) & ill, m["c_diagnostics"].to_numpy(float), 0.0)
    if scen == "S4":
        return np.where(inp & pub, tot, 0.0)
    if scen == "S5":
        return np.where(inp, tot, 0.0)
    if scen == "S6":
        return np.where(inp, m["c_transport"].to_numpy(float), 0.0)
    if scen in ("S7", "S8"):
        base = removed_by_record(m, "S1", None)
        return np.where(m["hhcode"].isin(enrolled[scen]).to_numpy(), base, 0.0)
    raise ValueError(scen)

def main():
    C.require_real_unlock("rq6_benefit_simulation.py")
    C.ensure_dirs()
    lines = []

    def log(s=""):
        print(s, flush=True)
        lines.append(s)

    m0, r, cons, q, all_psus = H.load_base()
    flagged = copy_rule.flag_copies(m0)
    log("copied-bill rule:\n" + copy_rule.summary(flagged).to_string(index=False))
    base_hh = H.household_frame(r, cons, q)
    rows = []
    for version in copy_rule.VERSIONS:
        m = copy_rule.apply(flagged, version)
        hh = H.add_spending(base_hh, m)
        hh = hh.loc[hh["cons_total"] > 0].reset_index(drop=True)
        des = Design(hh[C.PSU], hh[C.STRATUM], hh[C.WEIGHT], all_psus, singleunit="centered")
        tc = stats.t.ppf(0.975, des.df)
        w = hh[C.WEIGHT].to_numpy(float)

        oof_path = C.WORK / f"rq4_oof_predictions_{version}.csv"
        if not oof_path.exists():
            oof_path = C.WORK / "rq4_oof_predictions.csv"
        oof = pd.read_csv(oof_path)
        sc = hh[["hhcode", C.WEIGHT]].merge(oof[["hhcode", "p_che10_A_gbm", "pmt_score"]], on="hhcode", how="left")
        if sc[["p_che10_A_gbm", "pmt_score"]].isna().any().any():
            raise SystemExit(f"{oof_path.name} lacks scores for some households")
        enrolled = {
            "S7": set(sc.loc[top_share(sc["p_che10_A_gbm"].to_numpy(), w, BUDGET), "hhcode"]),
            "S8": set(sc.loc[top_share(sc["pmt_score"].to_numpy(), w, BUDGET), "hhcode"]),
        }
        log(f"\n=== version {version}: households {len(hh):,}; scores from {oof_path.name}")

        cons_t = hh["cons_total"].to_numpy(float)
        poor = (hh["cons_q_nonhealth"] <= 2).to_numpy(float)
        che10_0 = hh["che10"].to_numpy(float)
        cost_by = {}
        for scen in SCEN_LABEL:
            rem = removed_by_record(m, scen, enrolled)
            rem_out = np.where(m["care_path"].isin([2, 4]).to_numpy(), rem, 0.0)
            agg = (pd.DataFrame({"hhcode": m["hhcode"].to_numpy(), "rem": rem, "rem_out": rem_out})
                   .groupby("hhcode").sum())
            R = agg["rem"].reindex(hh["hhcode"]).fillna(0).to_numpy()
            Ro = agg["rem_out"].reindex(hh["hhcode"]).fillna(0).to_numpy()
            new = hh["hh_oope"].to_numpy() - R
            new_out = hh["hh_oope_out"].to_numpy() - Ro
            moved = {}
            for name, before, after_num, t in [("che10", "che10", new, 0.10), ("che25", "che25", new, 0.25),
                                               ("che10_out", "che10_out", new_out, 0.10)]:
                after = (after_num / cons_t > t).astype(float)
                moved[name] = hh[before].to_numpy(float) - after
            cost = des.total(R)
            cost_by[scen] = cost["estimate"]
            n10 = des.total(moved["che10"])
            pp10 = des.mean(moved["che10"])
            n25 = des.total(moved["che25"])
            nout = des.total(moved["che10_out"])
            per = des.ratio(R, moved["che10"]) if moved["che10"].sum() > 0 else \
                {"estimate": np.nan, "ci_low": np.nan, "ci_high": np.nan}
            to_poor = des.ratio(R * poor, R) if R.sum() > 0 else {"estimate": np.nan, "ci_low": np.nan, "ci_high": np.nan}
            reach = des.ratio(che10_0 * (R > 0), che10_0)
            rows.append({"version": version, "scenario": scen, "benefit": SCEN_LABEL[scen],
                         "cost_rs_bn": cost["estimate"] / 1e9, "cost_lo": cost["ci_low"] / 1e9,
                         "cost_hi": cost["ci_high"] / 1e9,
                         "households_out_che10": n10["estimate"], "out_che10_lo": n10["ci_low"],
                         "out_che10_hi": n10["ci_high"],
                         "che10_pp_reduction": 100 * pp10["estimate"], "che10_pp_lo": 100 * pp10["ci_low"],
                         "che10_pp_hi": 100 * pp10["ci_high"],
                         "households_out_che25": n25["estimate"], "out_che25_lo": n25["ci_low"],
                         "out_che25_hi": n25["ci_high"],
                         "households_out_che10_out": nout["estimate"],
                         "cost_per_household_out_che10_rs": per["estimate"], "cost_per_hh_lo": per["ci_low"],
                         "cost_per_hh_hi": per["ci_high"],
                         "share_benefit_q1_q2": to_poor["estimate"], "share_q1_q2_lo": to_poor["ci_low"],
                         "share_q1_q2_hi": to_poor["ci_high"],
                         "share_che10_households_reached": reach["estimate"]})
            log(f"{scen} {SCEN_LABEL[scen]:46s} cost Rs {cost['estimate']/1e9:8.2f} bn  "
                f"out of che10 {n10['estimate']:>11,.0f} ({100*pp10['estimate']:.2f} pp)  "
                f"Rs/household {per['estimate']:>11,.0f}  to Q1-Q2 {100*to_poor['estimate']:5.1f}%")

        # internal checks
        # compare on the same households: RQ6 drops households with non-positive consumption
        inp_ill = (m["care_path"].eq(1) & m["disease"].notna()).to_numpy()
        in_hh = m["hhcode"].isin(set(hh["hhcode"])).to_numpy()
        rd = Design(m[C.PSU], m[C.STRATUM], m[C.WEIGHT], all_psus)
        inp_total = rd.total(np.where(inp_ill & in_hh, m[C.TOTAL], 0.0))["estimate"]
        inp_dropped = rd.total(np.where(inp_ill & ~in_hh, m[C.TOTAL], 0.0))["estimate"]
        log(f"check S5 cost vs RQ1 inpatient illness total (same households): "
            f"{cost_by['S5']/1e9:.4f} vs {inp_total/1e9:.4f} Rs bn; "
            f"inpatient spending in households with non-positive consumption {inp_dropped/1e9:.4f} Rs bn")
        log(f"check order: S1 <= S2 {cost_by['S1'] <= cost_by['S2'] + 1e-6}; "
            f"S7 <= S1 {cost_by['S7'] <= cost_by['S1'] + 1e-6}; S8 <= S1 {cost_by['S8'] <= cost_by['S1'] + 1e-6}")

    out = pd.DataFrame(rows)
    out.to_csv(C.TABLES / "rq6_benefit_scenarios.csv", index=False)

    p = out[out["version"] == "primary"].copy()
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    lab = p["scenario"] + "  " + p["benefit"]
    axes[0].barh(lab, p["cost_rs_bn"], xerr=[p["cost_rs_bn"] - p["cost_lo"], p["cost_hi"] - p["cost_rs_bn"]],
                 color="#3f5f7f", capsize=2)
    axes[0].set_xlabel("Annual cost (Rs billion), 95% CI")
    axes[1].barh(lab, p["che10_pp_reduction"],
                 xerr=[p["che10_pp_reduction"] - p["che10_pp_lo"], p["che10_pp_hi"] - p["che10_pp_reduction"]],
                 color="#7a1f2b", capsize=2)
    axes[1].set_xlabel("Households moved out of che10 (percentage points), 95% CI")
    axes[0].invert_yaxis()
    for a in axes:
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(C.FIGURES / "rq6_benefit_scenarios.png", dpi=200)
    plt.close(fig)
    (C.LOGS / "rq6_benefit_simulation.log").write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
