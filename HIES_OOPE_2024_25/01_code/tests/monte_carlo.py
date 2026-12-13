"""Repeated-sample checks for the survey-weighted AIPW gap.

The planted truth is the design-weighted mean of the record-level difference
between the two potential outcomes on the file the estimator is given.
Copied-bill contamination is a separate experiment. It is not scored as a
failure to recover the clean-file gap.

This is not an estimate for Pakistan. The registered supplement size is
MC_REPS for the two correctly specified conditions and MC_REPS_STRESS for
the rest. A shorter run is marked as a check, not as the supplement.

Run from 01_code/python:
  python3 ../tests/monte_carlo.py
  python3 ../tests/monte_carlo.py --full
"""

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import GroupKFold

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

import copy_rule
import oope_config as C
from svy import Design

CONDITIONS = [
    ("M1", "correctly specified"),
    ("M2", "misspecified propensity"),
    ("M3", "misspecified outcome"),
    ("M4", "both nuisance models misspecified"),
    ("M5", "poor overlap"),
    ("M6", "unmeasured severity"),
    ("M7", "many zeros and a heavy tail"),
    ("M8", "small treated group"),
    ("M9", "unequal weights and sampling-unit dependence"),
    ("M10", "copied household bills"),
]
GAP = 5.0


def _draw(rng, condition):
    n_strata, per_stratum, per_psu = 8, 4, 12
    rows = []
    for h in range(n_strata):
        for j in range(per_stratum):
            psu = h * per_stratum + j
            shift = rng.normal(0, 0.4)
            for i in range(per_psu):
                x = rng.normal()
                u = rng.normal()
                x2 = x ** 2
                if condition == "M5":
                    logit = 2.5 * x
                elif condition == "M8":
                    logit = -3.0 + 0.3 * x
                elif condition in ("M2", "M4"):
                    logit = -0.2 + 0.8 * x2
                elif condition == "M6":
                    logit = -0.2 + 0.5 * x + 1.2 * u
                else:
                    logit = -0.2 + 0.5 * x
                p = 1 / (1 + np.exp(-logit))
                treated = rng.random() < p
                te = GAP
                if condition == "M7":
                    y0 = 0.0 if rng.random() < 0.7 else float(rng.lognormal(0, 0.5))
                    y1 = 0.0 if rng.random() < 0.5 else y0 + GAP + float(rng.lognormal(0, 0.4))
                else:
                    base = 8 + 0.5 * x + shift
                    if condition in ("M3", "M4"):
                        base += 1.5 * x2
                    if condition == "M6":
                        base += 2.0 * u
                    if condition == "M9":
                        base += shift
                    y0 = base + rng.normal(0, 1)
                    y1 = y0 + te
                y = y1 if treated else y0
                weight = 1.0 if condition != "M9" else float(rng.choice([0.5, 1.0, 3.0]))
                rows.append({
                    "psu": psu, "stratum": h, "weight": weight,
                    "x": x, "x2": x2, "y": y, "y0": y0, "y1": y1,
                    "treated": int(treated), "hh": psu * 100 + (i // 3),
                    "person": i, "age": 20 + (i % 3) * 15,
                })
    frame = pd.DataFrame(rows)
    truth_file = frame
    contaminated = False
    if condition == "M10":
        truth_file = frame.copy()
        frame = frame.copy()
        contaminated = True
        for hh, idx in frame.groupby("hh").groups.items():
            idx = list(idx)
            if len(idx) < 3:
                continue
            donor = idx[0]
            for col in ("y",):
                frame.loc[idx, col] = frame.loc[donor, col]
            frame.loc[idx, "treated"] = frame.loc[donor, "treated"]
    return frame, truth_file, contaminated


def _fit_gap(frame, condition):
    y = frame["y"].to_numpy(float)
    a = frame["treated"].to_numpy(int)
    psu = frame["psu"].to_numpy()
    if condition in ("M2", "M4"):
        x = frame[["x"]].to_numpy(float)
    elif condition in ("M3",):
        x = frame[["x"]].to_numpy(float)
    else:
        x = frame[["x"]].to_numpy(float)
    if condition == "M6":
        x = frame[["x"]].to_numpy(float)
    n = len(frame)
    e = np.full(n, np.nan)
    g1 = np.full(n, np.nan)
    g0 = np.full(n, np.nan)
    try:
        folds = list(GroupKFold(n_splits=C.N_FOLDS).split(x, a, psu))
    except ValueError:
        return None
    for tr, te in folds:
        if len(np.unique(a[tr])) < 2:
            return None
        clf = LogisticRegression(max_iter=400)
        clf.fit(x[tr], a[tr])
        e[te] = clf.predict_proba(x[te])[:, 1]
        reg = LinearRegression()
        xa = np.column_stack([x[tr], a[tr]])
        reg.fit(xa, y[tr])
        g1[te] = reg.predict(np.column_stack([x[te], np.ones(len(te))]))
        g0[te] = reg.predict(np.column_stack([x[te], np.zeros(len(te))]))
    if not np.isfinite(e).all():
        return None
    e = np.clip(e, *C.PROPENSITY_CLIP)
    psi = g1 - g0 + a * (y - g1) / e - (1 - a) * (y - g0) / (1 - e)
    design = Design(psu, frame["stratum"], frame["weight"], singleunit="centered")
    return design.mean(psi)


def _truth(frame):
    design = Design(frame["psu"], frame["stratum"], frame["weight"], singleunit="centered")
    return design.mean(frame["y1"] - frame["y0"])["estimate"]


def _copy_frame(frame):
    """Turn the contaminated draw into the columns the copy rule expects."""
    out = frame.copy()
    out["hhcode"] = out["hh"]
    out["disease"] = 12
    out["s3dq05"] = 1
    out["care_path"] = 1
    out["s1aq51"] = out["age"]
    out["s3dq03"] = out["person"]
    out[C.TOTAL] = out["y"]
    for col in C.COMPONENTS:
        out[col] = 0.0
    out["c_medicine"] = out["y"]
    return out


def run(full=False):
    rng = np.random.default_rng(C.SEED)
    rows = []
    for code, label in CONDITIONS:
        reps = C.MC_REPS if full else (80 if code in ("M1", "M9") else 30)
        if full and code not in ("M1", "M9"):
            reps = C.MC_REPS_STRESS
        estimates, ses, truths, failures = [], [], [], 0
        recon = []
        t0 = time.perf_counter()
        for _ in range(reps):
            frame, clean, contaminated = _draw(rng, code)
            if contaminated:
                recon.append(copy_rule.reconciliation_gap(_copy_frame(frame)))
                target = _truth(clean)
            else:
                target = _truth(frame)
            fit = _fit_gap(frame, code)
            if fit is None or not np.isfinite(fit["se"]) or fit["se"] <= 0:
                failures += 1
                continue
            estimates.append(fit["estimate"])
            ses.append(fit["se"])
            truths.append(target)
        elapsed = time.perf_counter() - t0
        est = np.array(estimates)
        se = np.array(ses)
        truth = np.array(truths)
        if len(est) == 0:
            rows.append({"condition": code, "label": label, "reps_ok": 0,
                         "failures": failures, "seconds": elapsed})
            continue
        err = est - truth
        cover = (est - 1.96 * se <= truth) & (truth <= est + 1.96 * se)
        # The design interval uses a t critical value. Coverage here uses
        # the normal 1.96 bound as a close check on the stored standard error.
        row = {
            "condition": code,
            "label": label,
            "target": "clean_potential_outcomes" if code != "M10" else "clean_file_not_the_contaminated_one",
            "reps_ok": int(len(est)),
            "failures": failures,
            "bias": float(err.mean()),
            "rmse": float(np.sqrt(np.mean(err ** 2))),
            "empirical_sd": float(est.std(ddof=1)),
            "mean_se": float(se.mean()),
            "coverage": float(cover.mean()),
            "mcse": float(np.sqrt(cover.mean() * (1 - cover.mean()) / len(est))),
            "mcse_at_95": float(np.sqrt(0.95 * 0.05 / len(est))),
            "seconds": round(elapsed, 2),
        }
        if recon:
            row["max_10d_gap"] = float(np.max(recon))
        rows.append(row)
        print(f"{code} bias {row.get('bias', float('nan')):.3f} "
              f"cover {row.get('coverage', float('nan')):.2f} "
              f"fail {failures} in {elapsed:.1f}s", flush=True)
    return pd.DataFrame(rows), full


def main():
    full = "--full" in sys.argv
    table, full = run(full=full)
    out = Path(__file__).resolve().parents[2] / "06_logs" / "synthetic"
    out.mkdir(parents=True, exist_ok=True)
    table.to_csv(out / "monte_carlo_check.csv", index=False)
    note = out / "monte_carlo_check.md"
    kind = "the registered stress and coverage sizes" if full else "a short check, not the supplement"
    lines = [
        "# Synthetic Monte Carlo",
        "",
        f"This file is {kind}. It is not an estimate for Pakistan.",
        "M1 and M9 are the conditions the estimator is built for.",
        "M10 compares a contaminated file with the clean file's potential outcomes,",
        "and records that comparison as contamination, not as estimator recovery.",
        "The 10d household-total gap on the contaminated file is a reconciliation check.",
        "mcse is the standard error of the observed coverage. mcse_at_95 is the",
        "standard error that a true 95 percent rate would have at this replicate count.",
        "M4 and M6 are expected to miss. That is the estimator, not a software defect.",
        "",
        table.to_string(index=False),
        "",
    ]
    note.write_text("\n".join(lines))
    print(f"wrote {note}")


if __name__ == "__main__":
    main()
