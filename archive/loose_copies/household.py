"""
Household frame shared by RQ5 and RQ6: every roster household, its Section 3D
spending (zero if it has no row), Section 6 consumption, the author quintile of
per-capita non-health consumption, and the catastrophic-spending flags.

Catastrophic spending (WHO SDG 3.8.2 budget share):
  che10      Section 3D household total / total consumption > 10%
  che25      ... > 25%
  che10_out  outpatient + self-medication Section 3D spending / total consumption > 10%
"""

import numpy as np
import pandas as pd

import oope_config as C


def load_base():
    m = pd.read_stata(C.MASTER, convert_categoricals=False)
    r = pd.read_stata(C.ROSTER, convert_categoricals=False)
    cons = pd.read_stata(C.HH_CONSUMPTION, convert_categoricals=False)
    q = pd.read_stata(C.HH_QUINTILES, convert_categoricals=False)
    for c in C.COMPONENTS:
        m[c] = m[c].fillna(0)
    m["c_unalloc"] = (m[C.TOTAL] - m[C.COMPONENTS].sum(axis=1)).clip(lower=0)
    all_psus = (r[[C.PSU, C.STRATUM]].drop_duplicates()
                .rename(columns={C.PSU: "psu", C.STRATUM: "stratum"}))
    return m, r, cons, q, all_psus


def household_frame(r, cons, q):
    hh = (r.groupby("hhcode")
          .agg(prcode=(C.PSU, "first"), pbs_stratum=(C.STRATUM, "first"),
               weight=(C.WEIGHT, "first"), province=("province", "first"),
               region=("region", "first"), hhsize=("hhsize", "first"))
          .reset_index())
    head = (r.loc[r["s1aq02"] == 1, ["hhcode", "s1aq51", "s1aq03"]].drop_duplicates("hhcode")
            .rename(columns={"s1aq51": "head_age", "s1aq03": "head_sex"}))
    hh = hh.merge(head, on="hhcode", how="left")
    hh["head_ageband"] = pd.cut(hh["head_age"], [-1, 29, 44, 59, 200], labels=[1, 2, 3, 4]).astype(float)
    hh = hh.merge(cons[["hhcode", "cons_total", "cons_nonhealth"]], on="hhcode", how="left")
    hh = hh.merge(q[["hhcode", "cons_q_nonhealth"]], on="hhcode", how="left")
    return hh


def add_spending(hh, m):
    """Household Section 3D totals from the rows in m (already filtered by version)."""
    out = np.where(m["care_path"].isin([2, 4]), m[C.TOTAL], 0.0)
    s = (m.assign(oope_out=out).groupby("hhcode")
         .agg(hh_oope=(C.TOTAL, "sum"), hh_oope_out=("oope_out", "sum")).reset_index())
    hh = hh.drop(columns=[c for c in ("hh_oope", "hh_oope_out") if c in hh.columns])
    hh = hh.merge(s, on="hhcode", how="left")
    hh[["hh_oope", "hh_oope_out"]] = hh[["hh_oope", "hh_oope_out"]].fillna(0)
    ok = hh["cons_total"] > 0
    for name, num, t in [("che10", "hh_oope", 0.10), ("che25", "hh_oope", 0.25),
                         ("che10_out", "hh_oope_out", 0.10)]:
        hh[name] = np.where(ok, (hh[num] / hh["cons_total"] > t).astype(float), np.nan)
    return hh
