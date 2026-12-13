"""Classification grid, class frequencies, and catastrophic overshoot.

The primary class still uses inpatient share 0.50, medicine share 0.70 and
outside-inpatient share 0.80. The grid records how often the point estimate
would change class. It does not change the primary label.

Overshoot is the amount by which a household's health share exceeds the line,
and zero when it does not. Mean positive overshoot is the weighted mean of
that amount among households above the line. che10 remains the headline.
"""

import itertools

import numpy as np

import oope_config as C


def classify(inpatient, medicine, outside, cuts=None):
    if cuts is None:
        cuts = (C.SHOCK_INPATIENT, C.DRAIN_MEDICINE, C.DRAIN_OUTSIDE_INPATIENT)
    shock = inpatient >= cuts[0]
    drain = medicine >= cuts[1] and outside >= cuts[2]
    if shock and drain:
        return "mixed"
    if shock:
        return "shock"
    if drain:
        return "drain"
    return "mixed"


def grid_counts(inpatient, medicine, outside):
    """Share of the 27 cut-off combinations that give each class."""
    cuts = itertools.product(
        C.CLASS_GRID["inpatient"],
        C.CLASS_GRID["medicine"],
        C.CLASS_GRID["outside_inpatient"],
    )
    labels = [classify(inpatient, medicine, outside, c) for c in cuts]
    n = len(labels)
    if n != 27:
        raise AssertionError(f"The class grid has {n} combinations, not 27.")
    return {k: labels.count(k) / n for k in ("shock", "drain", "mixed")}


def class_frequency(labels):
    """Share of bootstrap replicates in each class. Not a confidence interval."""
    labels = list(labels)
    n = len(labels)
    if n == 0:
        return {k: np.nan for k in ("shock", "drain", "mixed")}
    return {k: labels.count(k) / n for k in ("shock", "drain", "mixed")}


def overshoot(health_share, line):
    share = np.asarray(health_share, dtype=float)
    return np.maximum(0.0, share - line)


def mean_positive_overshoot(health_share, weight, line):
    share = np.asarray(health_share, dtype=float)
    weight = np.asarray(weight, dtype=float)
    above = share > line
    if not np.any(above):
        return 0.0
    return float(np.average(overshoot(share, line)[above], weights=weight[above]))
