"""
Synthetic HIES-shaped data for smoke-testing the RQ1-RQ4 scripts.

The files use the same names and variables as the real pipeline outputs.
Nothing here resembles the real survey values. The private-provider effect is
known by construction (doctor fee x2.0, diagnostics x1.6, other components x1),
and wealth confounds provider choice and spending, so the test can check that
the adjusted gap recovers the true gap while the raw gap does not.

Usage: python -I make_synthetic.py <output_root>
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
root = Path(sys.argv[1])
for sub in ["00_raw/stata", "02_work", "03_derived"]:
    (root / sub).mkdir(parents=True, exist_ok=True)

N_STRATA, N_PSU, HH_PER_PSU = 30, 400, 15
strata = np.repeat(np.arange(N_STRATA), N_PSU // N_STRATA + 1)[:N_PSU]
strata[-2:] = [N_STRATA, N_STRATA + 1]                     # two singleton strata
psu_codes = 10000000 + np.arange(N_PSU) * 7
prov_of_stratum = rng.integers(1, 5, N_STRATA + 2)
psu = pd.DataFrame({"prcode": psu_codes, "pbs_stratum": 100 + strata,
                    "province": prov_of_stratum[strata], "region": rng.integers(1, 3, N_PSU),
                    "quarter": rng.integers(1, 5, N_PSU), "weight": rng.uniform(300, 3000, N_PSU),
                    "psu_wealth": rng.normal(0, 0.5, N_PSU)})

hh = psu.loc[psu.index.repeat(HH_PER_PSU)].reset_index(drop=True)
hh["hhno"] = hh.groupby("prcode").cumcount() + 1
hh["hhcode"] = hh["prcode"].astype("int64") * 1000 + hh["hhno"]
hh["wealth"] = hh["psu_wealth"] + rng.normal(0, 1, len(hh))
hh["size"] = np.clip(rng.poisson(6, len(hh)), 1, 15)

# roster
rows = []
for h in hh.itertuples():
    for i in range(1, h.size + 1):
        age = rng.integers(25, 70) if i == 1 else rng.integers(0, 80)
        rows.append((h.hhcode, i, 1 if i == 1 else rng.integers(2, 6),
                     1 if i == 1 else rng.integers(1, 3), age))
ro = pd.DataFrame(rows, columns=["hhcode", "s3dq03", "s1aq02", "s1aq03", "s1aq51"])
ro = ro.merge(hh[["hhcode", "prcode", "pbs_stratum", "weight", "province", "region", "quarter", "size", "wealth"]],
              on="hhcode")
ro["s1aq06"] = np.where(ro["s1aq51"] >= 18, 2, 1)
ro["usual_member"] = 1.0
ro["hhsize"] = ro["size"]
ro.drop(columns=["size", "wealth"]).to_stata(root / "02_work/roster_person.dta", write_index=False)

# health records: one main illness per sick person
sick = ro.loc[rng.random(len(ro)) < 0.55].copy()
focal = [21, 19, 20, 10, 12]
sick["disease"] = np.where(rng.random(len(sick)) < 0.35, rng.choice(focal, len(sick)),
                           rng.choice([5, 8, 13, 3, 28], len(sick)))
older = sick["s1aq51"] >= 40
sick.loc[~older & sick["disease"].isin([21, 19]), "disease"] = 5
sev = rng.normal(0, 1, len(sick))
p_in = 1 / (1 + np.exp(-(-2.2 + 0.8 * sick["disease"].isin([20, 10, 12]) + 0.6 * sev)))
cp = np.where(rng.random(len(sick)) < p_in, 1, np.where(rng.random(len(sick)) < 0.12, 4, 2))
cp[rng.random(len(sick)) < 0.03] = 3
sick["care_path"] = cp
sick.loc[sick["care_path"] == 3, "disease"] = np.nan
p_pri = 1 / (1 + np.exp(-(0.3 + 0.9 * sick["wealth"] + 0.3 * (sick["region"] == 2))))
sick["provider_sector"] = (rng.random(len(sick)) < p_pri).astype(int)
sick["s3dq05"] = np.where(sick["provider_sector"] == 1, rng.integers(1, 7, len(sick)),
                          rng.integers(7, 16, len(sick)))

base = {"c_transport": 300, "c_admission": 100, "c_doctor": 800, "c_medicine": 4000,
        "c_supplies": 150, "c_durables": 80, "c_diagnostics": 900, "c_room": 200,
        "c_surgery": 600, "c_attendant": 150, "c_other": 100}
priv_mult = {k: 1.0 for k in base} | {"c_doctor": 2.0, "c_diagnostics": 1.6}
dis_mult = {21: 1.2, 19: 1.6, 20: 2.5, 10: 2.2, 12: 2.4, 5: 0.6, 8: 0.7, 13: 0.8, 3: 0.6, 28: 4.0}
dm = sick["disease"].map(dis_mult).fillna(0.7).to_numpy()
inp = (sick["care_path"] == 1).to_numpy()
scale = dm * np.exp(0.35 * sick["wealth"].to_numpy() + 0.3 * sev) * np.where(inp, 3.0, 1.0)
true_gap = np.zeros(len(sick))
for k, b in base.items():
    use = rng.random(len(sick)) < (0.95 if k == "c_medicine" else (0.6 if inp.any() else 0.3))
    if k in ("c_room", "c_surgery", "c_admission"):
        use = use & inp
    mu0 = b * scale
    mu1 = mu0 * priv_mult[k]
    noise = rng.gamma(2.0, 0.5, len(sick))
    y0 = np.where(use, mu0 * noise, 0.0)
    y1 = np.where(use, mu1 * noise, 0.0)
    sick[k] = np.round(np.where(sick["provider_sector"] == 1, y1, y0))
    true_gap += y1 - y0
sick["true_gap"] = true_gap
comp = list(base)
sick["oope_total"] = sick[comp].sum(axis=1) + 10
sick.loc[sick.index[:5], "oope_total"] += 5000           # a few unallocated amounts

# copied household bills: in ~4% of households with 3+ sick members, one member's
# bill is written onto every sick member (tests copy_rule.py)
n_sick = sick.groupby("hhcode")["s3dq03"].transform("size")
cand = sick.loc[n_sick >= 3, "hhcode"].unique()
copy_hh = rng.choice(cand, size=max(1, int(0.04 * len(cand))), replace=False)
copy_cols = ["disease", "care_path", "provider_sector", "s3dq05"] + comp + ["oope_total"]
for h in copy_hh:
    idx = sick.index[sick["hhcode"] == h]
    sick.loc[idx, copy_cols] = sick.loc[idx[0], copy_cols].to_numpy()
sick["synthetic_copy"] = sick["hhcode"].isin(copy_hh).astype(int)
sick["primary_sample"] = (sick["care_path"].isin([1, 2]) & sick["disease"].notna()).astype(float)
sick["selfmed_sample"] = ((sick["care_path"] == 4) & sick["disease"].notna()).astype(float)
sick["memno"] = sick["s3dq03"]
master = sick.drop(columns=["size", "wealth"])
master.to_stata(root / "03_derived/master_health.dta", write_index=False)
truth = (sick.loc[sick["primary_sample"] == 1]
         .groupby(["disease", "care_path"])
         .apply(lambda g: np.average(g["true_gap"], weights=g["weight"]), include_groups=False)
         .rename("true_gap").reset_index())
truth.to_csv(root / "true_gaps.csv", index=False)

# consumption and quintiles
hh["cons_nonhealth"] = np.exp(12.8 + 0.5 * hh["wealth"] + 0.05 * hh["size"] + rng.normal(0, 0.2, len(hh)))
hh["cons_health"] = hh["cons_nonhealth"] * rng.uniform(0.01, 0.06, len(hh))
hh["cons_total"] = hh["cons_nonhealth"] + hh["cons_health"]
hh[["hhcode", "cons_total", "cons_health", "cons_nonhealth"]].to_stata(
    root / "02_work/household_consumption.dta", write_index=False)
pc = hh["cons_nonhealth"] / hh["size"]
hh["cons_q_nonhealth"] = pd.qcut(pc, 5, labels=False) + 1
if len(sys.argv) > 2 and sys.argv[2] == "observed":
    # test mode: the confounder is observed (20 bins of true wealth)
    hh["cons_q_nonhealth"] = pd.qcut(hh["wealth"], 20, labels=False) + 1
hh[["hhcode", "cons_q_nonhealth"]].to_stata(root / "02_work/household_quintiles.dta", write_index=False)

# housing, water, education, employment (codes only loosely tied to wealth)
def cat_from(w, k):
    return np.clip(np.round((w - w.min()) / (w.max() - w.min()) * (k - 1) + rng.normal(0, 0.8, len(w))), 0, k - 1) + 1

hs = pd.DataFrame({"hhcode": hh["hhcode"]})
for c, k in [("s5m1q01", 5), ("s5m1q03", 5), ("s5m1q05", 7), ("s5m1q06", 5), ("s5m1q07", 6),
             ("s5m1q08", 9), ("s5m1q10", 8)]:
    hs[c] = cat_from(hh["wealth"].to_numpy(), k)
hs["s5m1q04"] = np.clip(np.round(2 + hh["wealth"] + rng.normal(0, 1, len(hh))), 1, 10)
for c in ["s5m1q111a", "s5m1q112a", "s5m1q113a", "s5m1q114a", "s5m1q115a", "s5m1q116a",
          "s5m1q117a", "s5m1q118a", "s5m1q119a"]:
    hs[c] = np.where(rng.random(len(hh)) < 1 / (1 + np.exp(-hh["wealth"])), 1, 2)
hs.to_stata(root / "00_raw/stata/sec_05m1_housingchar.dta", write_index=False)
wt = pd.DataFrame({"hhcode": hh["hhcode"]})
for c, k in [("s5m2q01", 14), ("s5m2q10", 9), ("s5m2q15", 4), ("s5m2q17a", 2), ("s5m2q17b", 2)]:
    wt[c] = cat_from(hh["wealth"].to_numpy(), k)
wt.to_stata(root / "00_raw/stata/sec_05m2_watersanitation.dta", write_index=False)
ed = ro.loc[ro["s1aq51"] >= 5, ["hhcode", "s3dq03"]].rename(columns={"s3dq03": "idc"})
ed["s2bq01"] = rng.integers(1, 4, len(ed))
ed["s2bq05"] = rng.integers(0, 17, len(ed))
ed.to_stata(root / "00_raw/stata/sec_2ab_education.dta", write_index=False)
em = ro.loc[ro["s1aq51"] >= 10, ["hhcode", "s3dq03"]].rename(columns={"s3dq03": "idc"})
em["s1bq01"] = rng.integers(1, 3, len(em))
em["s1bq02"] = rng.integers(1, 19, len(em))
em.to_stata(root / "00_raw/stata/sec_1b_emp_income.dta", write_index=False)

# Section 9B coping lines (long: hhcode, code, c02) and FIES, tied to health-spending share
hh_oope = sick.groupby("hhcode")["oope_total"].sum().reindex(hh["hhcode"]).fillna(0).to_numpy()
share = hh_oope / hh["cons_total"].to_numpy()
p_cope = 1 / (1 + np.exp(-(-2.2 + 6 * share - 0.4 * hh["wealth"].to_numpy())))
rows9 = []
for h, p, wl in zip(hh["hhcode"], p_cope, hh["wealth"]):
    if rng.random() < p:
        rows9.append((h, 954, float(rng.integers(5, 200) * 1000)))
    if rng.random() < p * 0.5:
        rows9.append((h, 956, float(rng.integers(10, 300) * 1000)))
    if rng.random() < p:
        rows9.append((h, 964, float(rng.integers(5, 500) * 1000)))
        rows9.append((h, 967, float(1 if rng.random() < 0.8 else 2)))
    rows9.append((h, 951, float(max(0, rng.normal(50000, 30000)))))   # an unrelated line
pd.DataFrame(rows9, columns=["hhcode", "code", "c02"]).to_stata(root / "00_raw/stata/sec_9b.dta", write_index=False)
fies = pd.DataFrame({"hhcode": hh["hhcode"]})
for j in range(1, 9):
    fies[f"q{j}"] = np.where(rng.random(len(hh)) < p_cope * (1.2 - 0.1 * j), 1, 2).astype(float)
fies.to_stata(root / "00_raw/stata/sec_05m4_fies.dta", write_index=False)
print(f"households {len(hh):,}  persons {len(ro):,}  records {len(master):,}  "
      f"copied households {len(copy_hh)}  9B lines {len(rows9):,}")
