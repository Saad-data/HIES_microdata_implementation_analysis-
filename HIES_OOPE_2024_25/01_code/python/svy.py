"""
Design-based estimation for a stratified, one-stage-clustered sample
(PSU = prcode, stratum = pbs_stratum, probability weight = weight).

Variance uses Taylor linearisation with PSU totals of the linearised scores,
with-replacement approximation within strata, as Stata `svy` does by default.

Domain (subpopulation) estimation keeps every PSU in the design. Records outside
the domain contribute zero scores, and PSUs with no records at all are added
from `all_psus` with zero totals. Dropping either would change the variance
and the design degrees of freedom.

Singleton strata:
  centered  deviation of the PSU total from the grand mean of all PSU totals
            (Stata singleunit(centered); R survey.lonely.psu = "adjust")
  scaled    average within-stratum variance of the multi-PSU strata applied
            to the singleton strata (Stata singleunit(scaled))
"""

import numpy as np
import pandas as pd
from scipy import stats

class Design:
    def __init__(self, psu, strata, weight, all_psus=None, singleunit="centered"):
        self.psu = np.asarray(psu)
        self.strata = np.asarray(strata)
        self.w = np.asarray(weight, dtype=float)
        if singleunit not in ("centered", "scaled"):
            raise ValueError("singleunit must be 'centered' or 'scaled'")
        self.singleunit = singleunit

        rec = pd.DataFrame({"psu": self.psu, "stratum": self.strata}).drop_duplicates()
        if rec["psu"].duplicated().any():
            raise ValueError("A PSU appears in more than one stratum.")
        if all_psus is not None:
            full = pd.DataFrame({"psu": np.asarray(all_psus["psu"]),
                                 "stratum": np.asarray(all_psus["stratum"])}).drop_duplicates()
            clash = rec.merge(full, on="psu", suffixes=("", "_full"))
            if (clash["stratum"] != clash["stratum_full"]).any():
                raise ValueError("Stratum of a PSU differs between records and the design list.")
            missing = set(rec["psu"]) - set(full["psu"])
            if missing:
                raise ValueError(f"{len(missing)} record PSUs are absent from all_psus.")
            self.psu_table = full.sort_values(["stratum", "psu"]).reset_index(drop=True)
        else:
            self.psu_table = rec.sort_values(["stratum", "psu"]).reset_index(drop=True)

        n_by_stratum = self.psu_table.groupby("stratum")["psu"].size()
        self.n_psu = len(self.psu_table)
        self.n_strata = n_by_stratum.size
        self.n_singleton = int((n_by_stratum == 1).sum())
        self.df = self.n_psu - self.n_strata
        self._psu_index = pd.Index(self.psu_table["psu"])
        self._rec_pos = self._psu_index.get_indexer(self.psu)

    # Core
    def variance_of_scores(self, z):
        """Variance of a linearised total sum(z), where z is already weighted."""
        z = np.asarray(z, dtype=float)
        totals = np.bincount(self._rec_pos, weights=z, minlength=self.n_psu)
        t = self.psu_table.assign(z=totals)
        g = t.groupby("stratum")["z"]
        n_h = g.transform("size").to_numpy()
        mean_h = g.transform("mean").to_numpy()
        multi = n_h > 1
        dev2 = np.zeros(self.n_psu)
        dev2[multi] = (totals[multi] - mean_h[multi]) ** 2 * n_h[multi] / (n_h[multi] - 1)
        v_multi = dev2[multi].sum()
        if self.singleunit == "centered":
            grand = totals.mean()
            v_single = ((totals[~multi] - grand) ** 2).sum()
            return v_multi + v_single
        # scaled
        h_total = self.n_strata
        h_multi = t.loc[multi, "stratum"].nunique()
        return v_multi * h_total / h_multi if h_multi else np.nan

    def covariance_of_scores(self, Z):
        """Covariance matrix of the linearised totals of several score columns
        (n x k, already weighted). Same singleton rules as variance_of_scores."""
        Z = np.asarray(Z, dtype=float)
        if Z.ndim == 1:
            Z = Z[:, None]
        k = Z.shape[1]
        T = np.zeros((self.n_psu, k))
        np.add.at(T, self._rec_pos, Z)
        strata = self.psu_table["stratum"].to_numpy()
        codes, inv = np.unique(strata, return_inverse=True)
        n_h = np.bincount(inv)
        sums = np.zeros((codes.size, k))
        np.add.at(sums, inv, T)
        mean_h = sums / n_h[:, None]
        multi_h = n_h > 1
        V = np.zeros((k, k))
        for h in np.flatnonzero(multi_h):
            D = T[inv == h] - mean_h[h]
            V += n_h[h] / (n_h[h] - 1) * D.T @ D
        single = ~multi_h[inv]
        if self.singleunit == "centered":
            D = T[single] - T.mean(axis=0)
            V += D.T @ D
        else:
            h_multi = int(multi_h.sum())
            V *= self.n_strata / h_multi if h_multi else np.nan
        return V

    def _result(self, est, var):
        se = float(np.sqrt(var))
        tcrit = stats.t.ppf(0.975, self.df)
        return {"estimate": float(est), "se": se,
                "ci_low": float(est - tcrit * se), "ci_high": float(est + tcrit * se)}

    # Estimators
    def ratio(self, y, x, domain=None):
        """Ratio of weighted totals sum(w*y)/sum(w*x) within a domain."""
        y = np.nan_to_num(np.asarray(y, dtype=float))
        x = np.nan_to_num(np.asarray(x, dtype=float))
        d = np.ones_like(self.w) if domain is None else np.asarray(domain, dtype=float)
        wd = self.w * d
        X = (wd * x).sum()
        if X == 0:
            return {"estimate": np.nan, "se": np.nan, "ci_low": np.nan, "ci_high": np.nan}
        R = (wd * y).sum() / X
        z = wd * (y - R * x) / X
        return self._result(R, self.variance_of_scores(z))

    def mean(self, y, domain=None):
        return self.ratio(y, np.ones_like(self.w), domain)

    def total(self, y, domain=None):
        y = np.nan_to_num(np.asarray(y, dtype=float))
        d = np.ones_like(self.w) if domain is None else np.asarray(domain, dtype=float)
        z = self.w * d * y
        return self._result(z.sum(), self.variance_of_scores(z))

    def describe(self):
        return {"psus": self.n_psu, "strata": self.n_strata,
                "singleton_strata": self.n_singleton, "design_df": self.df,
                "singleunit": self.singleunit}

def weighted_quantile(y, w, q):
    """Point estimate of a weighted quantile (step function, no interpolation)."""
    y = np.asarray(y, dtype=float)
    w = np.asarray(w, dtype=float)
    keep = ~np.isnan(y)
    y, w = y[keep], w[keep]
    if y.size == 0:
        return np.nan
    o = np.argsort(y)
    y, w = y[o], w[o]
    cw = np.cumsum(w) / w.sum()
    return float(y[np.searchsorted(cw, q, side="left")])
