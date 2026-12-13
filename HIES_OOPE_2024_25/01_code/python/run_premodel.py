"""
Pre-model pipeline for the HIES 2024-25 OOPE project.

Stata is not installed on this machine. This script runs the steps the
implementation plan allows before the headline GLM:

  inventory, roster build, Section 3D recodes, linkage audit,
  component-total reconciliation, quality checks, sample flags,
  cell-size audit.

It does not estimate the gamma GLM, two-part models, or gap decomposition.
The stratum is derived from the processing code and the script stops if
that parse disagrees with region or quarter. Consumption quintiles are
tested against the published household counts and are not written onto
the master file.

Raw files in 00_raw are read only.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "00_raw"
WORK = ROOT / "02_work"
DERIVED = ROOT / "03_derived"
TABLES = ROOT / "04_tables"
LOGS = ROOT / "06_logs"

def survey_mean(frame, outcome, subpop, weight="weight", psu="prcode", stratum="pbs_stratum"):
    """Taylor-linearized subpopulation mean.

    Singleton strata use Stata's centred rule: the PSU total is centred
    on the grand mean of PSU totals. Strata with two or more PSUs use
    the usual n/(n-1) correction. The design keeps every PSU, including
    those with no subpopulation rows.
    """
    need = [outcome, subpop, weight, psu, stratum]
    d = frame[need].copy()
    d = d.dropna(subset=[weight, psu, stratum])
    inside = d[subpop].fillna(0).to_numpy() == 1
    w = d[weight].to_numpy()
    y = d[outcome].to_numpy()
    denom = (w * inside).sum()
    mean = (w * inside * y).sum() / denom
    d["score"] = w * inside * (y - mean)
    psu_score = d.groupby([stratum, psu], as_index=False)["score"].sum()
    grand = psu_score["score"].mean()
    variance = 0.0
    singletons = 0
    for _, group in psu_score.groupby(stratum):
        n_psu = len(group)
        if n_psu == 1:
            singletons += 1
            variance += (group["score"].iloc[0] - grand) ** 2
        else:
            deviation = group["score"] - group["score"].mean()
            variance += (n_psu / (n_psu - 1.0)) * float((deviation ** 2).sum())
    se = float(np.sqrt(variance) / denom)
    n_psu = int(psu_score[psu].nunique())
    n_strata = int(psu_score[stratum].nunique())
    return {
        "mean": float(mean),
        "se": se,
        "psus": n_psu,
        "strata": n_strata,
        "singletons": singletons,
        "design_df": n_psu - n_strata,
    }

DISEASE = {
    1: "Road accident",
    2: "Fracture",
    3: "Diarrhoeal disorder",
    4: "Pneumonia",
    5: "Flu/fever",
    6: "Malaria",
    7: "Typhoid",
    8: "Chest/throat infection",
    9: "Asthma",
    10: "Liver or kidney disease",
    11: "Immunisable disease",
    12: "Stroke/paralysis",
    13: "Muscular pain",
    14: "Depression/psychological",
    15: "Eye/ENT",
    16: "Ulcer",
    17: "Hepatitis",
    18: "Tuberculosis",
    19: "Diabetes",
    20: "Heart disease",
    21: "High blood pressure",
    22: "Gynaecological issue",
    23: "Dog/snake bite",
    24: "Dental care",
    25: "Burns",
    26: "Brain haemorrhage",
    27: "AIDS",
    28: "Cancer",
    29: "Other illness",
}

CARE = {1: "Inpatient", 2: "Outpatient", 3: "Unrelated to illness", 4: "Self-medication"}
SECTOR = {0: "Public", 1: "Private"}
PROVIDER = {
    1: "Private hospital",
    2: "Private doctor clinic",
    3: "Homeopath, hakeem, herbalist, or dai",
    4: "Pharmacy or shop",
    5: "Private laboratory",
    6: "Other private",
    7: "Government hospital",
    8: "Dispensary, MCH, BHU, or RHC",
    9: "Lady health visitor",
    10: "Lady health worker",
    11: "Military hospital",
    12: "Social security hospital",
    13: "Railway hospital",
    14: "Autonomous or semi-government hospital",
    15: "Public laboratory",
}

COMPONENTS = [
    "c_transport",
    "c_admission",
    "c_doctor",
    "c_medicine",
    "c_supplies",
    "c_durables",
    "c_diagnostics",
    "c_room",
    "c_surgery",
    "c_attendant",
    "c_other",
]

def main() -> None:
    log_lines = []

    def log(msg: str) -> None:
        print(msg)
        log_lines.append(msg)

    health = pd.read_stata(
        RAW / "health_balance" / "sec_3d_outofpockethealthexp.dta",
        convert_categoricals=False,
    )
    roster = pd.read_stata(RAW / "stata" / "plist_roster.dta", convert_categoricals=False)
    balance = pd.read_stata(
        RAW / "health_balance" / "balancesheet.dta", convert_categoricals=False
    )
    info = pd.read_stata(RAW / "stata" / "section_info.dta", convert_categoricals=False)
    weight = pd.read_stata(RAW / "stata" / "weight.dta", convert_categoricals=False)
    educ = pd.read_stata(RAW / "stata" / "sec_2ab_education.dta", convert_categoricals=False)

    log("=== INVENTORY ===")
    for name, df in [
        ("health", health),
        ("roster", roster),
        ("balance", balance),
        ("section_info", info),
        ("weight", weight),
        ("education", educ),
    ]:
        log(f"{name}: {len(df):,} rows, {df.shape[1]} columns")

    for col, lo, hi in [("s3dq04", 1, 4), ("s3dq05", 1, 15), ("s3dq06", 1, 29)]:
        ok = bool(health[col].dropna().between(lo, hi).all())
        log(f"{col} within {lo}-{hi} when non-missing: {ok}")
        log(health[col].value_counts(dropna=False).sort_index().to_string())
        log("")
        assert ok

    assert (info["fstatus"] == 1).all()
    assert set(health["hhcode"]) <= set(info["hhcode"])
    assert set(health["hhcode"]) <= set(balance["hhcode"])

    log("cost components")
    log(health[["s3dq08", "s3dq09", "s3dq10", "s3dq11", "s3dq12", "s3dq13",
                "s3dq14", "s3dq15", "s3dq16", "s3dq17", "s3dq18", "s3dq19"]]
        .describe().T[["count", "mean", "min", "50%", "max"]].to_string())

    assert balance["hhcode"].is_unique
    assert info["hhcode"].is_unique
    assert weight["prcode"].is_unique
    assert roster.groupby("prcode")["weight"].nunique(dropna=False).max() == 1

    # A blank person id is not a duplicate person. pandas would otherwise
    # treat every missing s3dq03 in the same household as the same key.
    keyed = health.loc[health["s3dq03"].notna()]
    extra_person = int(keyed.duplicated(["hhcode", "s3dq03"]).sum())
    extra_record = int(keyed.duplicated(["hhcode", "s3dq03", "s3dq06", "s3dq05", "s3dq04"]).sum())
    log(f"health rows with a blank person id: {int(health['s3dq03'].isna().sum())}")
    log(f"extra rows on a non-missing household-person id: {extra_person}")
    log(f"duplicate non-missing household-person-illness-provider-pathway rows: {extra_record}")
    care_split = (
        keyed.dropna(subset=["s3dq06", "s3dq05"])
        .groupby(["hhcode", "s3dq03", "s3dq06", "s3dq05"])["s3dq04"]
        .nunique()
    )
    log(f"person-disease-provider keys with more than one care type: {int((care_split > 1).sum())}")

    # PBS 8-digit PSU code: positions I–III stratum, IV urban/rural, V quarter, VI–VIII PSU.
    roster = roster.copy()
    assert roster["prcode"].notna().all()
    pr_text = roster["prcode"].astype("Int64").astype(str)
    pr_lengths = pr_text.str.len().value_counts().sort_index()
    log("=== PBS PROCESSING CODE ===")
    log("prcode length counts")
    log(pr_lengths.to_string())
    assert (pr_text.str.len() == 8).all()
    pr8 = pr_text
    roster["pbs_stratum"] = pr8.str[:3].astype(int)
    roster["encoded_region"] = pr8.str[3].astype(int)
    roster["encoded_quarter"] = pr8.str[4].astype(int)
    roster["ict"] = (pr8.str[0] == "6").astype(int)
    region_mismatch = int((roster["encoded_region"] != roster["region"]).sum())
    quarter_mismatch = int((roster["encoded_quarter"] != roster["quater"]).sum())
    log(f"region mismatches against position IV: {region_mismatch}")
    log(f"quarter mismatches against position V: {quarter_mismatch}")
    log(f"strata: {roster['pbs_stratum'].nunique()}")
    log(f"PSUs: {roster['prcode'].nunique()}")
    psu_by_stratum = (
        roster[["pbs_stratum", "prcode"]].drop_duplicates()
        .groupby("pbs_stratum").size()
    )
    n_singleton = int((psu_by_stratum == 1).sum())
    log(f"singleton strata: {n_singleton}")
    stratum_ok = region_mismatch == 0 and quarter_mismatch == 0
    log(f"stratum derivation accepted: {stratum_ok}")
    assert stratum_ok
    hh_keys = roster.drop_duplicates("hhcode")
    built_11 = hh_keys["prcode"].astype("int64") * 1000 + hh_keys["hhno"].astype("int64")
    built_10 = hh_keys["prcode"].astype("int64") * 100 + hh_keys["hhno"].astype("int64")
    hh_int = hh_keys["hhcode"].round().astype("int64")
    log(f"households where hhcode equals prcode*100 + hhno: {int((built_10 == hh_int).sum())}")
    log(f"households where hhcode equals prcode*1000 + hhno: {int((built_11 == hh_int).sum())}")
    assert (built_11 == hh_int).all()
    log(f"ICT households (processing code starts with 6): {int(roster.loc[roster['ict']==1, 'hhcode'].nunique())}")
    assert (roster.loc[roster["ict"] == 1, "province"] == 2).all()

    roster["usual_member"] = np.where(roster["s1aq10"].notna(), (roster["s1aq10"] == 1).astype(float), np.nan)
    hhsize = (
        roster.loc[roster["usual_member"] == 1]
        .groupby("hhcode", as_index=False)
        .size()
        .rename(columns={"size": "hhsize"})
    )
    hhsize.to_stata(WORK / "hhsize.dta", write_index=False, version=118)

    person_keys = int(roster.duplicated(["hhcode", "idc"]).sum())
    log(f"duplicate roster hhcode-idc: {person_keys}")
    assert person_keys == 0

    keep_cols = [
        "hhcode", "idc", "prcode", "province", "region", "quater", "weight", "ict",
        "pbs_stratum", "encoded_region", "encoded_quarter",
        "s1aq02", "s1aq03", "s1aq04", "s1aq51", "s1aq06", "s1aq10", "usual_member",
    ]
    person = roster[keep_cols].rename(columns={"idc": "s3dq03", "quater": "quarter"})
    person = person.merge(hhsize, on="hhcode", how="left", indicator=True)
    log("roster to household-size merge")
    log(person["_merge"].value_counts().to_string())
    missing_size = int((person["_merge"] != "both").sum())
    assert missing_size == 0
    person = person.drop(columns="_merge")
    person.to_stata(WORK / "roster_person.dta", write_index=False, version=118)

    # Health recodes.
    h = health.copy()
    h = h.rename(columns={
        "s3dq19": "oope_total",
        "s3dq08": "c_transport",
        "s3dq09": "c_admission",
        "s3dq10": "c_doctor",
        "s3dq11": "c_medicine",
        "s3dq12": "c_supplies",
        "s3dq13": "c_durables",
        "s3dq14": "c_diagnostics",
        "s3dq15": "c_room",
        "s3dq16": "c_surgery",
        "s3dq17": "c_attendant",
        "s3dq18": "c_other",
    })
    h["care_path"] = h["s3dq04"]
    h["provider_sector"] = np.where(h["s3dq05"].between(1, 6), 1,
                             np.where(h["s3dq05"].between(7, 15), 0, np.nan))
    h["disease"] = h["s3dq06"]
    h.to_stata(WORK / "health_recoded.dta", write_index=False, version=118)

    # Linkage. Stata keeps the master's value when a non-key name collides; it does not stop.
    # Using-side copies are compared, then dropped.
    # Sex-specific rows decide a member-number conflict. Delivery and antenatal
    # rows in this release name the woman on s3dq03, so the primary link stays s3dq03.
    geo = ["prcode", "province", "region"]
    merged = h.merge(person, on=["hhcode", "s3dq03"], how="outer", suffixes=("", "_roster"), indicator=True)
    id_conflict = (
        (merged["_merge"] == "both")
        & merged["memno"].notna()
        & merged["s3dq03"].notna()
        & (merged["memno"] != merged["s3dq03"])
    )
    merged["link_problem"] = pd.NA
    left_only = merged["_merge"] == "left_only"
    merged.loc[left_only, "link_problem"] = "person_id_not_on_roster"
    merged.loc[left_only & merged["s3dq03"].isna(), "link_problem"] = "blank_person_id"
    merged.loc[
        left_only & merged["s3dq03"].notna() & (merged["memno"] != merged["s3dq03"]),
        "link_problem",
    ] = "person_id_disagrees_not_on_roster"
    log("=== HEALTH TO ROSTER ===")
    log(merged["_merge"].value_counts().to_string())
    log(merged.loc[left_only, "link_problem"].value_counts().to_string())

    sex_lookup = roster[["hhcode", "idc", "s1aq03", "s1aq51"]].rename(
        columns={"idc": "pid", "s1aq03": "sex", "s1aq51": "age"}
    )
    conflicts = merged.loc[id_conflict, ["hhcode", "memno", "s3dq03", "disease", "s3dq07", "care_path", "s3dq05", "oope_total"]].copy()
    conflicts = conflicts.merge(
        sex_lookup, left_on=["hhcode", "s3dq03"], right_on=["hhcode", "pid"], how="left"
    ).drop(columns="pid").rename(columns={"sex": "sex_by_s3dq03", "age": "age_by_s3dq03"})
    conflicts = conflicts.merge(
        sex_lookup, left_on=["hhcode", "memno"], right_on=["hhcode", "pid"], how="left"
    ).drop(columns="pid").rename(columns={"sex": "sex_by_memno", "age": "age_by_memno"})
    conflicts["female_only"] = (conflicts["disease"] == 22) | conflicts["s3dq07"].isin([1, 6])
    conflicts.to_stata(WORK / "id_conflict_arbitration.dta", write_index=False, version=118)
    sex_rows = conflicts.loc[conflicts["female_only"]]
    s3_is_woman = int(((sex_rows["sex_by_s3dq03"] == 2) & (sex_rows["sex_by_memno"] == 1)).sum())
    mem_is_woman = int(((sex_rows["sex_by_memno"] == 2) & (sex_rows["sex_by_s3dq03"] == 1)).sum())
    log(f"member-number conflicts kept on s3dq03: {int(id_conflict.sum())}")
    log(f"sex-specific conflicts: {len(sex_rows)}")
    log(f"sex-specific conflicts where s3dq03 is the woman and memno is the man: {s3_is_woman}")
    log(f"sex-specific conflicts where memno is the woman and s3dq03 is the man: {mem_is_woman}")

    unmatched_health = merged.loc[left_only].copy()
    unmatched_roster = merged.loc[merged["_merge"] == "right_only"].copy()
    unmatched_health["_merge"] = "left_only"
    unmatched_roster["_merge"] = unmatched_roster["_merge"].astype(str)
    unmatched_roster = unmatched_roster.drop(columns="link_problem")
    unmatched_health.to_stata(WORK / "unmatched_health_roster.dta", write_index=False, version=118)
    unmatched_roster.to_stata(WORK / "roster_without_health_record.dta", write_index=False, version=118)
    log(f"unmatched health records: {len(unmatched_health):,}")
    log(f"roster persons without a Section 3D record: {len(unmatched_roster):,}")

    both = merged.loc[merged["_merge"] == "both"].drop(columns=["_merge", "link_problem"]).copy()
    both["id_conflict"] = id_conflict.loc[both.index].astype(float)
    assert not (
        (both["id_conflict"] != 1)
        & both["memno"].notna()
        & both["s3dq03"].notna()
        & (both["memno"] != both["s3dq03"])
    ).any()
    for g in geo:
        mismatch = (both[g] != both[f"{g}_roster"]) & both[g].notna() & both[f"{g}_roster"].notna()
        log(f"geography mismatches on matched records, {g}: {int(mismatch.sum())}")
        assert int(mismatch.sum()) == 0
    both = both.drop(columns=[f"{g}_roster" for g in geo])
    assert (both["pbs_stratum"] == both["prcode"].astype("Int64").astype(str).str[:3].astype(int)).all()

    log("=== OVERLAPPING HOUSEHOLD IDENTIFIERS ===")
    for src_name, src in [("balance", balance), ("section_info", info)]:
        for c in ["prcode", "province", "region"]:
            if c not in src.columns or c not in both.columns:
                continue
            chk = (
                both[["hhcode", c]].drop_duplicates()
                .merge(src[["hhcode", c]].drop_duplicates(), on="hhcode", suffixes=("_master", "_using"))
            )
            bad = (
                chk[f"{c}_master"].notna()
                & chk[f"{c}_using"].notna()
                & (chk[f"{c}_master"] != chk[f"{c}_using"])
            )
            log(f"{src_name} {c} mismatches: {int(bad.sum())}")
            assert int(bad.sum()) == 0

    bal_overlap = [c for c in balance.columns if c in both.columns and c != "hhcode"]
    bal_use = balance.drop(columns=bal_overlap)
    both = both.merge(bal_use, on="hhcode", how="left", indicator=True)
    log("=== HEALTH TO BALANCE SHEET ===")
    log(both["_merge"].value_counts().to_string())
    assert (both["_merge"] == "both").all()
    both = both.drop(columns="_merge")

    info_overlap = [c for c in info.columns if c in both.columns and c != "hhcode"]
    info_use = info.drop(columns=info_overlap)
    both = both.merge(info_use, on="hhcode", how="left", indicator=True)
    log("=== HEALTH TO SECTION INFO ===")
    log(both["_merge"].value_counts().to_string())
    assert (both["_merge"] == "both").all()
    both = both.drop(columns="_merge")

    # A blank is tested against HE19 before it is treated as zero.
    both["n_components_missing"] = both[COMPONENTS].isna().sum(axis=1)
    comp_sum_nb = both[COMPONENTS].fillna(0).sum(axis=1)
    partly_blank = both["n_components_missing"].between(1, 10)
    blank_reconciles = partly_blank & both["oope_total"].notna() & ((both["oope_total"] - comp_sum_nb).abs() < 0.5)
    n_partly = int(partly_blank.sum())
    n_reconciled = int(blank_reconciles.sum())
    blank_share = (n_reconciled / n_partly) if n_partly else np.nan
    log("=== BLANK COMPONENTS ===")
    log(f"rows with some but not all components blank: {n_partly}")
    log(f"of which HE19 equals the filled components: {n_reconciled}")
    log(f"share reconciling: {blank_share}")
    log(f"rows with every component blank: {int((both['n_components_missing'] == 11).sum())}")
    blank_as_zero = bool(n_partly) and blank_share >= 0.95
    log(f"blanks treated as zero: {blank_as_zero}")
    if blank_as_zero:
        for component in COMPONENTS:
            both.loc[partly_blank & both[component].isna(), component] = 0
        both["n_components_missing"] = both[COMPONENTS].isna().sum(axis=1)

    both["complete_components"] = (both["n_components_missing"] == 0).astype(float)
    both["component_sum"] = both[COMPONENTS].sum(axis=1, min_count=len(COMPONENTS))
    both["unallocated"] = both["oope_total"] - both["component_sum"]
    both["fully_itemized"] = np.where(
        both["oope_total"].notna() & (both["complete_components"] == 1),
        (both["unallocated"].abs() < 0.5).astype(float),
        np.nan,
    )
    both["has_unallocated"] = np.where(
        both["complete_components"] == 1,
        (both["unallocated"] > 0.5).astype(float),
        np.nan,
    )
    both["inconsistent_total"] = np.where(
        both["complete_components"] == 1,
        (both["unallocated"] < -0.5).astype(float),
        np.nan,
    )
    both["unalloc_pos"] = np.where(
        both["complete_components"] == 1,
        both["unallocated"].clip(lower=0),
        both["oope_total"],
    )
    for component in COMPONENTS:
        scaled = both[component]
        both[f"s_{component}"] = np.where(both["complete_components"] == 1, scaled, 0.0)
    scale_rows = (both["inconsistent_total"] == 1) & both["component_sum"].gt(0)
    for component in COMPONENTS:
        both.loc[scale_rows, f"s_{component}"] = (
            both.loc[scale_rows, component] * both.loc[scale_rows, "oope_total"] / both.loc[scale_rows, "component_sum"]
        )
    share_sum = both[[f"s_{c}" for c in COMPONENTS]].sum(axis=1) + both["unalloc_pos"]
    assert ((share_sum - both["oope_total"]).abs() < 1).all()

    log("=== COMPONENT RECONCILIATION ===")
    log(f"records with any missing component field: {int((both['n_components_missing'] > 0).sum()):,}")
    log("fully itemized (complete components and reconciled total)")
    log(both["fully_itemized"].value_counts(dropna=False).to_string())
    log("complete records with a positive unallocated amount")
    log(both["has_unallocated"].value_counts(dropna=False).to_string())
    log("complete records whose components exceed the stated total")
    log(both["inconsistent_total"].value_counts(dropna=False).to_string())
    log(both.loc[both["complete_components"] == 1, "unallocated"].describe().to_string())

    both.loc[both["inconsistent_total"] == 1].to_stata(
        WORK / "component_inconsistencies.dta", write_index=False, version=118
    )
    both.loc[both["has_unallocated"] == 1].to_stata(
        WORK / "positive_unallocated_records.dta", write_index=False, version=118
    )

    both["primary_sample"] = ((both["care_path"].isin([1, 2])) & both["disease"].notna()).astype(float)
    both["selfmed_sample"] = ((both["care_path"] == 4) & both["disease"].notna()).astype(float)

    # Weight check: roster weight versus PSU weight file.
    w = weight.rename(columns={"weight": "weight_psu"})
    roster_w = roster[["prcode", "weight"]].drop_duplicates()
    wcmp = roster_w.merge(w, on="prcode", how="outer", indicator=True)
    log("=== WEIGHT FILE VERSUS ROSTER ===")
    log(wcmp["_merge"].value_counts().to_string())
    differ = (wcmp["_merge"] == "both") & ~np.isclose(wcmp["weight"], wcmp["weight_psu"], equal_nan=True)
    log(f"PSUs whose roster weight differs from weight.dta: {int(differ.sum())}")
    assert (wcmp["_merge"] == "both").all()
    assert int(differ.sum()) == 0
    assert roster["weight"].notna().all()

    # Annualization check for balance-sheet consumption z.
    hh_z = balance.drop_duplicates("hhcode")
    log("=== BALANCE SHEET CONSUMPTION PARTS (households) ===")
    for col in ["sum_v1_1000_a", "sum_v1_2000_b", "sum_v1_4000_c", "sum_v1_5000_d", "z", "x"]:
        s = hh_z[col]
        log(f"{col}: nonmissing {s.notna().sum():,}  median {s.median():,.0f}  mean {s.mean():,.0f}")

    # Official PBS monthly per-capita cut-offs, applied to every completed household.
    official_hh = {1: 5498, 2: 5560, 3: 5870, 4: 6239, 5: 6956}
    bins = [-np.inf, 6711, 8885, 11718, 16839, np.inf]
    hh_q = hh_z[["hhcode", "z"]].merge(hhsize, on="hhcode", how="left")
    all_people = (
        roster.groupby("hhcode", as_index=False)
        .size()
        .rename(columns={"size": "hhsize_all_listed"})
    )
    hh_q = hh_q.merge(all_people, on="hhcode", how="left")
    usable = hh_q["z"].gt(0) & hh_q["hhsize"].gt(0)
    usable_all = hh_q["z"].gt(0) & hh_q["hhsize_all_listed"].gt(0)
    log(f"households excluded from the paid-consumption test because z or usual household size is not positive: {int((~usable).sum())}")
    hh_q["monthly_pc_consumption"] = np.where(usable, hh_q["z"] / 12 / hh_q["hhsize"], np.nan)
    hh_q["monthly_pc_all_listed"] = np.where(usable_all, hh_q["z"] / 12 / hh_q["hhsize_all_listed"], np.nan)
    hh_q["candidate_paid_quintile"] = pd.cut(
        hh_q["monthly_pc_consumption"], bins=bins, labels=[1, 2, 3, 4, 5], include_lowest=True
    )
    hh_q["paid_quintile_all_listed"] = pd.cut(
        hh_q["monthly_pc_all_listed"], bins=bins, labels=[1, 2, 3, 4, 5], include_lowest=True
    )
    log("=== OFFICIAL CONSUMPTION QUINTILES ===")
    log("denominator: annual z / 12 / usual members")
    q_counts = hh_q["candidate_paid_quintile"].value_counts(dropna=False).sort_index()
    log(q_counts.to_string())
    log("denominator: annual z / 12 / all listed persons")
    log(hh_q["paid_quintile_all_listed"].value_counts(dropna=False).sort_index().to_string())
    sec_path = RAW / "stata" / "sec_6a_consum_exp.dta"
    if not sec_path.exists():
        sec_path = Path("/tmp/hies_review/alldta/Stata data/sec_6a_consum_exp.dta")
    sec = pd.read_stata(
        sec_path, convert_categoricals=False, columns=["hhcode", "itc", "v1", "v2", "v3", "v4"]
    )
    part_map = {
        1000: ("A", 26, "sum_v1_1000_a"),
        2000: ("B", 12, "sum_v1_2000_b"),
        4000: ("C", 12, "sum_v1_4000_c"),
        5000: ("D", 1, "sum_v1_5000_d"),
        6000: ("E", 1, "sum_v1_6000_sum"),
    }
    part_rows = sec.loc[sec["itc"].isin(part_map)].copy()
    for value_col in ["v1", "v2", "v3", "v4"]:
        part_rows[value_col] = part_rows[value_col].fillna(0)
    part_rows["mult"] = part_rows["itc"].map({code: spec[1] for code, spec in part_map.items()})
    part_rows["paid_ann"] = part_rows["v1"] * part_rows["mult"]
    part_rows["unpaid_ann"] = (part_rows["v2"] + part_rows["v3"] + part_rows["v4"]) * part_rows["mult"]
    part_rows["part"] = part_rows["itc"].map({code: spec[0] for code, spec in part_map.items()})
    paid_wide = part_rows.pivot_table(index="hhcode", columns="part", values="paid_ann", aggfunc="sum")
    unpaid_wide = part_rows.pivot_table(index="hhcode", columns="part", values="unpaid_ann", aggfunc="sum")
    paid_wide = paid_wide.rename(columns={name: f"paid_{name}" for name in paid_wide.columns}).reset_index()
    unpaid_wide = unpaid_wide.rename(columns={name: f"unpaid_{name}" for name in unpaid_wide.columns}).reset_index()
    core = part_rows.loc[part_rows["part"] != "E"]
    parts = core.groupby("hhcode", as_index=False)[["paid_ann", "unpaid_ann"]].sum()
    health_codes = [61101, 61102, 62101, 62102, 62103, 62104]
    health_rows = sec.loc[sec["itc"].isin(health_codes)].copy()
    for value_col in ["v1", "v2", "v3", "v4"]:
        health_rows[value_col] = health_rows[value_col].fillna(0)
    health_rows["cons_health"] = health_rows[["v1", "v2", "v3", "v4"]].sum(axis=1)
    health_hh = health_rows.groupby("hhcode", as_index=False)["cons_health"].sum()
    bal_parts = ["sum_v1_1000_a", "sum_v1_2000_b", "sum_v1_4000_c", "sum_v1_5000_d", "sum_v1_6000_sum"]
    cons = hh_z[["hhcode", "z", "prcode"] + bal_parts].merge(parts, on="hhcode", how="left")
    cons = cons.merge(paid_wide, on="hhcode", how="left")
    cons = cons.merge(unpaid_wide, on="hhcode", how="left")
    cons = cons.merge(health_hh, on="hhcode", how="left")
    cons = cons.merge(hhsize, on="hhcode", how="left")
    cons = cons.merge(all_people, on="hhcode", how="left")
    psu_weight = roster[["prcode", "weight"]].drop_duplicates()
    cons = cons.merge(psu_weight, on="prcode", how="left")
    for col in ["paid_ann", "unpaid_ann", "cons_health"]:
        cons[col] = cons[col].fillna(0)
    cons["z_gap"] = cons["paid_ann"] - cons["z"]
    gate_miss = int((cons["z_gap"].abs() > 1).sum())
    log("=== SECTION 6 CONSUMPTION GATE ===")
    log(f"households whose paid part-total rebuild differs from z by more than Rs 1: {gate_miss}")
    log("=== PART-BY-PART PAID COMPARISON ===")
    for name, target in [("A", "sum_v1_1000_a"), ("B", "sum_v1_2000_b"), ("C", "sum_v1_4000_c"),
                         ("D", "sum_v1_5000_d"), ("E", "sum_v1_6000_sum")]:
        gap = cons[f"paid_{name}"] - cons[target]
        paired = gap.notna()
        exact = int(((gap.abs() <= 1) & paired).sum())
        higher = int(((gap > 1) & paired).sum())
        lower = int(((gap < -1) & paired).sum())
        ratio = cons.loc[paired, f"paid_{name}"].sum() / cons.loc[paired, target].sum()
        log(
            f"part {name}: paired {int(paired.sum())}, exact {exact}, "
            f"Section 6 higher {higher}, Section 6 lower {lower}, "
            f"median gap {gap[paired].median():,.0f}, sum ratio {ratio:.4f}"
        )
    d_gap = cons["paid_D"] - cons["sum_v1_5000_d"]
    same_as_d = int(((cons["z_gap"] - d_gap.fillna(0)).abs() <= 1).sum())
    log(f"households whose z gap equals the part D gap: {same_as_d}")
    cons["durables_ann"] = cons["paid_E"].fillna(0) + cons["unpaid_E"].fillna(0)
    cons["cons_total"] = cons["paid_ann"] + cons["unpaid_ann"]
    cons["cons_nonhealth"] = cons["cons_total"] - cons["cons_health"]
    cons["pc_month_z"] = np.where(
        cons["z"].gt(0) & cons["hhsize"].gt(0), cons["z"] / 12 / cons["hhsize"], np.nan
    )
    cons["pc_month_total"] = np.where(
        cons["cons_total"].gt(0) & cons["hhsize"].gt(0),
        cons["cons_total"] / 12 / cons["hhsize"],
        np.nan,
    )
    cons["pc_month_total_all"] = np.where(
        cons["cons_total"].gt(0) & cons["hhsize_all_listed"].gt(0),
        cons["cons_total"] / 12 / cons["hhsize_all_listed"],
        np.nan,
    )
    cons["pc_month_nonhealth"] = np.where(
        cons["cons_nonhealth"].gt(0) & cons["hhsize"].gt(0),
        cons["cons_nonhealth"] / 12 / cons["hhsize"],
        np.nan,
    )
    with_durables = cons["cons_total"] + cons["durables_ann"]
    cons["pc_month_durables"] = np.where(
        with_durables.gt(0) & cons["hhsize"].gt(0), with_durables / 12 / cons["hhsize"], np.nan
    )
    cons["pc_month_durables_all"] = np.where(
        with_durables.gt(0) & cons["hhsize_all_listed"].gt(0),
        with_durables / 12 / cons["hhsize_all_listed"],
        np.nan,
    )
    measures = {
        "paid_z_usual_members": cons["pc_month_z"],
        "section6_paid_and_unpaid_usual_members": cons["pc_month_total"],
        "section6_paid_and_unpaid_all_listed": cons["pc_month_total_all"],
        "section6_plus_durables_usual_members": cons["pc_month_durables"],
        "section6_plus_durables_all_listed": cons["pc_month_durables_all"],
    }
    q_rows = []
    within_one_percent = {}
    for measure, series in measures.items():
        counts = pd.cut(series, bins=bins, labels=[1, 2, 3, 4, 5]).value_counts()
        log(measure)
        ok_measure = True
        for k, published in official_hh.items():
            observed = int(counts.get(k, 0))
            diff = observed - published
            q_rows.append({
                "measure": measure,
                "quintile": k,
                "published_households": published,
                "observed_households": observed,
                "difference": diff,
            })
            log(f"Q{k}: published {published}, observed {observed}, difference {diff}")
            if published and abs(diff) / published > 0.01:
                ok_measure = False
        within_one_percent[measure] = ok_measure
        log(f"{measure} within 1 percent of every published count: {ok_measure}")
    pd.DataFrame(q_rows).to_csv(TABLES / "quintile_validation.csv", index=False)
    quintile_ok = any(within_one_percent.values())
    log(f"a consumption measure reproduces the published household counts: {quintile_ok}")
    log("no quintile is written onto the master analysis file")

    ranked = cons[["pc_month_nonhealth"]].copy()
    ranked["person_weight"] = cons["weight"] * cons["hhsize"]
    ranked = ranked.dropna().sort_values("pc_month_nonhealth")
    share = ranked["person_weight"].cumsum() / ranked["person_weight"].sum()
    cons["cons_q_nonhealth"] = np.nan
    cons.loc[ranked.index, "cons_q_nonhealth"] = np.ceil(share.to_numpy() * 5).clip(1, 5)
    log("author-constructed population quintile of per-capita non-health consumption")
    log(cons["cons_q_nonhealth"].value_counts(dropna=False).sort_index().to_string())

    cons_out = cons.rename(columns={"hhsize_all_listed": "hhsize_all"})
    cons_out.to_stata(WORK / "household_consumption.dta", write_index=False, version=118)
    all_people.rename(columns={"hhsize_all_listed": "hhsize_all"}).to_stata(
        WORK / "hhsize_all.dta", write_index=False, version=118
    )
    quintile_out = cons[[
        "hhcode", "pc_month_z", "pc_month_total", "pc_month_total_all", "pc_month_nonhealth", "cons_q_nonhealth",
    ]].copy()
    for qname, source in [
        ("q_z", "pc_month_z"),
        ("q_total", "pc_month_total"),
        ("q_total_all", "pc_month_total_all"),
    ]:
        quintile_out[qname] = pd.cut(quintile_out[source], bins=bins, labels=[1, 2, 3, 4, 5]).astype("float")
    quintile_out.to_stata(WORK / "household_quintiles.dta", write_index=False, version=118)

    # Education coverage among primary-sample people.
    educ_keys = educ[["hhcode", "idc"]].drop_duplicates().rename(columns={"idc": "s3dq03"})
    educ_keys["in_education"] = 1
    primary_people = both.loc[both["primary_sample"] == 1, ["hhcode", "s3dq03"]].drop_duplicates()
    educ_cov = primary_people.merge(educ_keys, on=["hhcode", "s3dq03"], how="left")
    log(f"primary-sample people: {len(primary_people):,}")
    log(f"of whom found in the education file: {int(educ_cov['in_education'].fillna(0).sum()):,}")

    both["flag_sex_impossible"] = (
        (both["s1aq03"] == 1) & ((both["disease"] == 22) | both["s3dq07"].isin([1, 6]))
    ).astype(float)
    both["flag_inspect_age"] = (
        ((both["disease"] == 21) & (both["s1aq51"] < 10))
        | ((both["disease"] == 12) & (both["s1aq51"] < 5))
    ).astype(float)
    both["sens_plausible"] = (
        (both["flag_sex_impossible"] == 0) & (both["flag_inspect_age"] == 0)
    ).astype(float)
    both["ageband"] = pd.cut(
        both["s1aq51"],
        bins=[-np.inf, 4, 14, 29, 44, 59, np.inf],
        labels=[1, 2, 3, 4, 5, 6],
    ).astype("float")
    both["flag_inpatient_outlet"] = (
        (both["care_path"] == 1) & both["s3dq05"].isin([4, 9, 10])
    ).astype(float)
    facility_spend = (
        both["c_room"].fillna(0).gt(0)
        | both["c_admission"].fillna(0).gt(0)
        | both["c_surgery"].fillna(0).gt(0)
    )
    other_spend = both[
        ["c_transport", "c_doctor", "c_supplies", "c_durables", "c_diagnostics", "c_attendant", "c_other"]
    ].fillna(0).sum(axis=1)
    medicines_only = (
        ~facility_spend
        & both["c_medicine"].fillna(0).gt(0)
        & other_spend.eq(0)
    )
    both["outlet_spend_class"] = np.nan
    both.loc[both["flag_inpatient_outlet"].eq(1) & facility_spend, "outlet_spend_class"] = 1
    both.loc[both["flag_inpatient_outlet"].eq(1) & medicines_only, "outlet_spend_class"] = 2
    both.loc[
        both["flag_inpatient_outlet"].eq(1) & both["outlet_spend_class"].isna(),
        "outlet_spend_class",
    ] = 3
    both["disease_name"] = both["disease"].map(DISEASE)
    both["care_name"] = both["care_path"].map(CARE)
    both["sector_name"] = both["provider_sector"].map(SECTOR)
    both["provider_name"] = both["s3dq05"].map(PROVIDER)

    # Stata cannot store the long string labels beside every numeric cleanly if strings are huge;
    # keep the analysis file numeric plus the name fields.
    both.to_stata(DERIVED / "master_health.dta", write_index=False, version=118)

    # Quality extracts.
    top = both.nlargest(100, "oope_total")[
        ["hhcode", "s3dq03", "disease", "disease_name", "care_path", "care_name",
         "s3dq05", "provider_name", "oope_total", "s1aq51"]
    ]
    top.to_csv(TABLES / "top100_record_costs.csv", index=False)
    old_top = TABLES / "top100_episode_costs.csv"
    if old_top.exists():
        old_top.unlink()

    flagged = both.loc[
        (both["flag_sex_impossible"] == 1) | (both["flag_inspect_age"] == 1),
        ["hhcode", "s3dq03", "s1aq51", "s1aq03", "disease", "s3dq07", "s3dq05", "care_path", "oope_total",
         "flag_sex_impossible", "flag_inspect_age"],
    ]
    flagged.to_csv(TABLES / "plausibility_flags.csv", index=False)
    old_age = TABLES / "high_bp_under_age_15.csv"
    if old_age.exists():
        old_age.unlink()
    old_age_counts = TABLES / "age_disease_audit_counts.csv"
    if old_age_counts.exists():
        old_age_counts.unlink()
    log("=== SKIP LOGIC AND PLAUSIBILITY ===")
    log(f"illness pathway with a blank illness: {int((h['care_path'].isin([1, 2, 4]) & h['disease'].isna()).sum())}")
    log(f"unrelated-to-illness rows with an illness code: {int(((h['care_path'] == 3) & h['disease'].notna()).sum())}")
    log(f"illness rows with an unrelated-visit reason: {int(((h['care_path'] != 3) & h['s3dq07'].notna()).sum())}")
    log(f"inpatient or outpatient rows with a blank provider: {int((h['care_path'].isin([1, 2]) & h['s3dq05'].isna()).sum())}")
    outlet = h.loc[(h["care_path"] == 1) & h["s3dq05"].isin([4, 9, 10]), "s3dq05"].value_counts().sort_index()
    log("inpatient rows at a pharmacy, lady health visitor, or lady health worker")
    log(outlet.to_string() if len(outlet) else "0")
    log(f"rows from households with HE01 = 2 and an illness pathway: {int(((h['s3dq01'] == 2) & (h['care_path'] != 3)).sum())}")
    log(f"sex-impossible rows in the master: {int((both['flag_sex_impossible'] == 1).sum())}")
    log(f"age rows kept for inspection: {int((both['flag_inspect_age'] == 1).sum())}")

    # Cell-size audit: primary-sample records, with design dispersion.
    primary = both.loc[both["primary_sample"] == 1].copy()
    rows = []
    for keys, g in primary.groupby(["disease", "provider_sector", "care_path"], dropna=False):
        w = g["weight"].to_numpy()
        y = g["oope_total"].to_numpy()
        rows.append({
            "disease_code": keys[0],
            "disease": DISEASE.get(keys[0], ""),
            "provider_sector_code": keys[1],
            "provider_sector": SECTOR.get(keys[1], "Missing"),
            "care_path_code": keys[2],
            "care_path": CARE.get(keys[2], ""),
            "records": len(g),
            "people": g[["hhcode", "s3dq03"]].drop_duplicates().shape[0],
            "households": g["hhcode"].nunique(),
            "psus": g["prcode"].nunique(),
            "strata": g["pbs_stratum"].nunique(),
            "weighted_records": w.sum(),
            "weighted_mean_oope": np.average(y, weights=w),
            "unweighted_median_oope": np.median(y),
        })
    cell_df = pd.DataFrame(rows).sort_values(
        ["disease_code", "provider_sector_code", "care_path_code"]
    )
    cell_df.to_excel(TABLES / "cell_size_audit.xlsx", index=False)
    cell_df.to_csv(TABLES / "cell_size_audit.csv", index=False)

    # Disease-level primary and self-medication counts for the freeze decision.
    disease_rows = []
    for code, name in DISEASE.items():
        p = primary.loc[primary["disease"] == code]
        s = both.loc[(both["selfmed_sample"] == 1) & (both["disease"] == code)]
        def ncell(df, sector, path):
            return int(((df["provider_sector"] == sector) & (df["care_path"] == path)).sum())
        disease_rows.append({
            "disease_code": code,
            "disease": name,
            "primary_records": len(p),
            "primary_people": p[["hhcode", "s3dq03"]].drop_duplicates().shape[0] if len(p) else 0,
            "public_outpatient": ncell(p, 0, 2),
            "private_outpatient": ncell(p, 1, 2),
            "public_inpatient": ncell(p, 0, 1),
            "private_inpatient": ncell(p, 1, 1),
            "self_medication_records": len(s),
        })
    disease_df = pd.DataFrame(disease_rows).sort_values("primary_records", ascending=False)
    disease_df.to_csv(TABLES / "disease_cell_summary.csv", index=False)
    disease_df.to_excel(TABLES / "disease_cell_summary.xlsx", index=False)

    # Sample flow.
    hh_without_usual = int(roster.loc[~roster["hhcode"].isin(set(hhsize["hhcode"])), "hhcode"].nunique())
    flow = pd.DataFrame([
        {"step": "Section 3D records", "n": len(health)},
        {"step": "Kept on s3dq03 despite a member-number conflict", "n": int(id_conflict.sum())},
        {"step": "Unmatched health records", "n": len(unmatched_health)},
        {"step": "In the master analysis file", "n": len(both)},
        {"step": "Primary sample: inpatient or outpatient, illness recorded", "n": int((both.primary_sample==1).sum())},
        {"step": "Self-medication sample, illness recorded", "n": int((both.selfmed_sample==1).sum())},
        {"step": "Unrelated to illness", "n": int((both.care_path==3).sum())},
        {"step": "Households in Section 3D", "n": health.hhcode.nunique()},
        {"step": "Completed households with no Section 3D row", "n": info.loc[~info["hhcode"].isin(set(health["hhcode"])), "hhcode"].nunique()},
        {"step": "Roster households with no usual member", "n": hh_without_usual},
        {"step": "Sex-impossible rows", "n": int((both.flag_sex_impossible == 1).sum())},
        {"step": "Hypertension under 10 or stroke under 5", "n": int((both.flag_inspect_age == 1).sum())},
        {"step": "Records whose components exceed the stated total", "n": int((both.inconsistent_total==1).sum())},
        {"step": "Complete records with a positive unallocated amount", "n": int((both.has_unallocated==1).sum())},
        {"step": "Records with a missing component field", "n": int((both.n_components_missing>0).sum())},
    ])
    flow.to_csv(TABLES / "sample_flow.csv", index=False)

    log("")
    stroke_ip = cell_df.loc[
        (cell_df["disease_code"] == 12) & (cell_df["care_path_code"] == 1)
    ]
    log("=== STROKE INPATIENT DESIGN DISPERSION ===")
    log(stroke_ip.to_string(index=False))
    log("")
    log("=== PRIMARY SAMPLE BY DISEASE (records) ===")
    log(disease_df.to_string(index=False))
    log("")
    log(f"master rows {len(both):,}")
    log("wrote derived/master_health.dta and the cell-size tables")

    person_rows = both.dropna(subset=["s3dq03"]).groupby(["hhcode", "s3dq03"]).size()
    log("=== RECORDS PER PERSON ===")
    log(person_rows.value_counts().sort_index().to_string())
    log(f"ino value counts: {both['ino'].value_counts(dropna=False).sort_index().to_dict()}")
    chronic = both.loc[both["disease"].isin([19, 21])]
    chronic_people = chronic.groupby(["hhcode", "s3dq03"])["disease"].nunique()
    flu_people = set(map(tuple, both.loc[both["disease"].eq(5), ["hhcode", "s3dq03"]].drop_duplicates().to_numpy()))
    chronic_keys = set(map(tuple, chronic[["hhcode", "s3dq03"]].drop_duplicates().to_numpy()))
    log(f"people with diabetes or hypertension: {chronic_people.shape[0]}")
    log(f"of whom have more than one distinct illness on the file: {int((chronic_people > 1).sum())}")
    log(f"of whom also have a flu or fever row: {len(chronic_keys & flu_people)}")
    two_care = both.dropna(subset=["s3dq03"]).groupby(
        ["hhcode", "s3dq03", "disease", "s3dq05"]
    )["care_path"].nunique()
    log(f"person-disease-provider keys with two care types: {int((two_care > 1).sum())}")

    sex = both.loc[both["flag_sex_impossible"].eq(1)]
    log("=== SEX-IMPOSSIBLE ROWS ===")
    log(f"n {len(sex)}")
    log("relation to head")
    log(sex["s1aq02"].value_counts(dropna=False).sort_index().to_string())
    log("reason code s3dq07")
    log(sex["s3dq07"].value_counts(dropna=False).sort_index().to_string())
    log(f"age median {sex['s1aq51'].median()}  under 18 {int((sex['s1aq51'] < 18).sum())}")

    outlet = both.loc[both["flag_inpatient_outlet"].eq(1)]
    log("=== INPATIENT PHARMACY OR COMMUNITY WORKER ===")
    log(outlet["outlet_spend_class"].value_counts(dropna=False).sort_index().to_string())
    outlet[
        ["hhcode", "s3dq03", "s3dq05", "outlet_spend_class", "oope_total",
         "c_medicine", "c_doctor", "c_room", "c_admission", "c_surgery"]
    ].to_csv(TABLES / "inpatient_outlet_rows.csv", index=False)

    design = survey_mean(both, "oope_total", "primary_sample")
    log("=== DESIGN-BASED MEAN, PRIMARY SAMPLE ===")
    log(
        "weighted mean Rs {mean:,.1f}; centred-singleton SE Rs {se:,.1f}; "
        "PSUs {psus}; strata {strata}; singletons {singletons}; design df {design_df}".format(**design)
    )

    (LOGS / "premodel_run.log").write_text("\n".join(log_lines) + "\n")

if __name__ == "__main__":
    main()
