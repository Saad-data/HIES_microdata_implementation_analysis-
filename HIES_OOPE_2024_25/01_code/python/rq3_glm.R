#!/usr/bin/env Rscript
# RQ3 primary model: survey-weighted gamma-log GLM for total out-of-pocket
# spending, focal illnesses, with cell-standardised private - public differences.
#
# Design   PSU prcode, strata pbs_stratum, weight; all 2,153 PSUs from the roster,
#          including the PSUs with no Section 3D row. Each is added as one
#          placeholder row that keeps its roster weight and sits outside the
#          model domain, so it contributes a zero score to every estimate.
#          Singleton strata: survey.lonely.psu = "adjust"
#          (= Stata singleunit(centered)); LONELY=average gives the scaled check.
# Model    oope_total ~ focal * sector * pathway + age band + sex + household size
#          + non-health consumption quintile + province + urban/rural + quarter
# Outputs  04_tables/rq3_glm_cells[_average].csv       adjusted differences by cell
#          04_tables/rq3_glm_coefficients[_average].csv
#          06_logs/rq3_glm[_average].log                design check, SE cross-check,
#                                                       Park test, interaction test
#
# Cell-standardised difference for illness d and pathway p:
#   E1 = weighted mean over the cell's records of mu(x, sector = private)
#   E0 = the same with sector = public;   difference = E1 - E0;   ratio = E1 / E0
# Standard errors linearise both the covariate average and the coefficient
# estimates (the analogue of Stata margins, vce(unconditional)), and use the
# full design through svyrecvar().
#
# Requires: install.packages(c("survey", "haven"))
# Run:      Rscript rq3_glm.R [project_root]
#           LONELY=average Rscript rq3_glm.R [project_root]

suppressPackageStartupMessages({
  library(survey)
  library(haven)
})

# Paths
script_dir <- local({
  a <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
  if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
})
args <- commandArgs(trailingOnly = TRUE)
root <- if (length(args)) args[1] else Sys.getenv("HIES_ROOT", file.path(script_dir, "..", ".."))
root <- normalizePath(root)
lonely <- Sys.getenv("LONELY", "adjust")
stopifnot(lonely %in% c("adjust", "average"))
options(survey.lonely.psu = lonely)
sfx <- if (lonely == "adjust") "" else "_average"
dir.create(file.path(root, "04_tables"), showWarnings = FALSE)
dir.create(file.path(root, "06_logs"), showWarnings = FALSE)
log_file <- file.path(root, "06_logs", paste0("rq3_glm", sfx, ".log"))
con <- file(log_file, open = "wt")
say <- function(...) { s <- paste0(...); cat(s, "\n"); writeLines(s, con) }

FOCAL <- c("21" = "High blood pressure", "19" = "Diabetes", "20" = "Heart disease",
           "10" = "Liver/kidney disease", "12" = "Stroke/paralysis")
CARE <- c("1" = "Inpatient", "2" = "Outpatient")
# Pre-specified decomposition cells, then the two descriptive-only inpatient cells
CELLS <- data.frame(code = c(21, 19, 20, 10, 12, 20, 10, 12, 21, 19),
                    path = c(2, 2, 2, 2, 2, 1, 1, 1, 1, 1),
                    prespecified = c(rep(TRUE, 8), FALSE, FALSE))

read <- function(p) as.data.frame(zap_labels(read_dta(p)))

# Data
m <- read(file.path(root, "03_derived", "master_health.dta"))
r <- read(file.path(root, "02_work", "roster_person.dta"))
if (!"cons_q_nonhealth" %in% names(m)) {
  q <- read(file.path(root, "02_work", "household_quintiles.dta"))[, c("hhcode", "cons_q_nonhealth")]
  m <- merge(m, q, by = "hhcode", all.x = TRUE)
}
keep <- c("hhcode", "prcode", "pbs_stratum", "weight", "oope_total", "disease", "care_path",
          "provider_sector", "primary_sample", "s1aq03", "s1aq51", "hhsize",
          "cons_q_nonhealth", "province", "region", "quarter")
miss_cols <- setdiff(keep, names(m))
if (length(miss_cols)) stop("Missing in master: ", paste(miss_cols, collapse = ", "))
m <- m[, keep]

psus <- unique(r[, c("prcode", "pbs_stratum", "weight")])
if (anyDuplicated(psus$prcode)) stop("A PSU has more than one stratum or weight on the roster.")
chk <- merge(unique(m[, c("prcode", "pbs_stratum", "weight")]), psus, by = "prcode",
             suffixes = c("", ".r"))
if (any(chk$pbs_stratum != chk$pbs_stratum.r) || any(abs(chk$weight - chk$weight.r) > 1e-6))
  stop("Stratum or weight on the master differs from the roster.")

empty <- psus[!psus$prcode %in% m$prcode, ]
if (nrow(empty)) {
  ph <- as.data.frame(matrix(NA, nrow(empty), length(keep), dimnames = list(NULL, keep)))
  ph$prcode <- empty$prcode; ph$pbs_stratum <- empty$pbs_stratum; ph$weight <- empty$weight
  ph$primary_sample <- 0
  m <- rbind(m, ph)
}
say("records ", nrow(m) - nrow(empty), "; PSUs with no Section 3D row added as placeholders: ", nrow(empty))

m$ageband <- as.numeric(as.character(cut(m$s1aq51, c(-1, 4, 14, 29, 44, 59, 200), labels = 1:6)))
covs <- c("ageband", "s1aq03", "hhsize", "cons_q_nonhealth", "province", "region", "quarter")
base_dom <- with(m, primary_sample %in% 1 & disease %in% as.numeric(names(FOCAL)) &
                   provider_sector %in% 0:1 & care_path %in% 1:2 & oope_total > 0)
base_dom[is.na(base_dom)] <- FALSE
cc <- complete.cases(m[, covs])
dom <- base_dom & cc
say("focal inpatient/outpatient records: ", sum(base_dom),
    "; dropped for a missing covariate: ", sum(base_dom & !cc), "; model domain: ", sum(dom))

# Model variables. Rows outside the domain get valid filler values. They keep
# their roster weight and sit outside the domain, so their scores are zero.
# svyglm must not drop them: dropping rows would drop PSUs from the variance.
fill_factor <- function(x, levels) { f <- factor(x, levels = levels); f[!dom] <- levels[1]; f }
lev_num <- function(v) sort(unique(m[[v]][dom]))
m$y      <- ifelse(dom, m$oope_total, 1)
m$focal  <- fill_factor(m$disease, as.numeric(names(FOCAL)))
m$sector <- fill_factor(m$provider_sector, c(0, 1))
m$path   <- fill_factor(m$care_path, c(2, 1))
m$age_f  <- fill_factor(m$ageband, lev_num("ageband"))
m$sex_f  <- fill_factor(m$s1aq03, lev_num("s1aq03"))
m$q_f    <- fill_factor(m$cons_q_nonhealth, lev_num("cons_q_nonhealth"))
m$prov_f <- fill_factor(m$province, lev_num("province"))
m$reg_f  <- fill_factor(m$region, lev_num("region"))
m$qtr_f  <- fill_factor(m$quarter, lev_num("quarter"))
m$hhs    <- ifelse(dom, m$hhsize, median(m$hhsize[dom]))
m$dom    <- as.numeric(dom)
m$y_all  <- ifelse(is.na(m$oope_total), 0, m$oope_total)

fml <- y ~ focal * sector * path + age_f + sex_f + hhs + q_f + prov_f + reg_f + qtr_f

des <- svydesign(ids = ~prcode, strata = ~pbs_stratum, weights = ~weight, nest = TRUE, data = m)
n_psu <- length(unique(m$prcode)); n_str <- length(unique(m$pbs_stratum))
n_single <- sum(table(unique(m[, c("prcode", "pbs_stratum")])$pbs_stratum) == 1)
df_des <- n_psu - n_str
say("design: ", n_psu, " PSUs, ", n_str, " strata, ", n_single, " singleton strata, df ", df_des,
    "; lonely PSU rule '", lonely, "'")
if (n_psu != nrow(psus)) stop("Design PSUs differ from the roster PSU list.")

# SE cross-check against svy.py
mu_chk <- svymean(~y_all, subset(des, primary_sample %in% 1))
say(sprintf("cross-check, primary-sample mean OOPE: Rs %.1f, SE %.1f (compare rq12_descriptives.log)",
            coef(mu_chk), SE(mu_chk)))

# Fit
dsub <- subset(des, dom == 1)
g0 <- glm(fml, family = Gamma(link = "log"), data = m[dom, ],
          weights = weight / mean(weight), control = glm.control(maxit = 100))
fit <- svyglm(fml, design = dsub, family = Gamma(link = "log"), start = coef(g0),
              control = glm.control(maxit = 100))
if (any(is.na(coef(fit)))) stop("Aliased coefficients: ", paste(names(coef(fit))[is.na(coef(fit))], collapse = ", "))
say("gamma-log GLM converged: ", fit$converged, "; dispersion ", signif(summary(fit)$dispersion[1], 4))

V <- vcov(fit)
ct <- data.frame(term = names(coef(fit)), estimate = coef(fit), se = sqrt(diag(V)))
ct$t <- ct$estimate / ct$se
ct$p <- 2 * pt(-abs(ct$t), df_des)
ct$exp_estimate <- exp(ct$estimate)
write.csv(ct, file.path(root, "04_tables", paste0("rq3_glm_coefficients", sfx, ".csv")), row.names = FALSE)

tt <- regTermTest(fit, ~ focal:sector:path, df = df_des, method = "Wald")
say(sprintf("three-way interaction (focal x sector x pathway), Wald F = %.3f on %d and %d df, p = %.4g",
            tt$Ftest, as.integer(tt$df), as.integer(tt$ddf), tt$p))

# Linearisation machinery
Tm <- delete.response(terms(fit))
mm <- function(d) model.matrix(Tm, d, contrasts.arg = fit$contrasts)
X <- mm(m)
stopifnot(identical(colnames(X), names(coef(fit))))
b <- coef(fit)
w <- m$weight
d <- m$dom
mu <- as.vector(exp(X %*% b))
A <- crossprod(X * (w * d), X)            # expected information for gamma-log, sum w x x'
Ainv <- solve(A)
IFb <- (X * (d * (m$y - mu) / mu)) %*% Ainv  # sum_i w_i IFb_i ~ beta_hat - beta
lin_var <- function(Z) svyrecvar(as.matrix(Z) * w, des$cluster, des$strata, des$fpc,
                                 postStrata = des$postStrata)
V_if <- lin_var(IFb)
rel <- max(abs(sqrt(diag(V_if)) / sqrt(diag(V)) - 1))
say(sprintf("check: linearised coefficient SEs vs svyglm, max relative difference %.2e", rel))

# Park test
lr2 <- ifelse(dom, log(pmax((m$y - mu)^2, 1e-8)), 0)
lmu <- ifelse(dom, log(mu), 0)
# update the full design, then subset, so every PSU stays in the variance
des_p <- subset(update(des, lr2 = lr2, lmu = lmu), dom == 1)
park <- svyglm(lr2 ~ lmu, design = des_p)
lam <- coef(park)["lmu"]; lam_se <- SE(park)["lmu"]
say(sprintf("modified Park test: lambda = %.3f (95%% CI %.3f to %.3f); 1 Poisson, 2 gamma, 3 inverse Gaussian",
            lam, lam - qt(0.975, df_des) * lam_se, lam + qt(0.975, df_des) * lam_se))

# Cell-standardised gaps
tc <- qt(0.975, df_des)
rows <- list()
for (i in seq_len(nrow(CELLS))) {
  code <- CELLS$code[i]; p <- CELLS$path[i]
  cell <- as.numeric(dom & m$disease == code & m$care_path == p)
  cell[is.na(cell)] <- 0
  W <- sum(w * cell)
  m1 <- m; m1$sector <- factor(rep(1, nrow(m)), levels = c(0, 1))
  m0 <- m; m0$sector <- factor(rep(0, nrow(m)), levels = c(0, 1))
  X1 <- mm(m1); X0 <- mm(m0)
  mu1 <- as.vector(exp(X1 %*% b)); mu0 <- as.vector(exp(X0 %*% b))
  E1 <- sum(w * cell * mu1) / W; E0 <- sum(w * cell * mu0) / W
  G1 <- colSums(X1 * (w * cell * mu1)) / W; G0 <- colSums(X0 * (w * cell * mu0)) / W
  u1 <- cell * (mu1 - E1) / W + as.vector(IFb %*% G1)
  u0 <- cell * (mu0 - E0) / W + as.vector(IFb %*% G0)
  R <- E1 / E0
  uR <- (u1 - R * u0) / E0
  # raw (unadjusted) weighted means by sector in the cell
  raw <- sapply(0:1, function(s) {
    cs <- cell * (m$provider_sector %in% s)
    Ws <- sum(w * cs); ms <- sum(w * cs * m$y) / Ws
    c(ms, cs * (m$y - ms) / Ws)
  })
  u_raw <- raw[-1, 2] - raw[-1, 1]
  Vc <- lin_var(cbind(u1, u0, u1 - u0, uR, u_raw))
  se <- sqrt(diag(Vc))
  diff <- E1 - E0
  rows[[i]] <- data.frame(
    cell = paste(FOCAL[as.character(code)], CARE[as.character(p)], sep = " / "),
    disease_code = code, care_path = p, prespecified = CELLS$prespecified[i],
    records = sum(cell), private = sum(cell * (m$provider_sector %in% 1)),
    public = sum(cell * (m$provider_sector %in% 0)), psus = length(unique(m$prcode[cell == 1])),
    raw_gap_rs = raw[1, 2] - raw[1, 1], raw_gap_lo = raw[1, 2] - raw[1, 1] - tc * se[5],
    raw_gap_hi = raw[1, 2] - raw[1, 1] + tc * se[5],
    E_private_rs = E1, E_private_lo = E1 - tc * se[1], E_private_hi = E1 + tc * se[1],
    E_public_rs = E0, E_public_lo = E0 - tc * se[2], E_public_hi = E0 + tc * se[2],
    gap_rs = diff, gap_lo = diff - tc * se[3], gap_hi = diff + tc * se[3],
    ratio = R, ratio_lo = R - tc * se[4], ratio_hi = R + tc * se[4],
    gap_p = 2 * pt(-abs(diff / se[3]), df_des))
  say(sprintf("%-36s raw %9.0f  adjusted %9.0f [%9.0f, %9.0f]  ratio %.2f%s",
              rows[[i]]$cell, rows[[i]]$raw_gap_rs, diff, rows[[i]]$gap_lo, rows[[i]]$gap_hi, R,
              if (CELLS$prespecified[i]) "" else "  (descriptive only)"))
}
out <- do.call(rbind, rows)
write.csv(out, file.path(root, "04_tables", paste0("rq3_glm_cells", sfx, ".csv")), row.names = FALSE)
say("Compare gap_rs with gap_rs and gap_direct_total_model_rs in rq3_gap_cells.csv (AIPW).")
say("Compare with rq3_glm_check.py, which fits the same model in numpy with cell dummies.")
close(con)
