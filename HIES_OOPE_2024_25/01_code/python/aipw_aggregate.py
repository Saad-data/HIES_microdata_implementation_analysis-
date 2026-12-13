"""How ten cross-fitting partitions become one decomposition.

The reported component gaps are the means of the partition-specific gaps.
The mean of a sum is the sum of the means, so the components add to the
total. The median of the ten totals is reported beside that mean. It is a
robustness figure. It is not required to equal the sum of the component
medians, and the interval is not built for the median.

The interval uses the design-based variance of the scores after they have
been averaged across partitions. That variance belongs to the averaged
estimator. The standard deviation of the ten totals is reported next to it.
It is not divided by the square root of ten, and it is not omitted.
"""

import numpy as np

import oope_config as C
from svy import weighted_quantile


def aggregate_gaps(component_gaps):
    """component_gaps has one row per partition and one column per component.

    The total for a partition is the sum of that row. The reported total is
    the mean of those sums.
    """
    gaps = np.asarray(component_gaps, dtype=float)
    if gaps.ndim != 2 or gaps.shape[0] < 1:
        raise ValueError("component_gaps must have one row per partition.")
    totals = gaps.sum(axis=1)
    mean_components = gaps.mean(axis=0)
    mean_total = float(totals.mean())
    if abs(mean_total - float(mean_components.sum())) > 1e-6:
        raise AssertionError("Averaged components do not add to the averaged total.")
    median_components = np.median(gaps, axis=0)
    median_total = float(np.median(totals))
    between_sd = float(totals.std(ddof=1)) if len(totals) > 1 else 0.0
    sign = np.sign(mean_total)
    if sign == 0:
        n_same = int(np.sum(totals == 0))
    else:
        n_same = int(np.sum(np.sign(totals) == sign))
    return {
        "mean_components": mean_components,
        "mean_total": mean_total,
        "median_total": median_total,
        "median_components_sum": float(median_components.sum()),
        "median_adds": abs(median_total - float(median_components.sum())) <= 1e-6,
        "between_sd": between_sd,
        "n_same_sign": n_same,
        "n_rep": int(len(totals)),
    }


def average_scores(scores):
    """scores is (partitions, records, components). The mean is over partitions."""
    scores = np.asarray(scores, dtype=float)
    if scores.ndim != 3:
        raise ValueError("scores must be partitions by records by components.")
    return scores.mean(axis=0)


def component_share(component_gap, total_gap, total_se):
    """A share of the net gap. Blank when the net gap is within two standard errors of zero."""
    if not np.isfinite(total_gap) or not np.isfinite(total_se) or total_se < 0:
        return np.nan
    if abs(total_gap) < C.SHARE_MIN_SE * total_se:
        return np.nan
    if total_gap == 0:
        return np.nan
    return float(component_gap / total_gap)


def _ess(w):
    w = np.asarray(w, dtype=float)
    w = w[np.isfinite(w) & (w > 0)]
    if w.size == 0:
        return 0.0
    return float(w.sum() ** 2 / np.sum(w ** 2))


def _span(e, w):
    lo, hi = C.OVERLAP_SUPPORT_Q
    return weighted_quantile(e, w, lo), weighted_quantile(e, w, hi)


def standardized_difference(x, treated, weight):
    x = np.asarray(x, dtype=float)
    treated = np.asarray(treated, dtype=bool)
    weight = np.asarray(weight, dtype=float)
    ok = np.isfinite(x) & np.isfinite(weight) & (weight > 0)
    x, treated, weight = x[ok], treated[ok], weight[ok]
    if treated.sum() == 0 or (~treated).sum() == 0:
        return np.nan

    def moment(mask):
        ww = weight[mask]
        xx = x[mask]
        mu = np.average(xx, weights=ww)
        var = np.average((xx - mu) ** 2, weights=ww)
        return mu, var

    m1, v1 = moment(treated)
    m0, v0 = moment(~treated)
    pooled = np.sqrt((v1 + v0) / 2)
    if pooled == 0:
        return 0.0 if m1 == m0 else np.inf
    return float((m1 - m0) / pooled)


def overlap_diagnosis(e, treated, weight, covariates, clip=None):
    """Frozen flag for a weak-overlap cell. covariates is a list of arrays.

    A flagged cell can receive an overlap-weighted contrast. That contrast
    describes the overlap population. It is not the primary gap.
    """
    e = np.asarray(e, dtype=float)
    treated = np.asarray(treated, dtype=bool)
    weight = np.asarray(weight, dtype=float)
    lo, hi = clip or C.PROPENSITY_CLIP
    clipped = (e < lo) | (e > hi)
    clip_share = float(np.average(clipped, weights=weight))
    e_c = np.clip(e, lo, hi)
    ipw = np.where(treated, 1.0 / e_c, 1.0 / (1.0 - e_c))
    ww = weight * ipw
    reasons = []
    if clip_share > C.OVERLAP_CLIP_SHARE:
        reasons.append("clipped_share")
    if _ess(ww) < C.OVERLAP_ESS_MIN:
        reasons.append("ess")
    if _ess(ww[treated]) < C.OVERLAP_ESS_SECTOR_MIN or _ess(ww[~treated]) < C.OVERLAP_ESS_SECTOR_MIN:
        reasons.append("ess_sector")
    priv = _span(e[treated], weight[treated])
    pub = _span(e[~treated], weight[~treated])
    if np.isfinite(priv[0]) and np.isfinite(pub[0]) and (priv[1] < pub[0] or pub[1] < priv[0]):
        reasons.append("common_support")
    for x in covariates:
        diff = standardized_difference(x, treated, ww)
        if np.isfinite(diff) and abs(diff) > C.OVERLAP_SMD_MAX:
            reasons.append("imbalance")
            break
    return {
        "flagged": len(reasons) > 0,
        "reasons": reasons,
        "clip_share": clip_share,
        "ess": _ess(ww),
        "ess_private": _ess(ww[treated]),
        "ess_public": _ess(ww[~treated]),
    }


def overlap_weights(e, treated):
    """Li, Morgan and Zaslavsky weights. Treated records get 1-e, public records get e."""
    e = np.clip(np.asarray(e, dtype=float), 1e-6, 1 - 1e-6)
    treated = np.asarray(treated, dtype=bool)
    return np.where(treated, 1.0 - e, e)
