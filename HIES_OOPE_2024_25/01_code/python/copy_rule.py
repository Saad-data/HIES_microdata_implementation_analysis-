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
  10d      equal allocation of every group collapsed under 10b, flu included.
           No flu exemption applies. The pairs added under 10c are not
           divided. Each component and the total are divided by the group
           size. Household component totals match 10b. Person counts need not.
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
    if version == "10d":
        return allocate_10d(m)
    if f"keep_{version}" not in m.columns:
        m = flag_copies(m)
    return m.loc[m[f"keep_{version}"]].copy()

def allocate_10d(m):
    """Equal allocation of every group collapsed under 10b.

    That set includes flu and fever. The 10a exemption is not applied. The
    extra pairs in 10c are not divided. Rows are kept, and each component
    and the total are divided by the group size.
    """
    if C.ALLOCATION_10D_GROUPS != "10b":
        raise ValueError("10d is defined on the 10b groups only.")
    if "copy_n" not in m.columns:
        m = flag_copies(m)
    out = m.copy()
    big = out["copy_n"] >= 3
    scale = out["copy_n"].where(big, 1).astype(float)
    for col in list(C.COMPONENTS) + [C.TOTAL]:
        if col not in out.columns:
            continue
        out[col] = out[col].astype(float) / scale
    out["allocated_10d"] = big
    return out


def household_totals(m, cols=None):
    cols = cols or (list(C.COMPONENTS) + [C.TOTAL])
    cols = [c for c in cols if c in m.columns]
    return m.groupby("hhcode", sort=False)[cols].sum()


def reconciliation_gap(m):
    """Largest absolute gap between 10d and 10b household component totals.

    Person counts and which bill is the largest single record may differ.
    Those differences are the sensitivity. A gap in the household totals is a
    coding error.
    """
    flagged = m if "copy_n" in m.columns else flag_copies(m)
    left = household_totals(allocate_10d(flagged))
    right = household_totals(apply(flagged, "10b"))
    both = left.index.intersection(right.index)
    if len(both) == 0:
        return 0.0
    return float((left.loc[both] - right.loc[both]).abs().to_numpy().max())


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
