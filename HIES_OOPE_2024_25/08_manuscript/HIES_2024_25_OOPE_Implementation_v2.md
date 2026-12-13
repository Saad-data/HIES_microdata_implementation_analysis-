# HIES 2024–25 OOPE project: implementation plan, version 3

Version 3, 21 October 2026. Merges the six-question addendum into version 2 before OSF registration. RQ1–RQ4 are unchanged. RQ5 and RQ6 are new, and none of their outcomes has been computed or seen. Where this plan and `HIES_OOPE_2024_25/02_work/analysis_decision_log.md` disagree, the log is the record.

Three corrections were made against the log and against the Stata files before any research-question script was run on the real data:

- The 383 inpatient outlet rows split into 15 with a facility charge, 125 medicines only, and 243 other rows. Of those 243, 237 have a doctor fee and no facility charge.
- The published design keeps all 2,153 PSUs, so the degrees of freedom are 1,995. The earlier standard error used only the 2,145 PSUs on the health file and had 1,987 degrees of freedom.
- Section 6 item rows do not add up to the part-total lines. Part D is not rebuilt from items. The part-total lines stay the consumption source.

---

## 1. Title and framing

**Working title**

> Where Households Pay, Which Illnesses Break Them, and What to Cover Next: Out-of-Pocket Health Spending in Pakistan, HIES 2024–25

**The problem.** Pakistan protects households from health costs in two ways. The Sehat Sahulat Programme pays mainly for hospital admission, and public facilities are meant to treat patients without charge. Enrolment has relied on a poverty registry. None of these three design choices has been compared with where households actually spend, what they pay for, or which households end up with catastrophic costs.

**One story, three steps**

| Step | Question | RQ |
| --- | --- | --- |
| Where the money goes | Which pathway, which items, and how private and public bills differ after adjustment | RQ1, RQ2, RQ3 |
| Which illnesses carry the heaviest bills | Whether the bill is a large inpatient share or a medicines-heavy bill outside hospital, and how households cope | RQ5 |
| Who to protect, and with what | Targeting households at risk, and which added benefit protects the most households per rupee | RQ4, RQ6 |

RQ6 joins the two halves. It costs the benefits that RQ1, RQ2 and RQ5 point to, and it uses the RQ4 risk score to test targeting against universal cover.

**The study.** We use the HIES 2024–25 Section 3D records, which give each sick person's main illness, provider, care pathway and itemised spending over 12 months, to answer six questions.

| | Question | Type | Method |
| --- | --- | --- | --- |
| RQ1 | For each named illness, what share of out-of-pocket spending falls outside inpatient care? | Descriptive | Design-weighted ratios of totals |
| RQ2 | Within each illness, sector and pathway, what does the money buy, and what do patients of public facilities still pay for? | Descriptive | Design-weighted component shares |
| RQ3 | Which components account for the adjusted difference between private and public spending? | Adjusted comparison | Gamma-log GLM (primary for totals); cross-fitted AIPW for the additive component decomposition; omitted-variable sensitivity bounds |
| RQ4 | Can households facing catastrophic spending be identified from information a targeting programme holds, and how many does poverty-based targeting miss? | Prediction | Gradient boosting and logistic regression, PSU-grouped cross-fitting, leave-one-province-out testing, targeting curves |
| RQ5 | For each named illness, is the financial harm a large inpatient share or a medicines-heavy bill outside hospital, and how do households whose largest bill was that illness cope? | Descriptive, with an adjusted association for coping | Design-weighted cost profiles; household coping markers |
| RQ6 | If one benefit were added, which would move the most households out of catastrophic spending per rupee of household spending removed, and who would gain? | Static microsimulation | Remove covered spending, recompute catastrophic spending, no behavioural response |

RQ1 and RQ2 say where the money goes. RQ3 says how the private and public totals differ after adjustment, and, once the decomposition is run, which items make up that difference. RQ5 says which illnesses carry the heaviest bills, and of what kind. RQ4 says who a better-designed benefit would need to reach. RQ6 costs the additions as household spending removed, not as a payment by the state. The machine learning serves RQ3 (flexible adjustment and sensitivity) and RQ4 (prediction and targeting). It is not used to describe RQ1, RQ2 or RQ5. RQ6 uses the RQ4 score only in scenarios S7 and S8.

---

## 2. Novelty, stated within the evidence

Already established, and not claimed as new:

- public/private and inpatient/outpatient OOPE and its composition in Pakistan (Khalid et al., 2021, with the 2021 correction);
- blood-pressure and diabetes medication burden and CHE (Datta et al., 2019);
- socioeconomic inequality in OOPE and CHE (Zubair et al., 2024; Bashir et al., 2024);
- disease-related OOPE in HIES 2018–19 (Naz & Sriram, 2024);
- component shares of out-of-pocket spending, for inpatient and outpatient care, in India (Ambade et al., 2022);
- a decomposition of the public–private hospitalisation gap in India (Ram, 2019);
- distress financing by disease for hospitalisation episodes in India (Kastor and Mohanty, 2018).

Prediction of catastrophic spending outside Pakistan is a search line, not a cited result. Line (d) has not been run, so those papers are not listed here.

What this study adds:

1. named illnesses rather than disease groups, with a 12-month recall common to every care type (HIES 2018–19 used three months);
2. the share of spending that falls outside an inpatient benefit, by illness (RQ1);
3. what patients of public facilities pay for, read through the manual's rule that the provider is the place of care, not the place of payment (RQ2);
4. an additive decomposition of the adjusted private–public gap into components for named illnesses, in outpatient as well as inpatient care, with bounds on how much unmeasured severity could change it (RQ3). An unadjusted component decomposition of the hospitalisation gap exists for India (Ram, 2019). The total-gap model has been run and is preliminary. The item decomposition has not been estimated;
5. a comparison of risk-based targeting with poverty-based targeting for catastrophic spending in Pakistan, and of the gain from recording chronic illness (RQ4). Not yet estimated;
6. a classification of named illnesses by the kind of financial harm their bills show, shock against drain, using all care pathways and a flu-or-fever reference (RQ5). Distress financing by disease has been reported for hospitalisation in India (Kastor and Mohanty, 2018). The classification has not been estimated;
7. the cost of alternative additions to the national benefit package against the households they would protect (RQ6). The cost is household spending removed. The scenarios have not been estimated.

Component shares of out-of-pocket spending have been reported for India (Ambade et al., 2022). A decomposition of the public–private hospitalisation gap has been reported for India (Ram, 2019). Neither is a Pakistani named-illness account of outpatient and inpatient care.

Contribution sentence until the formal search is finished:

> We found no nationally representative Pakistani study that estimated out-of-pocket spending for named illnesses by provider, care pathway and item, classified illnesses by the kind of financial harm their bills show, and costed alternative additions to the national benefit package against the households they would protect.

**Empirical evidence is preliminary and incomplete.** Estimated on the real files: the file build, the design, the consumption checks, the copy scan, and the gamma-log model for the total private–public gap (ten cells, the Park test, the three-way Wald test, and the Part B battery). Those gamma outputs were seen before registration and do not answer the six questions. Not estimated: RQ1, RQ2, the item decomposition, RQ4, RQ5, RQ6, and the sensitivities. The literature supports the questions. It does not supply these estimates.

Reading of the estimates already seen, corrected on 13 December 2026 against `04_tables/rq3_glm_cells.csv` and the master file. The eight pre-specified cells do not share a sign. For outpatient high blood pressure, diabetes and heart disease, both the rupee-gap interval and the ratio interval lie above the null. Across those three, 77, 81 and 84 percent of the rounded raw gaps remain. Those are three point ratios, not a confidence interval. Outpatient stroke and inpatient heart disease have a rupee-gap interval above zero and a ratio interval that includes 1 (0.80 to 2.81, and 0.94 to 2.72). Inpatient stroke is lower on both intervals; the ratio interval is 0.19 to 0.75. Copied groups are 28.7 percent of that cell’s private weight, and the collapsed estimate has not been run. The liver or kidney inpatient unit with 34 records moves its gap by 0.53 of a standard error. The influence table showed the 34 records. A rule that drops a unit only at one standard error would have kept it. The file-wide scan found the copies in the other units. Unweighted inpatient records are 4.5 percent of high-blood-pressure inpatient-plus-outpatient records and 52.0 percent of stroke records. Those are record counts, not spending shares. The largest Python-to-R difference in the ten cell gaps is Rs 0.10. Registration declares this reading along with the ten differences. It is not a reason to drop a cell or to refit.

Formal search (PRISMA-S log in `07_literature/search_log.xlsx`): PubMed, Scopus, Web of Science, Google Scholar for citation chasing. Lines: (a) Pakistan AND out-of-pocket AND (disease OR provider OR component); (b) Pakistan AND (Sehat Sahulat OR health card) AND (outpatient OR out-of-pocket OR targeting); (c) without Pakistan: out-of-pocket AND component AND (public OR private) AND disease; (d) catastrophic health expenditure AND (machine learning OR prediction OR targeting); (e) Pakistan AND (benefit package OR coverage OR simulation) AND (out-of-pocket OR catastrophic); (f) (illness OR disease) AND (catastrophic OR coping OR borrowing OR distress financing) AND (Pakistan OR South Asia). Lines (b), (d), (e) and (f) carry the newer claims.

Policy facts are cited from primary sources in the implementation report: the 2022 ministry financing review (out-of-pocket payment was 51.9 percent of total health expenditure), the PID press release of 6 February 2019, the PHIMC programme page (secondary care up to Rs 60,000 and priority diseases up to Rs 400,000 per family per year; one day before and five days after admission; no outpatient benefit), Durr-e-Nayab, Farooq and Kunwal (2024) on outpatient medicines and revisits and on NSER enrolment at a proxy-means-test score of 32.5 against 16.17 for BISP, and the SDPI/GIZ evaluation (2025). The July 2025 Punjab change is still a news report of a PHIMC circular (The Express Tribune, 30 June 2025). The circular is outstanding. Do not cite the Commonwealth Fund profile.

---

## 3. Data and unit of analysis

Secondary analysis of the HIES 2024–25 public microdata (PBS). Files: `sec_3d_outofpockethealthexp.dta`, `balancesheet.dta`; `plist_roster.dta`, `section_info.dta`, `weight.dta`, `sec_2ab_education.dta`, `sec_1b_emp_income.dta`, `sec_05m1_housingchar.dta`, `sec_05m2_watersanitation.dta`, `sec_6a_consum_exp.dta`. RQ5b also uses `sec_9b.dta` and `sec_05m4_fies.dta`, copied into `00_raw/stata` on 21 October 2026. Values in those files were not edited. Four provinces; Islamabad (212 households) is inside Punjab; AJK and GB are not in the extract.

**Unit (RQ1–RQ3): one record per sick person.** Of 113,063 people with a person id, 113,061 have one Section 3D row. The questionnaire allows one row per person × illness × provider, but interviewers recorded one main illness and one provider. Methods must state:

- a hypertension record is the 12-month spending of a person whose main reported illness was hypertension, and may include or omit other care;
- two conditions in the same person, and mixed public/private use, are not observed;
- the private–public comparison is between people whose main provider differed;
- provider is the place of care (manual p. 52), so medicines bought outside a public facility are attributed to the public provider;
- chronic refills are outpatient care at the last provider visited (manual p. 52);
- all recorded totals are at least Rs 10, so estimates are conditional on positive spending.

**Unit (RQ4): household.** All 30,123 households; households with no Section 3D row have zero OOPE.

**Linkage** (log): health rows link to the roster on `hhcode` + `s3dq03`; 12 rows are unmatched; three member-number conflicts stay on `s3dq03` with `id_conflict` set. `hhcode = prcode × 1000 + hhno` on every household, stored as double. Master: 113,065 records. Primary sample (inpatient or outpatient, illness recorded): 95,327 records.

**Components** (log): a blank component is zero (44 of 44 partly blank rows reconcile). 113,042 records are fully itemised; 23 have a positive unallocated amount. That amount is a footnote, not a bar in Figure 3. It is kept as `c_unalloc` so the component shares can be checked against the total, and so the RQ3 decomposition adds to the total gap. No record has components above the total.

**Copied bills.** Three or more people in one household share the same illness, provider, care type and component amounts on 7,415 of 113,065 Section 3D rows (6.6%), in 1,850 of 29,816 households with a health row (6.2%). Outside flu or fever, the rows are concentrated in private-hospital inpatient bills with no admission, room or surgery charge: 385 groups and 1,911 rows. Methods states that inpatient spending at private hospitals for stroke and for liver or kidney disease is partly a household bill recorded against each member, children included. The primary estimates keep every row. Sensitivities 10a, 10b and 10c keep one row per copied bill.

The same shape, an inpatient label with no facility charge, is what flagged the 383 pharmacy, shop and lady-health-worker rows. Three of those 383 rows sit in a copied group of three or more, so the copy rule does not remove that set. It shows that a private hospital can carry the same shape when one household bill is written onto each member.

Limitations states the same point in one line: inpatient spending at private hospitals for stroke and liver or kidney disease is partly household bills recorded against each member. The primary estimates keep those rows, and the copy-rule sensitivities are reported beside them for those two cells.

---

## 4. Survey design

`prcode` is the PSU; `pbs_stratum` is the first three digits of `prcode`; `weight` is the PSU weight. 158 strata, 2,153 PSUs, 9 singleton strata (matches Shah, Alam & Asghar, 2026). Singletons: centred (primary), scaled (check).

All PSUs stay in the design, including the 8 with no Section 3D row. With those PSUs included, the design degrees of freedom are 1,995. A calculation that drops the 8 empty PSUs uses 2,145 PSUs and 1,987 degrees of freedom; that was the earlier health-file check, and it is not the published design. Domain estimates set records outside the domain to zero. `01_code/python/svy.py` implements this. Before any estimate is published, reproduce one mean and SE in R:

```r
library(survey); options(survey.lonely.psu = "adjust")
d <- svydesign(ids = ~prcode, strata = ~pbs_stratum, weights = ~weight, nest = TRUE, data = master)
svymean(~oope_total, subset(d, primary_sample == 1))
```

The R object has to be built from the full PSU list, not from the health-file rows alone, or the standard error will match the 1,987-df check rather than the published design. The R gamma GLM for RQ3 uses the same design object (`svyglm(..., family = Gamma(link = "log"))`).

---

## 5. Socioeconomic measure

Section 6 is the consumption source. Paid parts A–C and E rebuilt from the Section 6 part-total lines match the balance sheet. Part D does not, for 11,724 households (Section 6 higher in 2,060, lower in 9,664). The gap between rebuilt paid consumption and `z` equals the part D gap for 28,655 households, so `z` carries a part D figure that differs from the edited Section 6 line. Total consumption = paid + unpaid, parts A–D, taken from the part-total lines (item codes 1000, 2000, 4000, 5000). No constructed measure reproduces PBS Table 2 within 1% (closest: +97, +37, +6, −37, −103 households).

Part-total lines stay the consumption source. Item rows do not replace them. The 18% figure is part D only: paid item codes 51101–62104 are 18% of the part D line (median household ratio 0.17, interquartile range 0.10–0.26). Parts A, B, C and E go the other way. Their item sums are larger than the part line (median ratios about 2.4, 3.7, 1.6 and 6.2), with a wide spread. No value column, and no multiple such as 12 or 26, lines the item sums up with the paid total. Coverage is not the cause: a household with a part line almost always has item rows (median 13 rows in part D, 27 in the fortnightly food list).

The health items are on the same annual footing as the part-total lines. Summing every value column of codes 61101, 61102 and 62101–62104, and dividing by total consumption, gives a weight-weighted share of 3.36% (3.37% with person weights). PBS reports 3.34%. Paid values alone give 3.08%. Multiplying the health items by 12 would make the share 37%, so they are already annual. Subtracting them from the part-total lines removes about the right amount of health spending. Scaling them up by the part D item-to-total ratio would multiply the share by about six and is not used.

- Table 1 uses author-constructed quintiles of monthly per-capita total consumption, with the agreement table in the supplement.
- RQ3 adjusts for `cons_q_nonhealth`: population quintiles of per-capita non-health consumption. Non-health consumption is the part-total aggregate minus the COICOP 06 item rows, unscaled. A sensitivity covariate ranks households on total consumption minus the household's Section 3D total, because those two health measures agree in aggregate and differ within households.

---

## 6. Focal illnesses and cells (frozen before testing)

High blood pressure, diabetes, heart disease, liver/kidney disease, stroke/paralysis. Cancer is descriptive only. Primary-sample records:

| Illness | Public outpatient | Private outpatient | Public inpatient | Private inpatient |
| --- | ---: | ---: | ---: | ---: |
| High blood pressure | 814 | 1,732 | 63 | 58 |
| Diabetes | 636 | 1,495 | 75 | 107 |
| Heart disease | 410 | 539 | 158 | 169 |
| Liver/kidney disease | 377 | 603 | 104 | 246 |
| Stroke/paralysis | 89 | 165 | 42 | 233 |

Self-medication records exist only for hypertension (229) and diabetes (173) among the focal illnesses, so the self-medication comparison is limited to those two and acute illness.

**RQ3 decomposition cells (pre-specified):** outpatient for all five illnesses; inpatient for heart disease, liver/kidney disease and stroke. Inpatient hypertension and diabetes are reported descriptively only.

---

## 7. Methods by question

### RQ1. Spending outside inpatient care

For illness d, the share of weighted OOPE in pathway p is Σ w·y·1[p] / Σ w·y over illness records (inpatient, outpatient, self-medication). Headline: the share outside inpatient care, with linearised 95% CI. Also the weighted national total by illness. Script: `rq12_descriptives.py`.

### RQ2. What the money buys

For each focal illness × sector × pathway: records, PSUs, weighted mean with CI, weighted median and IQR, and the share of each component (ratio of weighted totals) with CI. The public-sector rows answer "what public care still costs". Cells with fewer than 30 records or 20 PSUs are flagged. The unallocated amount is stored and footnoted; it is not drawn as its own bar. Script: `rq12_descriptives.py`.

### RQ3. Where the private–public gap comes from

**Primary model for the total (R `survey`, `rq3_glm.R`):** gamma-log GLM on `oope_total`, focal illnesses only, with `focal × sector × pathway` and covariates age band, sex, household size, `cons_q_nonhealth`, province, urban/rural, quarter. The design is built from the roster's full PSU list, with the PSUs that have no Section 3D row kept in the file so the degrees of freedom stay 1,995. Check the variance family with a modified Park test (λ ≈ 2 supports gamma; Khalid et al. found 2.1–2.3). Report adjusted private − public differences standardised to each cell's own covariate distribution. The three-way interaction test is reported, not headlined. `rq3_glm_check.py` fits the same model with 20 cell indicators instead of main effects and interactions, so the fitted values and the cell differences match the R script and the coefficients do not. Both have been run on the real files. The cell differences agree to at most Rs 0.10. The NumPy results were seen before registration.

**Decomposition (Python, `rq3_dml_gap.py`):** cross-fitted AIPW. The script has not been run. The rules in this paragraph and in Section 14 were fixed on 13 December 2026, before any decomposition output.

- Primary nuisance models: gradient boosting with Poisson loss for each of the 11 components and the unallocated amount; gradient boosting for P(private | covariates, illness, pathway). These stay the primary models.
- Five folds grouped by PSU, on ten partitions. The seeds are 20261020, 20261120, 20261220, 20270120, 20270220, 20270320, 20270420, 20270520, 20270620 and 20270720. The first is the seed already in `oope_config.py`.
- The reported component gaps are the means of the ten partition-specific gaps. The mean of a sum equals the sum of the means, so the components add to the reported total. The median of the ten totals is reported beside that mean. It is a robustness figure. It is not required to equal the sum of the component medians, and the interval is not built for it. The interval uses the design-based variance of the scores after they have been averaged across partitions, passed through `svy.py`. That variance matches the averaged estimator. The standard deviation of the ten totals is reported next to the interval. It is not a standard error, it is not divided by the square root of ten, and it is not omitted. The table also records how many of the ten totals have the same sign as the mean.
- Component gaps are reported in rupees. They add to the AIPW total, and that additivity is checked on every repetition and on the medians. A directly modelled total is a check against the component sum and against the gamma model. A component's share of the net gap is secondary. It is shown only when the absolute median total is at least twice its design-based standard error. The standard error of a share uses the joint covariance of the component scores.
- Primary clipping is [0.02, 0.98]. The same first-seed decomposition is repeated at [0.01, 0.99], [0.05, 0.95] and [0.10, 0.90]. Each cell reports the weighted propensity distribution, the effective sample size, the largest inverse-probability weight, and the weighted share clipped. A cell is flagged when any one of the following holds. The thresholds are in `oope_config.py` and are not revised after the cell results are seen. The weighted share clipped at the primary bounds exceeds 0.05. The effective sample size of the inverse-probability weights is below 50. The effective sample size in either sector is below 30. The weighted 5th to 95th percentiles of the propensity in the two sectors do not overlap. After weighting, any covariate has an absolute standardised difference above 0.10. A flagged cell also gets an overlap-weighted contrast. That contrast is the overlap population. It is not a corrected version of the primary gap.

**Sensitivity to unmeasured severity:** Chernozhukov et al. (2022) bounds. For each cell, report the robustness value: the share of residual variation in spending and in provider choice that an unobserved confounder would need to explain to bring the gap to zero (RV) or to make the CI include zero (RV_ci). Also report the bias bound at 1%, 2%, 5% and 10%. The same calculation is repeated with one observed group removed at a time: non-health quintile, age band, province, and urban or rural. The robustness value is set beside the strongest of those four. The comparison says how the required association compares with an association the file already measures. It does not show that no omitted factor exists.

**Synthetic test (done 20 Oct 2026):** with the confounder observed, all eight cell CIs covered the true gap; the doctor-fee and diagnostic effects were recovered, and medicines and transport were centred on zero. With the confounder only partly observed (a coarse quintile), the adjusted gaps stayed above the truth. This is the pattern the sensitivity bounds are there to quantify. The synthetic numbers are not estimates for Pakistan.

**Language:** "people whose main provider was private spent Rs X more, after adjustment"; never "private care causes".

### RQ4. Targeting catastrophic spending

**Outcomes (household):** `che10` and `che25` (Section 3D OOPE / Section 6 total consumption > 10%, > 25%), and `che10_out` (outpatient + self-medication OOPE > 10%, the spending an inpatient benefit does not pay for). Concordance with a Section 6 health-item numerator is reported.

**Features:**

- Tier A: registry-type information (composition, head's age, sex, marital status, education, employment status, disability, dwelling, assets, water and sanitation, province, urban/rural). Excludes consumption, income and spending.
- Tier B: Tier A + reported chronic illness in the household. Limitation: Section 3D rows exist only where money was spent, so Tier B overstates what a registry would know. Sensitivities 10a, 10b and 10c rebuild the household out-of-pocket total and these Tier B features from the rows that remain. A copied stroke bill then counts as one household member with a chronic illness, not one for every row the bill was written on.

Education uses an ordered rank, not the raw `s2bq05` code. People who never attended are 0. People who left school use `s2bq05`. People still in school use `s2bq10`, because `s2bq05` is blank for them. Play group, nursery and prep rank below class 1. Code 28 ("other") stays missing. The rank is approximate years of schooling.

**Models:** L2 logistic regression and gradient boosting, fitted with survey weights.

**Validation:**

- out-of-fold predictions from five PSU-grouped folds;
- leave-one-province-out testing;
- weighted AUC, PR-AUC and Brier score;
- calibration intercept, slope and a decile plot;
- at 20% enrolment: capture, precision, exclusion error, inclusion error, lift over a random draw, incremental capture against the proxy means test, the area under the targeting curve, and the enrolment share required to reach half of catastrophic households.

The gradient-boosting and logistic models use fixed hyperparameters (`learning_rate=0.05`, L2 penalty `C=1`). No hyperparameter is chosen from the data. Nested tuning is not part of the primary. If a later change selects a hyperparameter, that choice is made in an inner three-fold PSU-grouped split inside each outer training fold, and imputation, encoding and scaling stay inside the training fold.

Intervals for a fixed set of out-of-fold predictions use 1,000 within-stratum PSU replicates. Those intervals are conditional on the fitted predictions. The contrast between gradient boosting and the proxy means test, at 20% capture, is also computed from 200 replicates that refit both pipelines. That second interval is the one used to say whether the two rules differ.

The bootstrap draws primary sampling units with replacement inside each stratum. A stratum with n units contributes n − 1 draws. Drawing n units would make the expected weight too large by n / (n − 1). A stratum with one unit is kept once and is not rescaled. In a stratum with n units, a unit drawn m times has replicate weight m × n / (n − 1) times its original weight. The draws add to n − 1, so the scale factors add to n. A unit that is not drawn has weight zero. Means, shares and enrolment cuts use the replicate weights as their denominator. The fold map is built once, on the original units, and is not redrawn inside a replicate. A new fold map inside a replicate would be a different procedure. `bootstrap_folds.py` is that rule. The 200 refits of the gradient-boosting model are not started by the current targeting script. The fixed-prediction interval in `rq4_targeting.py` and in Part D uses the same weights.

A secondary curve uses probabilities that have been recalibrated. Logistic recalibration is fit on out-of-fold predictions from the outer training fold only, and applied to the outer test fold. The headline curve keeps the ranking of the uncalibrated scores. Recalibration is for reading a score as a probability, and for the province check. It is not a new model.

Subgroup capture, exclusion error and calibration are reported for urban and rural households, province, a female head, any member aged 60 or older, any recorded disability, and non-health quintile. A subgroup metric is suppressed when the subgroup has fewer than 50 catastrophic households or fewer than 20 sampling units. Unequal performance is reported with its interval. It is not a requirement that every group match the national figure.

**Targeting curves** (headline): the share of catastrophic households reached when 5–50% of households are enrolled, under each rule:

- random;
- a proxy means test (cross-fitted ridge regression of log per-capita non-health consumption on Tier A; poorest first);
- actual poorest (oracle);
- Tier A;
- Tier B;
- any chronic illness;
- any hospitalised member, shown as a point for the reach of an inpatient benefit.

Capture at 20% enrolment is reported by province, urban/rural and quintile.

**Interpretation:** permutation importance (drop in weighted PR-AUC) describes which features improve prediction. It is not read as causes.

Script: `rq4_targeting.py`. Not run on the real files.

### RQ5. Shock illnesses and drain illnesses

**Question.** For each named illness, is the financial harm a large inpatient share or a medicines-heavy bill outside hospital, and how do households whose largest bill was that illness cope?

**Unit.** Illness records for RQ5a. Households for RQ5b.

**RQ5a. Illness cost profile.** Records with inpatient, outpatient or self-medication. Design-based. Illnesses: the five focal illnesses, cancer (descriptive), and flu or fever as the acute comparison.

| Metric | Definition |
| --- | --- |
| Annual cost | Weighted mean and median of `oope_total` |
| Burden | Weighted mean of `oope_total` / household annual non-health consumption |
| Concentration | Share of the illness's weighted spending held by its top 10% of records |
| Inpatient share | RQ1 share of spending in inpatient care |
| Medicine share | RQ2 share of spending on medicines |
| Catastrophic link | Share of persons with this main illness who live in a `che10` household |

**Pre-specified classification**, applied to the point estimates, with the confidence intervals reported beside it:

- **Shock**: inpatient share of spending ≥ 50%.
- **Drain**: medicine share ≥ 70% and outpatient plus self-medication share ≥ 80%.
- **Mixed**: neither, or both.

Concentration is not in the rule. Health costs are skewed, and a 50% concentration line would not separate illnesses. Concentration stays as the vertical axis of Figure 5. The primary thresholds above are fixed before any RQ5 output is seen. A sensitivity evaluates all 27 combinations of inpatient share at 40, 50 and 60 percent, medicine share at 60, 70 and 80 percent, and outside-inpatient share at 70, 80 and 90 percent. For each illness the supplement records the share of those 27 in which the point estimate is shock, drain or mixed. The primary label does not change. A within-stratum bootstrap of 1,000 replicates recomputes the three primary shares and the class, and the supplement records the share of replicates in each class. That frequency is not a confidence interval. Part E of the validation suite still checks the three primary cut-offs. On the real data, describe any illness whose interval crosses a cut-off as “near the shock threshold or near the drain threshold, as Part E reports”, not by a firm label. Part E writes that phrase to `val_e_rq5_wording.csv`.

Catastrophic overshoot for household h is the amount by which the health share exceeds 10 percent, and zero when the share does not. Mean positive overshoot is the design-weighted mean of that amount among households above the line. The same pair is computed at 25 percent. These are secondary outcomes for RQ4, RQ5 and RQ6. `che10` remains the headline. The definitions follow Wagstaff and van Doorslaer (2003) and O'Donnell, van Doorslaer, Wagstaff and Lindelow (2008). They have not been estimated.

**RQ5b. Coping.** Households, design-based. Markers from Section 9 Part B over the last year:

| Marker | Source |
| --- | --- |
| Withdrew savings for consumption | line 954, `c02` > 0 |
| Sold gold, silver or jewellery | line 956, `c02` > 0 |
| Borrowed for household expenditure | line 964 has `c02` > 0, and line 967 has `c02` = 1 |
| Any of the three | |
| Food-insecurity marker (secondary) | FIES `q4`–`q8` in `sec_05m4_fies.dta`, any yes (1): skipped a meal, ate less, ran out, hungry, a whole day without eating. A raw marker, not the official FIES prevalence |

Checked on `sec_9b.dta` before any coping rate was computed. The file is one row per household per line: `code` is the line and `c02` is the value. Codes 954, 956, 964 and 967 are lines, not columns. There is no second row for the same household and line. On 954, 956 and 964, `c02` is a rupee amount. On 967, `c02` is 1 (household expenditure) or 2 (others) when it is filled. The value labels on `c02` describe line 967 only. They must not be used to recode the amount lines. A blank line is not a positive marker.

Household illness assignment: the dominant illness is the main illness on the household's largest Section 3D bill. The primary reference is households whose largest bill was for flu or fever, the most common low-cost acute illness. Households with no Section 3D row, 307 of 30,123, are a secondary comparison only. They reported no illness in the year, so they are a small and unusual baseline.

For each dominant illness: the prevalence of each coping marker; the difference from flu or fever households, raw and adjusted for the household head's age band, household size, quintile, province and region, by logistic regression with design-based standard errors; the same difference from the 307 households with no Section 3D row; and the same among `che10` households only. The reported contrast is a difference in adjusted probabilities. An odds ratio is shown only next to that difference. A contrast is suppressed when the marker has fewer than 10 positive households in the illness group or in the reference, when the effective sample size is below 30, or when the fit separates or does not converge. A second adjustment drops the quintile and keeps age band, household size, province and region. Neither adjustment is an effect of the illness. The second set asks whether the contrast depends on a socioeconomic measure that hardship in the same year could have changed.

The primary dominant illness remains the illness on the household's largest single bill. A sensitivity sums spending by illness inside the household and assigns the illness with the largest sum. The supplement records how many households change label, and the coping contrasts under that assignment. Copied bills can change which record is largest; this sensitivity is reported beside versions 10a, 10b and 10c.

**Language.** "Households whose largest bill was for stroke more often borrowed." Coping is household-level and is not attributed to the illness. The comparison is an association.

Script: `rq5_illness_profiles.py`. Written and tested on synthetic data. Not run on the real files. No real RQ5 output has been computed or seen.

### RQ6. What to cover next

**Question.** If one benefit were added, which would move the most households out of catastrophic spending per rupee of household spending removed, and who would gain? The cost is what households now pay for the covered items. It is not a payment by the state.

**Method.** Static microsimulation on the household file. For each scenario, remove the covered spending from the household's Section 3D total, keep the consumption denominator fixed, and recompute `che10`, `che25` and `che10_out`. No behavioural response is modelled. The results are first-round effects.

| Code | Benefit | Removed spending |
| --- | --- | --- |
| S1 | Chronic outpatient medicines | `c_medicine` on outpatient and self-medication rows for the five focal illnesses |
| S2 | All outpatient medicines | `c_medicine` on all outpatient and self-medication rows |
| S3 | Diagnostics | `c_diagnostics` on all illness rows |
| S4 | Free public inpatient care | all components on public-provider inpatient rows |
| S5 | Inpatient care at any provider (reach of the current design) | all components on all inpatient rows |
| S6 | Transport for inpatient care | `c_transport` on inpatient rows |
| S7 | S1 targeted to the highest 20% of households by the out-of-fold Tier A gradient-boosting prediction for `che10` | as S1, those households only |
| S8 | S1 targeted to the poorest 20% by the proxy means test | as S1, those households only |

Outputs per scenario, with design-based confidence intervals:

- annual public cost, the weighted total of removed spending, in Rs billion;
- households moved out of `che10` and `che25`, weighted counts and percentage points;
- cost per household moved out of `che10`;
- share of the benefit, in rupees, reaching quintiles 1–2 of non-health consumption;
- the same under the copied-bill rule, sensitivities 10a, 10b and 10c.

S7 and S8 compare risk targeting with poverty targeting on the same benefit. They turn the RQ4 curves into rupees and households. In both, 20% is a weighted share of households. The S7 score is the out-of-fold predicted probability of `che10` from the Tier A gradient-boosting model, and from no other model. S7 is run after RQ4, because it uses that score. S8 ranks households by the same cross-fitted proxy means test used on the RQ4 curves, poorest first.

S1–S8 at full removal stay the primary table. Four secondary comparisons are specified and have not been run. None of them is a government budget, and none of them is an effect of introducing a programme.

- Partial coverage. For S1–S6, recompute the outcomes at reimbursement shares 0.25, 0.50, 0.75 and 1. The removed amount is the share times eligible spending. Full removal is the primary point on that curve.
- A common removed-spending budget. Let C_s be the full-removal cost of scenario s. The two budgets are C_S6 and C_S1. Under budget B, scenario s removes the fraction min(1, B / C_s) of its own eligible spending. The table reports the rupees actually removed and the part of B that eligible spending cannot absorb. If C_s is below B, the fraction stays 1. That scenario has run out of eligible spending. It is not an equal-spend comparison, and it is labelled as such. The unused budget is not filled with a different benefit. In the primary paired bootstrap, B is the full-sample cost and stays fixed in every replicate. A sensitivity recomputes C_S1 and C_S6 inside each replicate and rebuilds B from those draws. The fixed version is the uncertainty in who is protected at a stated budget. The recalculated version is the uncertainty in the budget as well. The question is still which rule removes more households from `che10` when the rupees removed are aligned. It is not a comparison of what the state would pay.
- Benefit-responsive targeting, secondary to S7 and S8. The label is 1 when the household is above `che10` at baseline and at or below `che10` after full S1. The score is the out-of-fold probability of that label from Tier A only, using the same gradient boosting and the same outer folds as RQ4. Enrolment of the top 20 percent by that score is compared with S7 and S8. The label is a property of the static simulation. It is not an observed programme effect. Evaluating it in-sample would reuse each household's own spending, so the comparison uses out-of-fold scores only.
- Paired differences on the same within-stratum replicates: S7 against S8, S1 against S2, and the common-budget medicine scenario against the common-budget inpatient scenario. Report the interval for the difference and the share of replicates in which one exceeds the other. The S7 against S8 contrast that includes uncertainty in the scores uses the 200 refit replicates from RQ4. The other paired contrasts use 1,000 replicates of the static simulation.

Every scenario, primary and secondary, also reports the reduction in overshoot, the mean positive overshoot among households still above the line, the median saving among households with any spending removed, and the 90th percentile of that saving. Households moved across the 10 percent and 25 percent lines stay in the table. A household that falls from a very high share to a share that is still above 10 percent counts in the overshoot reduction and does not count as moved out of `che10`.

**Limits stated in the paper.** First-round effect only. No change in use when care becomes free. The cost is what households now pay, not what the state would pay providers. Section 3D holds one main illness per person, so spending on other illnesses is outside the simulation. Section 6 cannot replace Section 3D inside a scenario, because Section 6 has no illness line on which to remove a named benefit.

Script: `rq6_benefit_simulation.py`. Written and tested on synthetic data. Not run on the real files. No real RQ6 output has been computed or seen.

**Write-up order.** Methods, then Results in the order RQ1, RQ2, RQ3, RQ5, RQ4, RQ6, then the Introduction, then the Discussion. Choose a journal that takes long policy papers, and check its current word limit before drafting.

---

## 8. Sensitivity analyses (pre-specified)

1. Scaled singleton variance.
2. Drop the three `id_conflict` rows.
3. Drop `sens_plausible == 0` rows (24 sex-impossible, 33 age-inspection).
4. Drop the 383 inpatient rows at a pharmacy, shop or lady health worker (15 with a facility charge, 125 medicines only, 243 other rows of which 237 have a doctor fee and no facility charge).
5. Six provider groups instead of public/private.
6. Upper-tail check: repeat RQ3 with spending capped at the weighted 99.5th percentile; the primary analysis keeps all values.
7. Nuisance-model checks for the decomposition, all on the first seed and the primary clipping. None replaces gradient boosting. 7a is a logistic propensity and the gamma outcome. 7b is a two-part model: logistic for a positive component, gamma-log for the amount when it is positive, reported as a difference in the probability, a difference in the positive amount, and their product. 7c is a random forest for the propensity and for each component. 7d is an L2 logistic propensity and an L2 Poisson model for each component. Deep learning is not added.
8. RQ4 with the Section 6 health-item numerator.
9. RQ3 with quintiles of total consumption minus the household Section 3D total, beside the primary non-health quintile.
10. Copied bills, applied to RQ1–RQ6. The primary analysis keeps every row. A copied group is three or more people in one household with the same illness, the same provider code, the same care type, and the same amount on every component. Each version keeps the oldest member of a group and drops the other rows. If two ages tie, or age is missing, it keeps the lowest person id. Household totals and the Tier B chronic-illness features are rebuilt from the rows that remain. None of the three versions has been run.

    - 10a. Flu or fever, outpatient or self-medication, at Rs 10,000 or less, is left unchanged. The Rs 10,000 line was set before any outcome under this rule was seen.
    - 10b. Every copied group is reduced to one row, flu included. If RQ1–RQ6 agree under 10a and 10b, the cut-off does not matter and the paper says so.
    - 10c. The 10a rule, plus each pair that is a non-flu inpatient bill at a private hospital (provider code 1) with no admission, room or surgery charge. There are 238 such pairs (476 rows, 236 households, 200 primary sampling units). Other pairs stay, including couples who may have been treated together. The count is in the decision log of 21 October 2026.
    - 10d. Equal allocation of every group collapsed under 10b. Flu groups are included. No flu exemption applies. The pairs added under 10c are not divided. Each component and the total are divided by the group size, and every row is kept. For each component, the household sum under 10d equals the household sum under 10b. A difference in those sums is a coding error. A difference in the number of people, in the person-level covariates, or in which bill is the largest single record, is the sensitivity. This is an allocation assumption. It is not a reconstruction of what each person spent.

11. The ten-partition decomposition, the clipping grid, the overlap flag, and the overlap-weighted contrast for a flagged cell. Section 14.
12. The 27 classification combinations, the bootstrap class frequencies, and the summed-bill definition of the dominant illness.
13. Overshoot and mean positive overshoot at 10 and 25 percent, beside `che10` and `che25`.
14. Partial reimbursement, the two common removed-spending budgets, the benefit-responsive score, and the paired scenario ranks.
15. Design-weighted agreement of the Section 3D household total and the Section 6 health items: the log ratio where both are positive, whether the two numerators put the same household over 10 percent and over 25 percent, a design-weighted kappa, and disagreement by province and by quintile. This does not re-run RQ6 on Section 6.

A short note to the PBS data desk, with the copy rule and these counts, is drafted in `02_work/note_to_pbs_copied_bills.md`. It has not been sent. Sending it is a gate in Section 14. The real-data copy sensitivities wait until it has been sent. A reply is not required before that run, because the reply is not ours to schedule. A reply, or a dated note that none arrived, is added to the Methods paragraph. The note asks whether spending was recorded for the person or for the household, whether a shared bill was written on each member on purpose, and whether Section 3D has a known editing rule for repeated amounts.

The fully itemised-only analysis is dropped (113,042 of 113,065 records are fully itemised).

---

## 9. Validation against PBS

- Household, PSU and province counts: reproduced.
- Quintiles: closest construction misses Table 2 by up to 1.8%; reported, not claimed as PBS.
- Health spending: the weight-weighted COICOP 06 share of total consumption is 3.36%, against the PBS figure of 3.34%. The weight-weighted Section 3D share is 3.50%. Where both are positive, the median ratio of the health items to the Section 3D household total is 1.0, the sums differ by about 5% (items / Section 3D = 0.95), and the household correlation is 0.54. The aggregate comparison does not show Section 3D falling short of the consumption-module health total. The household-level comparison is only moderate, so the two are not treated as the same measurement. Sensitivity 15 asks whether they flag the same households. It has not been run. It does not replace Section 3D inside RQ6.

---

## 10. Outputs

The main paper has six figures and four tables. If space is short, Table 1 and Figure 1 can move to the supplement. Figures 2–6 and Tables 2–4 stay in the main text.

| Output | Name | What it shows | Made by |
| --- | --- | --- | --- |
| Figure 1 | Sample flow | 113,077 records to 113,065 linked to 95,327 in the primary sample, plus the households | Pre-model log |
| Table 1 | Who is in the sample | Age, sex, province, urban/rural, quintile, illness, provider, care type | Descriptives |
| Figure 2 | Where the money goes | For each focal illness, the share of spending that is inpatient, outpatient and self-medication | `rq12_descriptives.py` |
| Figure 3 | What the money buys | Stacked bars by illness, public against private: medicines, fees, tests, transport | `rq12_descriptives.py` |
| Table 2 | Private vs public gap | Eight pre-specified cells: raw gap, GLM gap, AIPW gap with 95% CI, robustness value. Stroke and liver/kidney inpatient also show the copied-bill estimate (10a) | `rq3_glm.R`, `rq3_dml_gap.py` |
| Figure 4 | The gap split into items | The adjusted private–public gap in each cell, split into items | `rq3_dml_gap.py` |
| Figure 5 | Illness map | Burden against concentration. Point size is the catastrophic link. Colour is shock, drain or mixed. An illness whose interval straddles a cut-off is labelled near the shock threshold or near the drain threshold, as Part E reports | `rq5_illness_profiles.py` (written; synthetic test only) |
| Table 3 | How households cope | Borrowing, selling gold and using savings, by dominant illness, against households whose largest bill was flu or fever. The 307 households with no Section 3D row are a secondary comparison | `rq5_illness_profiles.py` (written; synthetic test only) |
| Figure 6 | Who protection misses | Targeting curves for `che10`: share reached against share enrolled. Poverty test, Tier A, Tier B, and the hospitalised point | `rq4_targeting.py` |
| Table 4 | What to cover next | S1–S8: annual cost, households protected, cost per household, share to the poorest 40% | `rq6_benefit_simulation.py` (written; synthetic test only) |

Supplement, required and not in the main text:

| Item | Content |
| --- | --- |
| S1 | All 29 illnesses: records, mean, median and component shares |
| S2 | All 15 provider codes |
| S3 | Self-medication results for hypertension, diabetes and acute illness |
| S4 | Model checks: Park, link, Pearson and Hosmer–Lemeshow tests, and the comparison of model families |
| S5 | AIPW checks: covariate balance plot, overlap plots, effective sample sizes |
| S6 | ML evaluation: AUC, PR-AUC, calibration plot, leave-one-province-out results, feature importance |
| S7 | Design effects and reliability flags for every estimate |
| S8 | All sensitivity runs (1 through 15) next to the primary results, including 10b, 10c and 10d beside the 10a column in Table 2 |
| S9 | Data quality: the copied-bill scan, inpatient-outlet rows, the plausibility flags, the quintile agreement with PBS, and the Section 3D against Section 6 agreement |
| S10 | Decomposition: ten partitions, clipping grid, overlap, nuisance-model checks, covariate benchmark, rupee gaps, and shares only where the net gap is at least two standard errors from zero |
| S11 | Targeting: the operational metrics, recalibration, subgroup calibration and exclusion errors, and the refit contrast against the proxy means test |
| S12 | Illness classes under the 27 combinations, bootstrap class frequencies, overshoot, and the summed-bill dominant illness |
| S13 | Partial reimbursement, the two common budgets, the benefit-responsive score, and the paired scenario ranks |
| S14 | Monte Carlo coverage for the gamma model and the decomposition, under the conditions in Section 14. These are not estimates for Pakistan |

The decision log's earlier "Table 3" for the stroke and liver/kidney gap is Table 2 here. Coping is Table 3. The PBS consumption table cited in Section 5 is a different table. The `che10_out` curve is reported with Figure 6 in the supplement if the main figure shows `che10` only.

---

## 11. Code map

```text
01_code/python/
  oope_config.py            paths, variable names, focal cells, thresholds
  svy.py                    design-based estimation (all PSUs, centred or scaled singletons)
  run_premodel.py           pre-model pipeline (done)
  rq12_descriptives.py      RQ1 and RQ2
  rq3_glm.R                 RQ3 gamma model (run; agrees with the Python twin)
  rq3_glm_check.py          Python twin of the gamma model
  rq3_dml_gap.py            RQ3 item decomposition (not run on the real files)
  rq4_targeting.py          RQ4
  copy_rule.py              versions 10a, 10b, 10c, and equal allocation 10d
  aipw_aggregate.py         averaged partition scores, shares, overlap flag
  bootstrap_folds.py        fold labels that stay with the original sampling unit
  policy_budget.py          reimbursement share, unused budget, paired ranks
  illness_rules.py          27-class grid, class frequencies, overshoot
  household.py              household file for RQ5 and RQ6
  rq5_illness_profiles.py   RQ5 (synthetic test only; accepts --copy 10d)
  rq6_benefit_simulation.py RQ6 (synthetic test only)
  validate_eval.py          checks; full stage waits until registration
01_code/stata/
  00_master.do through 09_quintile_check.do
  Same pre-model steps. Not executed, because Stata is not installed.
01_code/tests/
  make_synthetic.py         synthetic files with the real variable names
  test_invariants.py        additivity, overlap, folds, 10d, budgets, classes
  monte_carlo.py            repeated-sample AIPW checks, not estimates for Pakistan
```

The scripts read `HIES_OOPE_2024_25` unless `HIES_ROOT` is set. `validate_eval.py` with no arguments runs only the gamma-model checks. The constants are in `oope_config.py`. The rules for averaged scores, the overlap flag, the refit folds, version 10d, the budget arithmetic, the class grid and overshoot are implemented and have passed the synthetic checks in `test_invariants.py`. The research-question scripts do not yet loop over the ten partitions, the nuisance-model alternatives, the recalibration, or the 200 refits. `rq12_descriptives.py`, `rq3_dml_gap.py`, `rq4_targeting.py`, `rq5_illness_profiles.py` and `rq6_benefit_simulation.py` exit unless `HIES_UNLOCK_REAL=1`. That flag is not set.

The gates in Section 14 come first. After those gates, the order is `rq12_descriptives.py`, `rq3_dml_gap.py`, `rq4_targeting.py`, then `rq5_illness_profiles.py` (primary, then `--copy 10a`, `--copy 10b`, `--copy 10c` and `--copy 10d`), then `rq6_benefit_simulation.py` (after RQ4, because S7 uses the out-of-fold Tier A gradient-boosting prediction for `che10`; RQ6 runs primary, 10a, 10b, 10c and 10d, then the secondary budget comparisons), then `validate_eval.py --stage all --confirm-registered`. Tables go to `04_tables`, figures to `05_figures`, logs to `06_logs`. The machine that runs that sequence writes `01_code/environment.txt` with the Python version, the R version, and the package versions. Seeds stay in `oope_config.py`.

Stage `all` of the validation suite also checks, once those outputs exist: for RQ5a, the design effect and relative standard error of each profile metric, which illnesses have a 95% interval that straddles a classification cut-off (those are described as near the shock threshold or near the drain threshold, as Part E reports, not given a firm label), and the share of the 27 threshold combinations in each class; for RQ5b, design-based standard errors, separation and convergence, and the adjusted model's out-of-fold AUC and calibration slope as a fit check; for RQ6, that the S5 cost equals the RQ1 inpatient total over the same households (those with positive total consumption), that S1 is no larger than S2 and that S7 and S8 are no larger than S1, that a 10d household total matches the 10b household total for the same groups, and confidence intervals on the households protected.

Names marked for checking in `oope_config.py` were compared with the Stata files on 20 October 2026. Housing, water, education and employment columns exist. Education and employment person ids match roster `s3dq03` (one education row does not). Housing and water are one row per household.

---

## 12. Checklist

| Item | Status |
| --- | --- |
| Linkage, codes, reconciliation, skip logic, plausibility flags | Done (log) |
| Stratum, singletons, all-PSU design | Done. R and NumPy standard errors agree. The 8 empty PSUs stay in the design. |
| Consumption source and quintiles | Done. Part-total lines kept. COICOP 06 items are 3.36% of total consumption, against the PBS 3.34%, so the non-health subtraction uses those items unscaled. |
| Variable names for housing, water, education, employment | Done against the `.dta` files. Schooling uses an ordered rank. |
| Focal illnesses and RQ3 cells | Frozen |
| Formal literature search (six lines, Section 2, including (e) and (f)) | Pending |
| Primary sources for Sehat Sahulat facts | Pending |
| RQ5 classification thresholds and coping markers | Primary cut-offs fixed before any RQ5 output. Shock is inpatient share ≥ 50%. Drain is medicines ≥ 70% and outside inpatient care ≥ 80%. The 27 combinations, the class bootstrap, overshoot, and the summed-bill dominant illness were specified on 13 December 2026 and have not been run. Concentration is the Figure 5 axis only. The coping reference is flu or fever. An illness whose 95% interval straddles a cut-off is described as near the shock threshold or near the drain threshold, as Part E reports, not by a firm label |
| Section 9B names for codes 954, 956, 964, 967 | Done. All four are lines in `code`. `c02` is the rupee amount on 954, 956 and 964, and 1 or 2 on line 967. The `c02` labels belong to line 967 only |
| FIES items for the secondary marker | `q4`–`q8` in `sec_05m4_fies.dta`, yes = 1 (data report). Not the official FIES rate |
| RQ6 scenarios S1–S8 | Fixed in version 3, before any RQ6 output. Partial reimbursement, the two common budgets, the benefit-responsive score and the paired ranks were specified on 13 December 2026 and have not been run. S1–S8 at full removal stay the primary table |
| `copy_rule.py`, `household.py`, `rq5_illness_profiles.py`, `rq6_benefit_simulation.py` | Written and tested on synthetic data. Not run on the real files |
| SAP registration (OSF) with this plan and the log | Pending, after the search and the Sehat Sahulat sources |
| RQ1–RQ4 code | Written and tested on synthetic data. On the real files, only the NumPy gamma GLM has been run. RQ1, RQ2, the AIPW decomposition, RQ4, and the sensitivity runs have not been run and have not been seen. |
| RQ3 GLM in R | Run after the NumPy results had already been seen. Same design and the same Park test. Cell differences agree with the NumPy file to at most Rs 0.10. The three-way Wald test, F = 3.190 on 4 and 1,995 df, p = 0.0127, was seen before registration and is not headlined. |
| RQ3 GLM NumPy twin | Run on the real files on 20–21 October 2026, before registration. Design is 2,153 PSUs, 158 strata, 9 singletons, 1,995 degrees of freedom. Park λ = 2.10 (CI 2.02 to 2.17), which settles gamma. The ten cell differences were seen. Cells and covariates stay frozen. |
| Section 3D vs Section 6 health benchmark | Done. COICOP 06 items are 3.36% of total consumption, against the PBS figure of 3.34%. The Section 3D household total is 3.50%. The household correlation of the two health measures is 0.54. |

The gamma-model outputs were seen before the analysis plan was registered: the ten cell differences, the Park test, the three-way Wald test, and the Part B diagnostic battery (link, Pearson, Hosmer–Lemeshow, family comparison, and PSU influence). Registration has to say so, and it has to include Section 14. RQ1, RQ2, the AIPW decomposition, RQ4, RQ5, RQ6, the sensitivity runs, and `validate_eval.py --stage all` stay locked until the Section 14 gates are done. No RQ5 or RQ6 outcome has been computed or seen. No decomposition, targeting curve, overshoot, or scenario cost has been computed or seen.

---

## 13. Language rules

Use: "associated with", "differed by", "adjusted difference", "survey-reported main illness", "people whose main provider was private", "features that improved prediction", "households whose largest bill was for [illness] more often borrowed", "first-round effect", "near the shock threshold or near the drain threshold, as Part E reports" for any illness whose 95% interval straddles a classification cut-off.

Avoid: "caused", "effect of private care", "diagnosed hypertension", "hypertension prevalence" from Section 3D, "drivers" for importance results, "first" before the search is finished, "the illness caused the household to borrow", "households would use more care", "the state would pay this amount", "the programme caused the household to cross the line", "independent samples" for the ten cross-fit repetitions, "percent of the net gap" when that gap is within two standard errors of zero.

The eight pre-specified gamma cells are the primary family for the total gap. Intervals are the headline. A Holm adjustment across those eight intervals is reported in the supplement and is not the sentence in the text. The three named RQ6 contrasts are the family for the scenario ranks. Other scenario pairs are descriptive. Illness class labels are not a family of tests.

---

## 14. What has to be finished before the real-data run

Specified on 13 December 2026. The methodological scope is frozen. No further research question, estimator, model family, primary outcome, classification rule, reimbursement scenario, or covariate is added. The five gates below have not been done. The acceptance checks in `01_code/tests/test_invariants.py` have passed, including a comparison of a synthetic mean and its standard error with R `survey` 4.2-1. No real-data research question has been run for this section. Synthetic coding does not wait for the literature search or the PBS note. The real-data scripts do. A change to an estimator, a threshold, a seed or a reporting rule after registration is written down as an amendment before the corresponding real-data result is looked at.

No new research question is added. The primary estimators stay the gamma-log model for the total gap, gradient boosting for the decomposition, the fixed-hyperparameter targeting models, the 50/70/80 classification, and scenarios S1–S8 at full removal.

### Gates

The locked scripts stay locked until all five of the following are done.

1. The six literature-search lines, and the screening of the two Pakistani papers already identified (PubMed 42689029 and PMC11833703).
2. The Sehat Sahulat primary sources, including the PHIMC circular. A news report is not that circular.
3. OSF registration of this plan, including this section, with an explicit statement that the gamma-model outputs of 20–21 October 2026 were seen before registration.
4. The note in `02_work/note_to_pbs_copied_bills.md` is sent. A reply is recorded if one comes. The run does not wait for the reply.
5. A reproducibility check that does not estimate a locked question: re-run the pre-model pipeline and the gamma model and match the logged file counts and the logged cell gaps; check `svy.py` against R on the synthetic file for a weighted mean, a weighted ratio, a domain mean, a singleton stratum, a difference of means, a nonlinear function of a mean, a mean of influence scores, and a ratio of two scenario totals. A mismatch stops the real-data run.

### Monte Carlo

The single synthetic experiment already run, in which eight intervals covered a planted gap once, is a smoke test. It does not establish coverage. `01_code/tests/monte_carlo.py` repeats a survey-weighted AIPW on simulated files. The planted truth is the design-weighted mean of the record-level difference between the two potential outcomes. M10 builds a contaminated file from copied bills and does not treat that file as the clean experiment. On the contaminated file the check is that version 10d and version 10b have the same household component totals. The conditions are a correct model (M1), a wrong propensity (M2), a wrong outcome (M3), both wrong (M4), poor overlap (M5), unmeasured severity (M6), many zeros and a heavy tail (M7), a small treated group (M8), unequal weights with sampling-unit dependence (M9), and copied bills (M10). Each reports bias, root-mean-square error, the empirical standard deviation, the mean estimated standard error, coverage, failures and runtime. Coverage near 95 percent is the target only for M1 and M9. The registered sizes are 200 replicates for those two and 80 for the stress conditions. The Monte Carlo standard error of a coverage rate p from R replicates is the square root of p(1 − p) / R. At a true rate of 95 percent that standard error is 2.44 percentage points at 80 replicates and 1.54 at 200. The short check reports both the observed standard error and this reference value. Failure under both nuisance models wrong, and under an omitted severity factor, stays in the report. Those failures are properties of the estimator. They are not software defects. A shorter run is a check, and the log says so. The output is not an estimate for Pakistan. The Monte Carlo uses a linear outcome and a logistic propensity. It is not the gradient-boosting decomposition.

Before `HIES_UNLOCK_REAL` is set, `test_invariants.py` has to pass. It checks component additivity, additivity of the influence scores, invariance of the average to partition order, bootstrap leakage, the Rao–Wu draw of n − 1 units and the rule that the scale factors add to n, the 10d household reconciliation including flu groups, full and zero reimbursement, monotonicity of catastrophic status as the share rises, the budget cap, nesting of S1 inside S2, reconciliation of the benefit distribution with the total removed, agreement of Python with R on a synthetic design, the lock on the five real-data scripts, and reproduction of the fold map from the same seed. That file passed on 13 December 2026 after the draw size was corrected. The Python–R comparison checks a Taylor standard error. It does not by itself check the replicate weights. The weight checks are in the same file.

### What is not adopted

Further machine-learning algorithms are not added to the primary analysis. The random forest appears only as sensitivity 7c. Deep learning is not used. The folder layout already fixed in December 2026 is the research package. It is not split into a new source tree. Snakemake and Docker are not added. The run writes `01_code/environment.txt` and `06_logs/run_manifest.json`. The manifest holds hashes of the scripts and of the configuration, the seeds, the time, and hashes of the outputs. Hashes of the raw survey files are added on the real-data run, not on a synthetic check.

---

## References

- Ambade M, Sarwal R, Mor N, Kim R, Subramanian SV. JAMA Netw Open. 2022;5(5):e2210040.
- Bashir S, Kishwar S, Nasir M, Ali S. Int J Public Health. 2024;69:1607313.
- Bibi M, et al. Availability, prices and affordability of essential medicines in Balochistan. Int J Public Health. 2022;67:1604375.
- Chernozhukov V, Cinelli C, Newey W, Sharma A, Syrgkanis V. Long story short: omitted variable bias in causal machine learning. NBER Working Paper 30302; 2022.
- Chernozhukov V, Chetverikov D, Demirer M, Duflo E, Hansen C, Newey W, Robins J. Double/debiased machine learning for treatment and structural parameters. Econom J. 2018;21(1):C1–C68. The reported gaps average the partition scores. The median of the totals is a robustness figure, not the point the interval is built for.
- Cinelli C, Hazlett C. Making sense of sensitivity: extending omitted variable bias. J R Stat Soc B. 2020;82(1):39–67.
- Li F, Morgan KL, Zaslavsky AM. Balancing covariates via propensity score weighting. J Am Stat Assoc. 2018;113(521):390–400. The overlap-weighted contrast uses this weighting and is not the primary gap.
- O'Donnell O, van Doorslaer E, Wagstaff A, Lindelow M. Analyzing Health Equity Using Household Survey Data. Washington, DC: World Bank; 2008.
- Wagstaff A, van Doorslaer E. Catastrophe and impoverishment in paying for health care: with applications to Vietnam 1993–1998. Health Econ. 2003;12(11):921–934.
- Datta BK, Husain MJ, Asma S. Int J Equity Health. 2019;18:9.
- Haakenstad A, et al. BMC Med. 2019;17:36.
- Khalid F, et al. BMC Health Serv Res. 2021;21:178; correction 2021.
- Manning WG, Mullahy J. J Health Econ. 2001;20(4):461–494.
- Naz L, Sriram S. BMC Public Health. 2024;24:801.
- Shah SS, Alam A, Asghar J. Front Reprod Health. 2026;8. doi:10.3389/frph.2026.1976275.
- Kastor A, Mohanty SK. PLoS One. 2018;13(5):e0196106.
- Ram H. Public and private divide in health care spending in India: what factors explains the gap? MPRA Paper 109768. 2019.
- Zubair M, Naz L, Sriram S. BMC Health Serv Res. 2024;24:837.
- Pakistan Bureau of Statistics. HIES 2024–25 Final Report, Manual of Instructions, questionnaires.
- Ministry of National Health Services, Regulations and Coordination. Pakistan 2022: Status of Health Financing. July 2022.
- Press Information Department. Press Release No. 28. 6 February 2019.
- Punjab Health Initiative Management Company. Sehat Sahulat Programme, programme page.
- SDPI and GIZ. Sehat Sahulat Programme evaluation. 2025.
- Durr-e-Nayab, Farooq S, Kunwal N. Pakistan Development Review. 2024;63(2):247–288.
- The Express Tribune. 30 June 2025. News report of a PHIMC circular. Replace with the circular when it is obtained.
