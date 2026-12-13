"""
Copied-bill rule (plan v3, sensitivity 10), shared by RQ1-RQ6.

A copied group is three or more Section 3D rows in one household with the same
illness, provider code, care type, and the same amount on every component and
on the total. In each collapsed group the oldest member's row is kept; if ages
tie or age is missing, the lowest person id is kept. The kept row keeps its own
amount.

  primary  every row kept
  10a      collapse every copied group, except flu/fever (code 5) treated as
           outpatient or self-medication with a shared bill of Rs 10,000 or less
  10b      collapse every copied group, flu included
  10c      10a, plus pairs that are a non-flu inpatient bill at a private
           hospital (provider 1) with no admission, room or surgery charge
"""

import numpy as np
import pandas as pd

import oope_config as C

VERSIONS = ["primary", "10a", "10b", "10c"]
FLU = 5
FLU_LIMIT = 10_000


def flag_copies(m):
    """Adds copy_gid, copy_n and keep_<version> columns. Returns a copy."""
    m = m.copy()
    comps = m[C.COMPONENTS].fillna(0)
    key = pd.concat([m[["hhcode", "disease", "s3dq05", "care_path"]], comps, m[[C.TOTAL]]], axis=1)
    m["copy_gid"] = key.groupby(list(key.columns), dropna=False, sort=False).ngroup()
    m["copy_n"] = m.groupby("copy_gid")["copy_gid"].transform("size")

    age = m["s1aq51"].fillna(-1) if "s1aq51" in m.columns else pd.Series(-1, index=m.index)
    order = pd.DataFrame({"gid": m["copy_gid"], "age": -age, "pid": m["s3dq03"]}, index=m.index)
    first = order.sort_values(["gid", "age", "pid"]).groupby("gid").head(1).index
    is_first = m.index.isin(first)

    big = m["copy_n"] >= 3
    flu_small = (m["disease"] == FLU) & m["care_path"].isin([2, 4]) & (m[C.TOTAL] <= FLU_LIMIT)
    pair_inpatient = ((m["copy_n"] == 2) & (m["disease"] != FLU) & m["disease"].notna()
                      & (m["care_path"] == 1) & (m["s3dq05"] == 1)
                      & (comps[["c_admission", "c_room", "c_surgery"]].sum(axis=1) == 0))

    collapse_b = big
    collapse_a = big & ~flu_small
    collapse_c = collapse_a | pair_inpatient
    m["keep_primary"] = True
    m["keep_10a"] = ~collapse_a | is_first
    m["keep_10b"] = ~collapse_b | is_first
    m["keep_10c"] = ~collapse_c | is_first
    return m


def apply(m, version):
    if version == "primary":
        return m
    if f"keep_{version}" not in m.columns:
        m = flag_copies(m)
    return m.loc[m[f"keep_{version}"]].copy()


def summary(m):
    """Rows and households dropped under each version."""
    if "keep_10a" not in m.columns:
        m = flag_copies(m)
    rows = []
    for v in VERSIONS[1:]:
        drop = ~m[f"keep_{v}"]
        rows.append({"version": v, "rows_dropped": int(drop.sum()),
                     "households_affected": int(m.loc[drop, "hhcode"].nunique()),
                     "psus_affected": int(m.loc[drop, C.PSU].nunique())})
    return pd.DataFrame(rows)
