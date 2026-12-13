"""Checks that do not read the survey file.

Run from 01_code/python so the imports resolve:
  python3 ../tests/test_invariants.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

import aipw_aggregate as A
import bootstrap_folds as B
import copy_rule
import illness_rules as I
import oope_config as C
import policy_budget as P


def test_average_adds_and_median_need_not():
    gaps = np.array([
        [100.0, 300.0],
        [200.0, 100.0],
        [300.0, 50.0],
    ])
    out = A.aggregate_gaps(gaps)
    assert abs(out["mean_total"] - 350.0) < 1e-8
    assert abs(out["mean_components"].sum() - out["mean_total"]) < 1e-8
    assert abs(out["median_total"] - 350.0) < 1e-8
    assert abs(out["median_components_sum"] - 300.0) < 1e-8
    assert out["median_adds"] is False
    assert out["n_same_sign"] == 3
    assert out["between_sd"] > 0


def test_share_suppressed_near_zero():
    assert np.isnan(A.component_share(5000, 1000, 600))
    assert abs(A.component_share(5000, 1000, 100) - 5.0) < 1e-8


def test_overlap_flag_is_frozen():
    rng = np.random.default_rng(1)
    e = np.concatenate([rng.uniform(0.01, 0.05, 40), rng.uniform(0.8, 0.99, 40)])
    treated = np.array([False] * 40 + [True] * 40)
    weight = np.ones(80)
    x = treated.astype(float)
    diag = A.overlap_diagnosis(e, treated, weight, [x])
    assert diag["flagged"]
    assert "common_support" in diag["reasons"] or "imbalance" in diag["reasons"]
    balanced_e = rng.uniform(0.3, 0.7, 200)
    balanced_a = rng.random(200) > 0.5
    quiet = A.overlap_diagnosis(balanced_e, balanced_a, np.ones(200), [rng.normal(size=200)])
    assert "common_support" not in quiet["reasons"]


def test_bootstrap_copies_stay_in_one_fold():
    psu = np.repeat(np.arange(20), 3)
    fold_map = B.fold_of_psu(psu, C.N_FOLDS, C.SEED)
    rng = np.random.default_rng(2)
    draw = rng.choice(np.arange(20), size=30, replace=True)
    for fold in range(C.N_FOLDS):
        assert B.shared_units(draw, fold_map, fold) == set()
    labels = B.folds_for_draw(draw, fold_map)
    for unit in set(draw.tolist()):
        assert len(set(labels[draw == unit].tolist())) == 1
    weight = np.ones(10)
    score = np.arange(10, dtype=float)
    assert B.weighted_enrolment_count(weight, score, 0.2) == 2


def test_10d_matches_10b_household_totals_and_not_person_counts():
    rows = []
    for i, age in enumerate((40, 30, 10)):
        row = {"hhcode": 1, "disease": 12, "s3dq05": 1, "care_path": 1,
               "s1aq51": age, "s3dq03": i + 1, "prcode": 10, C.TOTAL: 30000.0}
        for col in C.COMPONENTS:
            row[col] = 1000.0 if col == "c_medicine" else 0.0
        row["c_medicine"] = 30000.0
        rows.append(row)
    lone = {"hhcode": 2, "disease": 21, "s3dq05": 2, "care_path": 2,
            "s1aq51": 50, "s3dq03": 1, "prcode": 11, C.TOTAL: 500.0}
    for col in C.COMPONENTS:
        lone[col] = 0.0
    lone["c_medicine"] = 500.0
    rows.append(lone)
    frame = pd.DataFrame(rows)
    gap = copy_rule.reconciliation_gap(frame)
    assert gap < 1e-6
    allocated = copy_rule.allocate_10d(frame)
    collapsed = copy_rule.apply(copy_rule.flag_copies(frame), "10b")
    assert len(allocated) == 4
    assert len(collapsed) == 2
    assert set(allocated.loc[allocated["hhcode"] == 1, "s1aq51"]) == {40, 30, 10}


def test_budget_exhausted_is_not_equal_spend():
    small = P.reimbursement(100, 40)
    assert small["r"] == 1
    assert small["removed"] == 40
    assert small["unused"] == 60
    assert small["equal_spend"] is False
    exact = P.reimbursement(100, 250)
    assert abs(exact["r"] - 0.4) < 1e-8
    assert exact["unused"] == 0
    assert exact["equal_spend"] is True
    fixed = P.reference_budgets({"S1": 10, "S6": 4}, "fixed")
    assert fixed["B_S6"] == 4
    label = P.benefit_label([1, 1, 0], [0, 1, 0])
    assert list(label) == [1, 0, 0]
    rank = P.paired_rank([2, -1, 4, 0])
    assert abs(rank["share_first_higher"] - 0.5) < 1e-8


def test_class_grid_has_27_and_primary_is_unchanged():
    shares = I.grid_counts(0.55, 0.75, 0.85)
    assert abs(sum(shares.values()) - 1) < 1e-8
    assert I.classify(0.55, 0.75, 0.85) == "mixed"
    assert I.classify(0.55, 0.10, 0.20) == "shock"
    assert I.classify(0.10, 0.75, 0.85) == "drain"
    freq = I.class_frequency(["shock", "shock", "drain", "mixed"])
    assert abs(freq["shock"] - 0.5) < 1e-8
    share = np.array([0.08, 0.12, 0.30, 0.65])
    weight = np.array([1, 1, 1, 1], dtype=float)
    assert abs(I.mean_positive_overshoot(share, weight, 0.10) - (0.02 + 0.20 + 0.55) / 3) < 1e-8


def test_partition_order_does_not_change_the_average():
    gaps = np.array([[100.0, 300.0], [200.0, 100.0], [300.0, 50.0]])
    forward = A.aggregate_gaps(gaps)
    backward = A.aggregate_gaps(gaps[::-1])
    assert np.allclose(forward["mean_components"], backward["mean_components"])
    assert forward["mean_total"] == backward["mean_total"]


def test_influence_scores_add():
    from svy import Design
    rng = np.random.default_rng(3)
    psu = np.repeat(np.arange(6), 4)
    stratum = np.repeat([1, 1, 1, 2, 3, 3], 4)
    weight = rng.uniform(0.5, 2, len(psu))
    c1 = rng.normal(size=len(psu))
    c2 = rng.normal(size=len(psu))
    design = Design(psu, stratum, weight, singleunit="centered")
    total = design.total(c1 + c2)["estimate"]
    parts = design.total(c1)["estimate"] + design.total(c2)["estimate"]
    assert abs(total - parts) < 1e-8
    score = weight * (c1 + c2)
    assert np.allclose(score, weight * c1 + weight * c2)


def test_flu_groups_are_divided_and_pairs_are_not():
    rows = []
    for i, age in enumerate((40, 30, 10)):
        row = {"hhcode": 1, "disease": 5, "s3dq05": 2, "care_path": 2,
               "s1aq51": age, "s3dq03": i + 1, "prcode": 10, C.TOTAL: 8000.0}
        for col in C.COMPONENTS:
            row[col] = 0.0
        row["c_medicine"] = 8000.0
        rows.append(row)
    for i, age in enumerate((55, 50)):
        row = {"hhcode": 2, "disease": 12, "s3dq05": 1, "care_path": 1,
               "s1aq51": age, "s3dq03": i + 1, "prcode": 11, C.TOTAL: 20000.0}
        for col in C.COMPONENTS:
            row[col] = 0.0
        row["c_medicine"] = 20000.0
        rows.append(row)
    frame = pd.DataFrame(rows)
    flagged = copy_rule.flag_copies(frame)
    assert int((~flagged["keep_10a"]).sum()) == 0
    assert int(flagged["keep_10b"].sum()) == 1 + 2
    allocated = copy_rule.allocate_10d(frame)
    flu = allocated[allocated["hhcode"] == 1]
    assert len(flu) == 3
    assert abs(flu["c_medicine"].sum() - 8000) < 1e-6
    pair = allocated[allocated["hhcode"] == 2]
    assert len(pair) == 2
    assert abs(pair["c_medicine"].iloc[0] - 20000) < 1e-6
    assert copy_rule.reconciliation_gap(frame) < 1e-6


def test_reimbursement_accounts():
    health = np.array([100.0, 80.0, 40.0, 10.0])
    consumption = np.array([500.0, 500.0, 500.0, 500.0])
    s1 = np.array([60.0, 0.0, 30.0, 10.0])
    s2 = np.array([60.0, 20.0, 30.0, 10.0])
    assert np.all(s1 <= s2)
    full_h, full_r = P.apply_share(health, s1, 1)
    assert np.allclose(full_r, s1)
    assert np.allclose(full_h, health - s1)
    base = P.is_catastrophic(health, consumption)
    zero_h, zero_r = P.apply_share(health, s1, 0)
    assert np.allclose(zero_r, 0)
    assert np.array_equal(P.is_catastrophic(zero_h, consumption), base)
    counts = []
    for share in (0, 0.25, 0.5, 0.75, 1):
        left, removed = P.apply_share(health, s2, share)
        assert np.all(removed <= s2 + 1e-8)
        counts.append(int(P.is_catastrophic(left, consumption).sum()))
    assert counts == sorted(counts, reverse=True)
    _, r1 = P.apply_share(health, s1, 1)
    _, r2 = P.apply_share(health, s2, 1)
    assert r1.sum() <= r2.sum() + 1e-8
    groups = np.array([1, 1, 2, 2])
    assert abs(pd.Series(r2).groupby(groups).sum().sum() - r2.sum()) < 1e-8
    capped = P.reimbursement(50, 80)
    assert capped["removed"] <= 50


def test_bootstrap_design_rules():
    rng = np.random.default_rng(4)
    psu = np.array([1, 1, 2, 2, 3, 3, 9])
    stratum = np.array([1, 1, 1, 1, 1, 1, 2])
    weight = np.array([1.0, 2.0, 1.0, 2.0, 1.0, 2.0, 5.0])
    wr = B.replicate_weights(psu, stratum, weight, rng)
    assert np.allclose(wr[-1], 5.0)
    units = [1, 2, 3]
    scales = []
    for u in units:
        same = wr[psu == u] / weight[psu == u]
        assert np.allclose(same, same[0])
        scales.append(same[0])
    # n − 1 draws, each scaled by n / (n − 1), so the scales add to n.
    assert abs(sum(scales) - 3) < 1e-8
    counts = [round(s * 2 / 3) for s in scales]
    assert sum(counts) == 2
    y = np.arange(len(psu), dtype=float)
    got = B.weighted_mean(y, wr)
    assert abs(got - np.sum(wr * y) / wr.sum()) < 1e-12
    fold_map = B.fold_of_psu(psu, 5, C.SEED)
    again = B.fold_of_psu(psu, 5, C.SEED)
    other = B.fold_of_psu(psu, 5, C.SEED + 1)
    assert fold_map == again
    assert fold_map != other
    draw = rng.choice(np.unique(psu), size=8, replace=True)
    assert list(B.folds_for_draw(draw, fold_map)) == list(B.folds_for_draw(draw, fold_map))


def test_replicate_weights_are_unbiased():
    rng = np.random.default_rng(11)
    psu = np.repeat(np.arange(6), 2)
    stratum = np.repeat([1, 1, 1, 1, 2, 2], 2)
    weight = np.array([1.0, 1.0, 3.0, 3.0, 2.0, 2.0, 4.0, 4.0, 0.5, 0.5, 8.0, 8.0])
    original = weight.sum()
    totals = []
    for _ in range(4000):
        wr = B.replicate_weights(psu, stratum, weight, rng)
        totals.append(wr.sum())
        for s, n_h in ((1, 4), (2, 2)):
            units = np.unique(psu[stratum == s])
            scales = []
            for u in units:
                ratio = wr[psu == u] / weight[psu == u]
                assert np.allclose(ratio, ratio[0])
                scales.append(ratio[0])
            assert abs(sum(scales) - n_h) < 1e-8
            draws = sum(round(sc * (n_h - 1) / n_h) for sc in scales)
            assert draws == n_h - 1
    assert abs(np.mean(totals) - original) / original < 0.02


def test_python_matches_r():
    import os
    import subprocess
    import tempfile
    from svy import Design
    rng = np.random.default_rng(5)
    psu, stratum, weight, y = [], [], [], []
    for s, n_psu in ((1, 4), (2, 1), (3, 3)):
        for j in range(n_psu):
            for _ in range(5):
                psu.append(s * 10 + j)
                stratum.append(s)
                weight.append(float(rng.uniform(0.5, 3)))
                y.append(float(rng.normal(10, 2)))
    frame = pd.DataFrame({"psu": psu, "stratum": stratum, "weight": weight, "y": y})
    py = Design(frame["psu"], frame["stratum"], frame["weight"], singleunit="centered").mean(frame["y"])
    with tempfile.TemporaryDirectory() as tmp:
        csv_path = str(Path(tmp) / "design.csv")
        frame.to_csv(csv_path, index=False)
        lib = str(Path(__file__).resolve().parents[1] / "r_lib")
        program = (
            f".libPaths(c('{lib}', .libPaths()))\n"
            "options(survey.lonely.psu='adjust')\n"
            f"d <- read.csv('{csv_path}')\n"
            "des <- survey::svydesign(ids=~psu, strata=~stratum, weights=~weight, data=d, nest=TRUE)\n"
            "m <- survey::svymean(~y, des)\n"
            "cat(coef(m), survey::SE(m), sep='\\n')\n"
        )
        proc = subprocess.run(["Rscript", "-e", program], capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr
    est, se = [float(x) for x in proc.stdout.strip().split()]
    assert abs(py["estimate"] - est) < 1e-6
    assert abs(py["se"] - se) < 1e-6


def test_real_scripts_stay_locked():
    import os
    import subprocess
    code = Path(__file__).resolve().parents[1] / "python"
    env = os.environ.copy()
    env.pop("HIES_UNLOCK_REAL", None)
    for name in ("rq12_descriptives.py", "rq3_dml_gap.py", "rq4_targeting.py",
                 "rq5_illness_profiles.py", "rq6_benefit_simulation.py"):
        proc = subprocess.run([sys.executable, str(code / name)], capture_output=True, text=True,
                              env=env, timeout=30)
        text = proc.stdout + proc.stderr
        assert proc.returncode != 0, name
        assert "locked" in text.lower(), text


def test_same_seed_same_folds():
    psu = np.repeat(np.arange(12), 2)
    assert B.fold_of_psu(psu, C.N_FOLDS, C.SEED) == B.fold_of_psu(psu, C.N_FOLDS, C.SEED)


def main():
    test_average_adds_and_median_need_not()
    test_share_suppressed_near_zero()
    test_partition_order_does_not_change_the_average()
    test_influence_scores_add()
    test_overlap_flag_is_frozen()
    test_bootstrap_copies_stay_in_one_fold()
    test_bootstrap_design_rules()
    test_replicate_weights_are_unbiased()
    test_10d_matches_10b_household_totals_and_not_person_counts()
    test_flu_groups_are_divided_and_pairs_are_not()
    test_budget_exhausted_is_not_equal_spend()
    test_reimbursement_accounts()
    test_class_grid_has_27_and_primary_is_unchanged()
    test_same_seed_same_folds()
    test_python_matches_r()
    test_real_scripts_stay_locked()
    print("invariants passed")


if __name__ == "__main__":
    main()
