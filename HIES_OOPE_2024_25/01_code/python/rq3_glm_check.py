"""
Numpy twin of rq3_glm.R, for cross-checking the R results and for running
the RQ3 GLM where R is not available.

Same model, same domain, same design. The illness x sector x pathway part is
written as 20 cell indicators instead of main effects and interactions; that
spans the same column space, so fitted values and the cell-standardised
differences are identical to the R parameterisation (coefficients are not).

Gamma-log GLM fitted by IRLS with survey weights. Variances: linearised
coefficient scores and cell functionals, passed to svy.Design (all PSUs,
centred singletons; --scaled for the check).

Outputs
  04_tables/rq3_glm_check_cells[_scaled].csv
  06_logs/rq3_glm_check[_scaled].log
"""

import sys

import numpy as np
import pandas as pd
from scipy import stats

import oope_config as C
from svy import Design

COVS_CAT = ["ageband", "s1aq03", "cons_q_nonhealth", "province", "region", "quarter"]
CELLS = [(21, 2, True), (19, 2, True), (20, 2, True), (10, 2, True), (12, 2, True),
         (20, 1, True), (10, 1, True), (12, 1, True), (21, 1, False), (19, 1, False)]

def design_matrix(d, sector, cat_levels):
    """Cell indicators (focal x sector x pathway) + covariate dummies + household size."""
    cols = {}
    for code in C.FOCAL:
        for s in (0, 1):
            for p in (2, 1):
                cols[f"cell_{code}_{s}_{p}"] = ((d["disease"] == code) & (sector == s)
                                                & (d["care_path"] == p)).astype(float)
    for c in COVS_CAT:
        for lev in cat_levels[c][1:]:
            cols[f"{c}_{lev:g}"] = (d[c] == lev).astype(float)
    cols["hhsize"] = d["hhsize"].astype(float)
    return pd.DataFrame(cols, index=d.index)

def irls_gamma_log(X, y, w, max_iter=100, tol=1e-10):
    b = np.zeros(X.shape[1])
    b[:] = np.linalg.lstsq(X * np.sqrt(w)[:, None], np.log(y) * np.sqrt(w), rcond=None)[0]
    for it in range(max_iter):
        eta = X @ b
        mu = np.exp(eta)
        z = eta + (y - mu) / mu                       # working response; IRLS weight = 1 for gamma-log
        b_new = np.linalg.lstsq(X * np.sqrt(w)[:, None], z * np.sqrt(w), rcond=None)[0]
        if np.max(np.abs(b_new - b)) < tol:
            return b_new, it + 1
        b = b_new
    raise RuntimeError("IRLS did not converge")

def main():
    scaled = "--scaled" in sys.argv
    sfx = "_scaled" if scaled else ""
    C.ensure_dirs()
    lines = []

    def log(s):
        print(s, flush=True)
        lines.append(s)

    m = pd.read_stata(C.MASTER, convert_categoricals=False)
    r = pd.read_stata(C.ROSTER, convert_categoricals=False)
    all_psus = (r[[C.PSU, C.STRATUM]].drop_duplicates()
                .rename(columns={C.PSU: "psu", C.STRATUM: "stratum"}))
    if "cons_q_nonhealth" not in m.columns:
        q = pd.read_stata(C.HH_QUINTILES, convert_categoricals=False)[["hhcode", "cons_q_nonhealth"]]
        m = m.merge(q, on="hhcode", how="left", validate="m:1")
    C.add_ageband(m)
    des = Design(m[C.PSU], m[C.STRATUM], m[C.WEIGHT], all_psus,
                 singleunit="scaled" if scaled else "centered")
    log(f"design: {des.describe()}")

    base = ((m["primary_sample"] == 1) & m["disease"].isin(list(C.FOCAL))
            & m["provider_sector"].isin([0, 1]) & m["care_path"].isin([1, 2]) & (m[C.TOTAL] > 0))
    cc = m[COVS_CAT + ["hhsize"]].notna().all(axis=1)
    dom = (base & cc).to_numpy()
    log(f"focal inpatient/outpatient records {int(base.sum()):,}; missing covariate {int((base & ~cc).sum())}; "
        f"model domain {int(dom.sum()):,}")

    d = m.loc[dom].copy()
    cat_levels = {c: sorted(d[c].unique()) for c in COVS_CAT}
    X = design_matrix(d, d["provider_sector"], cat_levels)
    y = d[C.TOTAL].to_numpy(float)
    w = d[C.WEIGHT].to_numpy(float)
    b, iters = irls_gamma_log(X.to_numpy(), y, w)
    log(f"gamma-log IRLS converged in {iters} iterations; {X.shape[1]} parameters")

    Xn = X.to_numpy()
    mu = np.exp(Xn @ b)
    A = (Xn * w[:, None]).T @ Xn
    Ainv = np.linalg.inv(A)
    IFb_dom = (Xn * ((y - mu) / mu)[:, None]) @ Ainv
    pos = np.flatnonzero(dom)
    n = len(m)

    def lin_se(u_dom):
        z = np.zeros(n)
        z[pos] = u_dom
        return float(np.sqrt(des.variance_of_scores(z * m[C.WEIGHT].to_numpy(float))))

    # Park test: weighted LS of log squared residual on log fitted value
    lr2 = np.log(np.maximum((y - mu) ** 2, 1e-8))
    Z = np.column_stack([np.ones_like(mu), np.log(mu)])
    Az = (Z * w[:, None]).T @ Z
    g = np.linalg.solve(Az, (Z * w[:, None]).T @ lr2)
    IFg = (Z * (lr2 - Z @ g)[:, None]) @ np.linalg.inv(Az)
    lam_se = lin_se(IFg[:, 1])
    tc = stats.t.ppf(0.975, des.df)
    log(f"modified Park test: lambda = {g[1]:.3f} (95% CI {g[1]-tc*lam_se:.3f} to {g[1]+tc*lam_se:.3f})")

    X1 = design_matrix(d, pd.Series(1, index=d.index), cat_levels).to_numpy()
    X0 = design_matrix(d, pd.Series(0, index=d.index), cat_levels).to_numpy()
    mu1, mu0 = np.exp(X1 @ b), np.exp(X0 @ b)
    rows = []
    for code, p, pre in CELLS:
        cell = ((d["disease"] == code) & (d["care_path"] == p)).to_numpy().astype(float)
        W = (w * cell).sum()
        E1, E0 = (w * cell * mu1).sum() / W, (w * cell * mu0).sum() / W
        G1 = (X1 * (w * cell * mu1)[:, None]).sum(0) / W
        G0 = (X0 * (w * cell * mu0)[:, None]).sum(0) / W
        u1 = cell * (mu1 - E1) / W + IFb_dom @ G1
        u0 = cell * (mu0 - E0) / W + IFb_dom @ G0
        R = E1 / E0
        se_d, se_r = lin_se(u1 - u0), lin_se((u1 - R * u0) / E0)
        sec = d["provider_sector"].to_numpy()
        raw = []
        for s in (0, 1):
            cs = cell * (sec == s)
            raw.append((w * cs * y).sum() / (w * cs).sum())
        name = f"{C.FOCAL[code]} / {C.CARE[p]}"
        rows.append({"cell": name, "prespecified": pre, "records": int(cell.sum()),
                     "raw_gap_rs": raw[1] - raw[0], "E_private_rs": E1, "E_public_rs": E0,
                     "gap_rs": E1 - E0, "gap_lo": E1 - E0 - tc * se_d, "gap_hi": E1 - E0 + tc * se_d,
                     "ratio": R, "ratio_lo": R - tc * se_r, "ratio_hi": R + tc * se_r})
        log(f"{name:36s} raw {raw[1]-raw[0]:>9,.0f}  adjusted {E1-E0:>9,.0f} "
            f"[{E1-E0-tc*se_d:>9,.0f}, {E1-E0+tc*se_d:>9,.0f}]  ratio {R:.2f}"
            + ("" if pre else "  (descriptive only)"))
    pd.DataFrame(rows).to_csv(C.TABLES / f"rq3_glm_check_cells{sfx}.csv", index=False)
    (C.LOGS / f"rq3_glm_check{sfx}.log").write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
