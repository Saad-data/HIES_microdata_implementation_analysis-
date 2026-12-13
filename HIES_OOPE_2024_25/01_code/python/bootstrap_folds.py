"""Bootstrap of sampling units, and the fold labels used when models are refit.

Sampling. Inside a stratum with n units, draw n − 1 units with replacement.
Drawing n units and then multiplying by n / (n − 1) would make the expected
weight too large by that factor. A stratum with one unit is not redrawn.
That unit is kept once.

Weights. A unit drawn m times receives m * n / (n − 1) times its original
weight. The m's in the stratum add to n − 1, so the scale factors add to n
and the expected scale is 1. A singleton keeps its original weight. A unit
that is not drawn gets weight zero. Stacking duplicate rows with the
unscaled weight is not this rule.

Denominators. Every mean, share and enrolment cut in a replicate uses the
replicate weights. The original sum of weights is not reused.

Folds. The registered refit uses the fold map built on the original units
before any replicate is drawn. Copies of a unit keep that fold. Drawing a
new fold map inside a replicate is a different procedure and is not used.

The refit repeats the feature coding, the model fit, the out-of-fold
predictions, the weighted enrolment threshold and the proxy-means ranking.
A bootstrap of predictions that were already stored is a different interval.
"""

import numpy as np
import pandas as pd


def fold_of_psu(psu, n_folds, seed):
    """One fold label per original sampling unit. The label does not depend on the draw."""
    units = list(dict.fromkeys(np.asarray(psu).tolist()))
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(units))
    out = {}
    for i, pos in enumerate(order):
        out[units[pos]] = int(i % n_folds)
    return out


def folds_for_draw(psu_draw, fold_map):
    """Map a bootstrap draw, which may repeat units, onto the original folds."""
    return np.array([fold_map[p] for p in np.asarray(psu_draw).tolist()])


def shared_units(psu_draw, fold_map, test_fold):
    """Original units that would be in both the test fold and a training fold."""
    labels = folds_for_draw(psu_draw, fold_map)
    psu = np.asarray(psu_draw)
    test = set(psu[labels == test_fold].tolist())
    train = set(psu[labels != test_fold].tolist())
    return test & train


def replicate_weights(psu, stratum, weight, rng):
    """One replicate. Returns a weight for every record, on the original row order.

    Records in a unit that was not drawn are zero. Callers recompute totals
    from these weights.
    """
    psu = np.asarray(psu)
    stratum = np.asarray(stratum)
    weight = np.asarray(weight, dtype=float)
    units = pd.DataFrame({"psu": psu, "stratum": stratum}).drop_duplicates()
    scale = {}
    for _, g in units.groupby("stratum", sort=False):
        ps = g["psu"].to_numpy()
        n_h = len(ps)
        if n_h == 1:
            scale[ps[0]] = 1.0
            continue
        draw = rng.choice(ps, size=n_h - 1, replace=True)
        counts = {u: 0 for u in ps.tolist()}
        for u in draw.tolist():
            counts[u] += 1
        for u, m in counts.items():
            scale[u] = m * n_h / (n_h - 1)
    factor = np.array([scale[p] for p in psu.tolist()])
    return weight * factor


def weighted_mean(y, weight):
    """Mean using the weights passed in. The denominator is their sum."""
    y = np.asarray(y, dtype=float)
    weight = np.asarray(weight, dtype=float)
    total = weight.sum()
    if total <= 0:
        return np.nan
    return float(np.sum(weight * y) / total)


def weighted_enrolment_count(weight, score, share):
    """How many households, in weight, sit at or above the share cut of the score.

    The cut is computed from the weights in this draw, not from the original sample.
    """
    weight = np.asarray(weight, dtype=float)
    score = np.asarray(score, dtype=float)
    order = np.argsort(-score)
    total = weight.sum()
    if total <= 0:
        return 0.0
    running = np.cumsum(weight[order])
    keep = running <= share * total + 1e-8
    if not keep.any():
        keep[0] = True
    return float(weight[order][keep].sum())
