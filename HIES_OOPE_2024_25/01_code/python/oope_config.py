"""
Shared configuration for the analysis scripts.

Every file name and variable name the scripts depend on is set here, so a
renamed column is fixed in one place. Values marked VERIFY were taken from the
data report and the questionnaire, not from the .dta files themselves.
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd

# This file is in 01_code/python. The project root is two folders above it.
_PROJECT = Path(__file__).resolve().parents[2]
ROOT = Path(os.environ.get("HIES_ROOT", _PROJECT))
RAW = ROOT / "00_raw"
WORK = ROOT / "02_work"
DERIVED = ROOT / "03_derived"
TABLES = ROOT / "04_tables"
FIGURES = ROOT / "05_figures"
LOGS = ROOT / "06_logs"

# Inputs written by the pre-model pipeline
MASTER = DERIVED / "master_health.dta"
ROSTER = WORK / "roster_person.dta"
HH_CONSUMPTION = WORK / "household_consumption.dta"
HH_QUINTILES = WORK / "household_quintiles.dta"

# Raw module files used only by RQ4 features (VERIFY names against 00_raw/stata)
HOUSING = RAW / "stata" / "sec_05m1_housingchar.dta"
WATER = RAW / "stata" / "sec_05m2_watersanitation.dta"
EDUCATION = RAW / "stata" / "sec_2ab_education.dta"
EMPLOYMENT = RAW / "stata" / "sec_1b_emp_income.dta"
SEC9B = RAW / "stata" / "sec_9b.dta"
FIES = RAW / "stata" / "sec_05m4_fies.dta"
LINE_SAVINGS_WITHDRAWN, LINE_GOLD_SOLD, LINE_BORROWED, LINE_LOAN_PURPOSE = 954, 956, 964, 967
FIES_SEVERE_ITEMS = ["q4", "q5", "q6", "q7", "q8"]
SHOCK_INPATIENT, DRAIN_MEDICINE, DRAIN_OUTSIDE_INPATIENT = 0.50, 0.70, 0.80
SHOCK_SENSITIVITY = (0.40, 0.60)
# The 27-cell grid keeps the primary cut-offs and adds the neighbouring values.
# illness_rules.py reads this. The primary class is still 0.50, 0.70, 0.80.
CLASS_GRID = {
    "inpatient": (0.40, 0.50, 0.60),
    "medicine": (0.60, 0.70, 0.80),
    "outside_inpatient": (0.70, 0.80, 0.90),
}
FLU_CODE = 5

# Design
PSU, STRATUM, WEIGHT = "prcode", "pbs_stratum", "weight"

# Section 3D recodes
COMPONENTS = [
    "c_transport", "c_admission", "c_doctor", "c_medicine", "c_supplies",
    "c_durables", "c_diagnostics", "c_room", "c_surgery", "c_attendant", "c_other",
]
COMPONENT_LABELS = {
    "c_transport": "Transport", "c_admission": "Parchi/admission", "c_doctor": "Doctor fee",
    "c_medicine": "Medicines", "c_supplies": "Clinical supplies", "c_durables": "Medical durables",
    "c_diagnostics": "Diagnostics", "c_room": "Private room", "c_surgery": "Surgery",
    "c_attendant": "Attendant", "c_other": "Other", "c_unalloc": "Unallocated",
}
TOTAL = "oope_total"

FOCAL = {21: "High blood pressure", 19: "Diabetes", 20: "Heart disease",
         10: "Liver/kidney disease", 12: "Stroke/paralysis"}
DESCRIPTIVE_ONLY = {28: "Cancer"}
CHRONIC_CODES = [10, 12, 19, 20, 21, 28]

CARE = {1: "Inpatient", 2: "Outpatient", 3: "Unrelated to illness", 4: "Self-medication"}
SECTOR = {0: "Public", 1: "Private"}
PROVINCE = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. ICT)", 3: "Sindh", 4: "Balochistan"}

# Pre-specified (analysis plan v2): inpatient gaps for hypertension and diabetes are
# reported as descriptive only because their inpatient cells are small.
DECOMPOSE_CELLS = [(21, 2), (19, 2), (20, 2), (10, 2), (12, 2), (20, 1), (10, 1), (12, 1)]

# RQ3 covariates (frozen set). Names in the master file.
RQ3_COVARIATES_CAT = ["ageband", "s1aq03", "cons_q_nonhealth", "province", "region", "quarter"]
RQ3_COVARIATES_NUM = ["hhsize"]

PROPENSITY_CLIP = (0.02, 0.98)
# Primary clip, then the three sensitivity bounds. First seed only.
CLIP_GRID = ((0.02, 0.98), (0.01, 0.99), (0.05, 0.95), (0.10, 0.90))
N_FOLDS = 5
SEED = 20261020
# Ten PSU-grouped partitions. The first is SEED.
# The reported gaps are the averages of the partition scores, which add up.
# The median of the ten totals is a robustness figure, not the reported total.
REP_SEEDS = (
    20261020, 20261120, 20261220, 20270120, 20270220,
    20270320, 20270420, 20270520, 20270620, 20270720,
)
# A component's share of the net gap is shown only when the net gap
# is at least this many design-based standard errors from zero.
SHARE_MIN_SE = 2.0
# Fixed out-of-fold predictions use 1,000 replicates.
# A bootstrap that refits the models uses 200.
N_BOOT_FIXED = 1000
N_BOOT_REFIT = 200
# Partial reimbursement shares for S1-S6. Full removal remains primary.
PARTIAL_R = (0.25, 0.50, 0.75, 1.0)
# 10d divides every group 10b collapses, including flu. It does not divide 10c pairs.
ALLOCATION_10D_GROUPS = "10b"
# Overlap flag. Any one of these, in a cell, triggers the overlap-weighted
# contrast. That contrast is a different population. It is not a corrected primary gap.
OVERLAP_CLIP_SHARE = 0.05
OVERLAP_ESS_MIN = 50
OVERLAP_ESS_SECTOR_MIN = 30
OVERLAP_SMD_MAX = 0.10
OVERLAP_SUPPORT_Q = (0.05, 0.95)
# Common budgets in the primary paired comparison are the full-sample costs.
# A sensitivity recomputes them inside each bootstrap replicate.
BUDGET_PRIMARY = "fixed"
BUDGET_SENSITIVITY = "recalculated"
# Monte Carlo size for the coverage claims the supplement will quote.
MC_REPS = 200
MC_REPS_STRESS = 80

def require_real_unlock(script):
    """Real-data research-question scripts stay closed until the gates are done."""
    if os.environ.get("HIES_UNLOCK_REAL") != "1":
        raise SystemExit(
            f"{script} reads the real analysis file. It stays locked until the "
            "Section 14 gates are done. Set HIES_UNLOCK_REAL=1 only after that. "
            "Synthetic checks are in 01_code/tests/."
        )

# RQ4 thresholds (WHO SDG 3.8.2)
CHE_THRESHOLDS = (0.10, 0.25)
BUDGETS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]

# RQ4 Tier A household features. Codes are treated as categories.
# Names checked against the Stata files on 20 Oct 2026. All of them exist.
# Asset columns are 1 = yes, 2 = no. s1bq01 is 1 = has work, 2 = no.
# s1bq02 code 15 is "disable/handicap".
# s5m2q17a and s5m2q17b are binary 1/2 in the data. The value labels stored
# on both variables are a copied three-way handwashing question and do not
# match the data. Keep the codes as categories; do not use those labels.
HOUSING_CAT = ["s5m1q01", "s5m1q03", "s5m1q05", "s5m1q06", "s5m1q07", "s5m1q08", "s5m1q10"]
HOUSING_NUM = ["s5m1q04"]                      # rooms
HOUSING_OWN = ["s5m1q111a", "s5m1q112a", "s5m1q113a", "s5m1q114a", "s5m1q115a",
               "s5m1q116a", "s5m1q117a", "s5m1q118a", "s5m1q119a"]  # 1 = yes
WATER_CAT = ["s5m2q01", "s5m2q10", "s5m2q15", "s5m2q17a", "s5m2q17b"]
DISABLED_STATUS = 15                            # s1bq02 code "disable/handicap"

# Approximate years of schooling. The stored grade codes are not in order:
# 25-27 are play group, nursery and prep, and 28 is "other". s2bq05 is filled
# only for people who left school. Current students have the grade in s2bq10.
# People who never attended have both grades blank.
_SCHOOL_YEARS = {
    0: 0, 25: 0, 26: 0, 27: 0,
    1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7, 8: 8, 9: 9, 10: 10,
    11: 12, 12: 12, 13: 14, 14: 15, 15: 16, 16: 18,
    17: 17, 18: 17, 19: 17, 20: 17, 21: 17,
    22: 19, 23: 21, 24: 18,
}

def schooling_rank(status, completed, current):
    """Ordered years from s2bq01, s2bq05 and s2bq10. Code 28 stays missing."""
    raw = completed.copy()
    raw = raw.where(~(status.eq(3) & completed.isna()), current)
    raw = raw.where(~(status.eq(1) & raw.isna()), 0)
    return raw.map(lambda v: _SCHOOL_YEARS.get(int(v), np.nan) if pd.notna(v) else np.nan)

def ensure_dirs():
    for d in (TABLES, FIGURES, LOGS, WORK):
        d.mkdir(parents=True, exist_ok=True)

def add_ageband(df, age="s1aq51"):
    """Age bands 0-4, 5-14, 15-29, 30-44, 45-59, 60+ coded 1-6."""
    bins = [-1, 4, 14, 29, 44, 59, 200]
    df["ageband"] = pd.cut(df[age], bins=bins, labels=[1, 2, 3, 4, 5, 6]).astype(float)
    return df
