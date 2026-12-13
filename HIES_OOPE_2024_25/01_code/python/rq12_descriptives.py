"""
RQ1 and RQ2: design-based descriptive estimates.

RQ1  For each named illness, what share of out-of-pocket spending falls in
     inpatient care, outpatient care and self-medication? The headline figure
     is the share outside inpatient care, the part the main financial
     protection scheme does not pay for.
RQ2  Within each illness, provider sector and care pathway, what does the
     money buy? Component shares are ratios of weighted totals, with
     linearised 95% CIs.

Outputs
  04_tables/rq1_pathway_shares.csv
  04_tables/rq2_composition.csv
  05_figures/rq1_pathway_shares.png
  05_figures/rq2_composition_<pathway>.png
  06_logs/rq12_descriptives.log
"""

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import oope_config as C
from svy import Design, weighted_quantile

PALETTE = ["#7a1f2b", "#b0485a", "#d98a95", "#3f5f7f", "#7f9fbf", "#c9d6e3",
           "#5b7b4a", "#9cb88a", "#8c6d46", "#c7a77a", "#6e6e6e", "#bdbdbd"]

def load():
    m = pd.read_stata(C.MASTER, convert_categoricals=False)
    r = pd.read_stata(C.ROSTER, convert_categoricals=False)
    all_psus = (r[[C.PSU, C.STRATUM]].drop_duplicates()
                .rename(columns={C.PSU: "psu", C.STRATUM: "stratum"}))
    comp_sum = m[C.COMPONENTS].fillna(0).sum(axis=1)
    m["c_unalloc"] = (m[C.TOTAL] - comp_sum).clip(lower=0)
    return m, all_psus

def rq1(m, des, log):
    illness = m["care_path"].isin([1, 2, 4]) & m["disease"].notna()
    y = m[C.TOTAL].to_numpy(float)
    groups = [("All illnesses", illness)]
    for code, name in {**C.FOCAL, **C.DESCRIPTIVE_ONLY}.items():
        groups.append((name, illness & (m["disease"] == code)))
    groups.append(("Flu/fever", illness & (m["disease"] == 5)))

    rows = []
    for name, dom in groups:
        dom = dom.to_numpy()
        tot = des.total(y, dom)
        row = {"illness": name, "records": int(dom.sum()),
               "weighted_total_rs": tot["estimate"], "weighted_total_se": tot["se"]}
        for p, pname in [(1, "inpatient"), (2, "outpatient"), (4, "selfmed")]:
            r = des.ratio(y * (m["care_path"].to_numpy() == p), y, dom)
            row[f"share_{pname}"] = r["estimate"]
            row[f"share_{pname}_lo"] = r["ci_low"]
            row[f"share_{pname}_hi"] = r["ci_high"]
        out = des.ratio(y * (m["care_path"].to_numpy() != 1), y, dom)
        row["share_outside_inpatient"] = out["estimate"]
        row["share_outside_inpatient_lo"] = out["ci_low"]
        row["share_outside_inpatient_hi"] = out["ci_high"]
        rows.append(row)
        log(f"{name:24s} n={row['records']:>6}  outside inpatient "
            f"{100*out['estimate']:5.1f}% [{100*out['ci_low']:.1f}, {100*out['ci_high']:.1f}]")
    t = pd.DataFrame(rows)
    t.to_csv(C.TABLES / "rq1_pathway_shares.csv", index=False)

    fig, ax = plt.subplots(figsize=(8, 0.45 * len(t) + 1.2))
    left = np.zeros(len(t))
    for col, lab, colr in [("share_inpatient", "Inpatient", PALETTE[0]),
                           ("share_outpatient", "Outpatient", PALETTE[3]),
                           ("share_selfmed", "Self-medication", PALETTE[6])]:
        v = 100 * t[col].fillna(0).to_numpy()
        ax.barh(t["illness"], v, left=left, color=colr, label=lab)
        left += v
    ax.invert_yaxis()
    ax.set_xlabel("Share of weighted out-of-pocket spending (%)")
    ax.set_xlim(0, 100)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(C.FIGURES / "rq1_pathway_shares.png", dpi=200)
    plt.close(fig)
    return t

def rq2(m, des, log):
    prim = (m["primary_sample"] == 1).to_numpy()
    y = m[C.TOTAL].to_numpy(float)
    comps = C.COMPONENTS + ["c_unalloc"]
    rows = []
    for code, name in {**C.FOCAL, **C.DESCRIPTIVE_ONLY}.items():
        for p in (2, 1):
            for s in (0, 1):
                dom = prim & (m["disease"].to_numpy() == code) & \
                      (m["care_path"].to_numpy() == p) & (m["provider_sector"].to_numpy() == s)
                n = int(dom.sum())
                row = {"illness": name, "disease_code": code, "pathway": C.CARE[p],
                       "sector": C.SECTOR[s], "records": n,
                       "psus": int(m.loc[dom, C.PSU].nunique()),
                       "weighted_records": float(m.loc[dom, C.WEIGHT].sum())}
                if n == 0:
                    rows.append(row)
                    continue
                mu = des.mean(y, dom)
                row.update(mean_rs=mu["estimate"], mean_lo=mu["ci_low"], mean_hi=mu["ci_high"],
                           median_rs=weighted_quantile(y[dom], m.loc[dom, C.WEIGHT], 0.5),
                           p25_rs=weighted_quantile(y[dom], m.loc[dom, C.WEIGHT], 0.25),
                           p75_rs=weighted_quantile(y[dom], m.loc[dom, C.WEIGHT], 0.75))
                for c in comps:
                    r = des.ratio(m[c].fillna(0).to_numpy(float), y, dom)
                    row[f"share_{c}"] = r["estimate"]
                    row[f"share_{c}_lo"] = r["ci_low"]
                    row[f"share_{c}_hi"] = r["ci_high"]
                row["flag_small_cell"] = n < 30 or row["psus"] < 20
                rows.append(row)
                log(f"{name:22s} {C.CARE[p]:10s} {C.SECTOR[s]:7s} n={n:>5}  "
                    f"mean Rs {row['mean_rs']:>9,.0f}  medicines {100*row['share_c_medicine']:5.1f}%")
    t = pd.DataFrame(rows)
    t.to_csv(C.TABLES / "rq2_composition.csv", index=False)

    for p in ("Outpatient", "Inpatient"):
        sub = t[(t["pathway"] == p) & (t["records"] > 0)].copy()
        if sub.empty:
            continue
        sub["label"] = sub["illness"] + " / " + sub["sector"]
        fig, ax = plt.subplots(figsize=(9, 0.42 * len(sub) + 1.5))
        left = np.zeros(len(sub))
        # The 23 unallocated amounts are a footnote, not a bar in the figure.
        for c, colr in zip([c for c in comps if c != "c_unalloc"], PALETTE):
            v = 100 * sub[f"share_{c}"].fillna(0).to_numpy()
            ax.barh(sub["label"], v, left=left, color=colr, label=C.COMPONENT_LABELS[c])
            left += v
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.set_xlabel(f"Share of weighted spending, {p.lower()} care (%)")
        ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        fig.tight_layout()
        fig.savefig(C.FIGURES / f"rq2_composition_{p.lower()}.png", dpi=200)
        plt.close(fig)
    return t

def main():
    C.require_real_unlock("rq12_descriptives.py")
    C.ensure_dirs()
    lines = []

    def log(s):
        print(s)
        lines.append(s)

    m, all_psus = load()
    for singleunit in ("centered", "scaled"):
        des = Design(m[C.PSU], m[C.STRATUM], m[C.WEIGHT], all_psus, singleunit=singleunit)
        log(f"=== design: {des.describe()}")
        if singleunit == "centered":
            prim = (m["primary_sample"] == 1).to_numpy()
            mu = des.mean(m[C.TOTAL].to_numpy(float), prim)
            log(f"primary-sample mean Rs {mu['estimate']:,.1f}  SE {mu['se']:,.1f}")
            log("=== RQ1 pathway shares")
            rq1(m, des, log)
            log("=== RQ2 composition")
            rq2(m, des, log)
        else:
            prim = (m["primary_sample"] == 1).to_numpy()
            mu = des.mean(m[C.TOTAL].to_numpy(float), prim)
            log(f"check, scaled singletons: primary-sample mean SE {mu['se']:,.1f}")
    (C.LOGS / "rq12_descriptives.log").write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
