# Analysis decision log

Project: HIES 2024–25 disease × provider × care-pathway OOPE.

Working rule from the implementation plan: the headline GLM is not interpreted until the pre-model checklist is complete. This log records what was run on 20 October 2026 and what is still blocked.

## Run status

Stata is not installed on this machine. Steps 1–8 of the plan were run in Python (`01_code/python/run_premodel.py`) against copies of the official Stata files. `00_raw/` was not edited.

The master analysis file is `03_derived/master_health.dta` (113,065 records linked to a roster person, the balance sheet, and the interview record).

---

Date: 2026-10-20

Decision: Keep survey quarter on the person file.

Reason: The draft roster script dropped `quater`, but the planned GLM adjusts for quarter. The field is spelled `quater` in the roster and was renamed to `quarter`.

Evidence: `plist_roster.dta` contains `quater`. `section_info.dta` does not contain a quarter field.

Was this decision made before or after model results were viewed? Before. No model has been run.

Effect on primary analysis: Quarter is available for a later model.

Effect on sensitivity analysis: None.

---

Date: 2026-10-20

Decision: Do not set the survey design, and do not report design-based confidence intervals. Superseded by 20 October 2026, centred singleton variance. The design is set: centred singletons are the primary variance, and scaled singletons are a sensitivity.

Reason: `prcode` is the PSU and `weight` is the sampling weight. No file in this release contains a stratum variable, and the instruction manual text does not name one. The plan forbids publishing national inference from unweighted statistics and forbids an `svyset` until the stratum is verified from PBS documentation.

Evidence: `weight.dta` has 2,153 PSUs. The roster weight matches `weight.dta` for all 2,153 PSUs. A search of the 182-page manual found no occurrence of “stratum” or “strata”.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Weighted point estimates may be computed later and labelled provisional. They are not final survey inference. Superseded the same day for the stratum variable: `pbs_stratum` is accepted. Design-based confidence intervals remain unpublished until a singleton-stratum rule is chosen. Superseded by 20 October 2026, centred singleton variance: that rule is centred singletons, with scaled singletons as a sensitivity.

Effect on sensitivity analysis: Alternative stratum definitions, including province × urban/rural, stay unused until PBS confirms the design.

---

Date: 2026-10-20

Decision: Link health rows to the roster on `hhcode` and `s3dq03`. Do not relink the failures through `memno`.

Reason: The plan names `s3dq03` as the person id. Twelve of 113,077 health rows do not match a roster person on that key. Four of those twelve would match if `memno` were used instead. Two have a blank `s3dq03`. The other mismatches are disagreements between `memno` and `s3dq03`. Geography on the rows kept in the master agrees exactly on processing code, province, and urban/rural.

Evidence: `02_work/unmatched_health_roster.dta`. Seven health rows in the whole file have `memno` different from `s3dq03`.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: The master file keeps matched rows only. The failures stay in the audit file. Corrected later the same day: three further rows matched a roster id but named a different member. Those three are in the audit file and are not in the master. Superseded by 20 October 2026, member-number conflicts kept on `s3dq03`. The three conflict rows stay in the master. They are flagged, and dropping them is a sensitivity.

Effect on sensitivity analysis: A later check can repeat the link using `memno` where `s3dq03` is blank or inconsistent.

---

Date: 2026-10-20

Decision: Treat each Section 3D row as one person–illness–provider–pathway record, and record that this extract is almost never more than one illness per person.

Reason: The questionnaire allows repeated illness lines for the same person. In this release, `ino` equals 1 on 113,039 of 113,077 rows. The 38 rows with `ino` = 2 do not have a paired `ino` = 1 for the same household member. The primary sample is 95,327 records and 95,326 people. The extra record is a flu outpatient row whose member number names a different person; the sex-specific check below keeps it on `s3dq03`. One other person has an unrelated visit and a flu outpatient visit. Only the flu visit is in the primary sample.

Evidence: Counts from `sec_3d_outofpockethealthexp.dta` and `03_derived/master_health.dta`.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Disease comparisons are comparisons across people, not across several illnesses of the same person. The three-way structure is still the row structure. It is not a within-person multi-episode file.

Effect on sensitivity analysis: None until PBS confirms whether additional episodes were dropped from the public file.

---

Date: 2026-10-20

Decision: Use the stated total (`oope_total`) as the total outcome. Keep a positive gap between that total and the sum of the eleven components as its own category. Do not rescale shares to 100 percent.

Reason: This is the plan’s rule. On the master file, 113,042 of 113,065 records have components that add to the stated total within Rs 0.50. None have components that exceed the total. Twenty-three records have a positive unallocated amount, from Rs 90,000 to Rs 542,250. Several of the twenty-three are about ten times the component sum, which is consistent with a zero entered in the wrong place, but that is not corrected here. Forty-four records had one blank component. On every one of them, the filled components already equal the stated total, so the blank is read as zero.

Evidence: `02_work/component_inconsistencies.dta` has 0 rows, because the “components exceed total” flag is empty. The 23 positive gaps are identified by `has_unallocated == 1` in the master file.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Totals use `s3dq19`. Composition tables will show unallocated separately.

Effect on sensitivity analysis: One prespecified check will restrict to the 113,042 fully itemized records. A second check can inspect the 23 large gaps. Neither check changes the primary file. Superseded by 20 October 2026, after the four remaining checks. The fully itemised restriction is dropped.

---

Date: 2026-10-20

Decision: Define the primary sample as inpatient or outpatient with a non-missing illness code. Keep self-medication as a separate sample. Leave visits unrelated to illness out of disease analyses.

Reason: Required by the plan. Codes were checked against the male questionnaire: care type is 1–4, provider is 1–15, illness is 1–29, and every non-missing value falls in those ranges. Provider codes 1–6 are private and 7–15 are public.

Evidence: Primary sample 95,327 records and 95,326 people. Self-medication sample is the `care_path == 4` rows with an illness. Unrelated-to-illness rows in the master: 3,807. The raw file has 3,808.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Disease tables use the primary sample only.

Effect on sensitivity analysis: Self-medication and the original 15 provider codes are reserved for later steps.

---

Date: 2026-10-20

Decision: Freeze five focal diseases for the descriptive disease × provider × pathway analysis: high blood pressure, diabetes, heart disease, liver or kidney disease, and stroke or paralysis. Keep cancer in the descriptive tables only.

Reason: Chosen from cell size and the plan’s scientific list, before any hypothesis test. Episode counts in the primary sample:

| Disease | Public outpatient | Private outpatient | Public inpatient | Private inpatient | Self-medication |
| --- | ---: | ---: | ---: | ---: | ---: |
| High blood pressure | 814 | 1,732 | 63 | 58 | 229 |
| Diabetes | 636 | 1,495 | 75 | 107 | 173 |
| Heart disease | 410 | 539 | 158 | 169 | 0 |
| Liver or kidney disease | 377 | 603 | 104 | 246 | 0 |
| Stroke or paralysis | 89 | 165 | 42 | 233 | 0 |
| Cancer | 40 | 39 | 20 | 29 | 0 |

Stroke’s public-inpatient cell is 42 records. It stays in the focal descriptive set and is the first candidate to drop if a saturated three-way model is unstable. Cancer’s cells are all under 50, so it stays descriptive. Flu/fever (49,353 primary records) and the other common infections are comparison conditions for the self-medication paper section, not the novelty claim.

Evidence: `04_tables/disease_cell_summary.csv` and `04_tables/cell_size_audit.xlsx`.

Was this decision made before or after model results were viewed? Before. No model has been run.

Effect on primary analysis: These five diseases are the planned focus of the composition figures.

Effect on sensitivity analysis: All 29 illness codes remain in the supplement. A broad communicable / non-communicable / injury grouping is not yet defined.

---

Date: 2026-10-20

Decision: Do not freeze consumption quintiles.

Reason: The manual’s balance-sheet chapter says fortnightly food (part A) is multiplied by 26, monthly parts B and C by 12, and yearly part D is already annual, and those four sums are `z`. The stored medians are consistent with that annualization: part A Rs 139,230, part B Rs 144,000, part C Rs 67,200, part D Rs 199,900, and `z` Rs 571,230. Table 14 reports percentage shares by quintile, not rupee cut-offs, so it cannot validate a cut-off. Section 6 has not been re-aggregated independently. The plan forbids inventing PBS cut-offs.

Evidence: Manual PDF pages 143–144. Balance-sheet medians from `balancesheet.dta`. `TABLE_14-1.xls`.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: The GLM is not run. Age, sex, household size, province, urban/rural, and quarter can be used later. Consumption quintile cannot.

Effect on sensitivity analysis: An independently built consumption aggregate from `sec_6a_consum_exp.dta` is the check that would unlock quintiles. Section 6 health items will not be added to Section 3D.

---

Date: 2026-10-20

Decision: Do not drop high-blood-pressure records linked to children, and do not winsorize high costs, in the primary file.

Reason: Ten high-blood-pressure records are linked to a member under 15. They are listed in `04_tables/high_bp_under_age_15.csv`. The plan keeps valid high-cost records in the primary analysis. The top 100 totals are in `04_tables/top100_record_costs.csv`.

Evidence: Those two tables.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: All matched primary-sample rows remain.

Effect on sensitivity analysis: Age–disease exclusions and an upper-tail check are already on the prespecified list and have not been applied.

---

Date: 2026-10-20

Decision: Leave education out of the primary covariate list for now.

Reason: Of 95,326 people in the primary sample, 88,165 are in `sec_2ab_education.dta` (about 92 percent). Coverage is good enough for an extended model. It is not required to freeze the primary covariates, and the primary covariates are not frozen while quintiles and the stratum are open.

Evidence: Merge of primary-sample person keys to the education file.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: None yet.

Effect on sensitivity analysis: Education can enter an extended model after the primary covariate list is frozen.

---

---

Date: 2026-10-20

Decision: The audit file `unmatched_health_roster.dta` contains the health records that are not valid roster links. Roster persons with no Section 3D record are stored separately.

Reason: The first save used every non-match from an outer merge, so the file held 12 failed health links and 71,501 roster persons. The decision log had described that file as the 12 failed links.

Evidence: Re-run log. `02_work/unmatched_health_roster.dta` now has 15 rows, of which 12 did not match a roster person and 3 matched a different person. `02_work/roster_without_health_record.dta` has 71,501 rows.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: The master file has 113,065 linked records. Three of those rows have a member-number conflict and stay in on `s3dq03`.

Effect on sensitivity analysis: None.

---

Date: 2026-10-20

Decision: A record is fully itemized only when all eleven components are present and they add to the stated total. The 23 complete records with a positive gap are saved on their own.

Reason: Filling a blank component with zero could call a record reconciled when a component was simply missing. Forty-four records have at least one blank component. Twenty-three complete records have a positive gap of Rs 90,000 to Rs 542,250. No complete record has components above the stated total.

Evidence: Re-run reconciliation. `02_work/positive_unallocated_records.dta` has 23 rows. `02_work/component_inconsistencies.dta` has 0 rows. Fully itemized records in the master: 113,042.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: The total outcome is still `oope_total`.

Effect on sensitivity analysis: Composition tables can be restricted to the 113,042 fully itemized records. Superseded by 20 October 2026, after the four remaining checks. The fully itemised restriction is dropped.

---

Date: 2026-10-20

Decision: Accept `pbs_stratum` as the sampling stratum. It is the first three digits of the 8-digit PSU code.

Reason: The processing code is 8 digits on every roster row. Position IV equals `region` on every row. Position V equals `quater` on every row. The parse produces 158 strata, 2,153 PSUs, and 9 singleton strata. Those three counts match the published description of this four-province sample. The stratum was derived and then counted. The number 158 was not written in as a constant.

Evidence: `06_logs/premodel_run.log`, section “PBS PROCESSING CODE”.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: The design can be set as PSU `prcode`, weight `weight`, strata `pbs_stratum`.

Effect on sensitivity analysis: Nine strata contain one PSU. Design-based confidence intervals still need an explicit singleton-stratum rule before they are published. That rule is not chosen yet.

---

Date: 2026-10-20

Decision: Do not freeze consumption quintiles. Do not put a quintile variable on the master analysis file.

Reason: The official monthly per-capita cut-offs were applied to annual balance-sheet `z` divided by 12 and by the number of usual members. The resulting household counts do not reproduce the published counts.

| Quintile | Published households | Households from paid `z` | Difference |
| --- | ---: | ---: | ---: |
| 1 | 5,498 | 10,200 | +4,702 |
| 2 | 5,560 | 5,665 | +105 |
| 3 | 5,870 | 4,945 | −925 |
| 4 | 6,239 | 4,687 | −1,552 |
| 5 | 6,956 | 4,626 | −2,330 |

Using every listed person instead of usual members does not close the gap. Paid consumption in parts A–D is too small to be the consumption aggregate behind those cut-offs. The official measure includes a wider monthly per-capita consumption concept than `z`.

Evidence: `04_tables/quintile_validation.csv`. The candidate is stored only in `02_work/household_quintiles.dta`, under the name `candidate_paid_quintile`.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Consumption quintile stays out of the covariate list.

Effect on sensitivity analysis: A later aggregate has to be built from Section 6, including the unpaid columns the manual distinguishes from `z`, and checked against the same five household counts before any quintile is frozen.

---

Date: 2026-10-20

Decision: Keep stroke in the focal set. Output columns that counted care lines are named records, not episodes.

Reason: Public inpatient stroke is 42 records, in 41 households, 40 PSUs, and 29 strata. The records are spread across the design, so the cell is not one cluster. Private inpatient stroke is 233 records in 73 PSUs. The five focal diseases stay as frozen. Cancer stays descriptive. Person counts use the household id plus the person id. In the primary sample, people and records are equal at 95,326.

Evidence: `04_tables/cell_size_audit.csv` and `04_tables/disease_cell_summary.csv`.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: None beyond the names in the tables.

Effect on sensitivity analysis: None.

---

Date: 2026-10-20

Decision: Keep a member-number conflict on `s3dq03`. Do not relink it through `memno`. Flag it for a sensitivity exclusion.

Reason: Two conflicts are deliveries, which can only belong to a woman. In both, `s3dq03` is the woman and `memno` is the man. That is 2 of 2 sex-specific conflicts, above the 95 percent rule. The third conflict is a flu outpatient row and is kept on the same identifier. Dropping it would throw away the identifier the sex-specific rows support.

Evidence: `02_work/id_conflict_arbitration.dta`. Unmatched health records remain 12: 8 person ids absent from the roster, 2 disagreements that also miss the roster, and 2 blank person ids. No person–disease–provider key appears under two care types.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: The master has 113,065 records. The primary sample has 95,327 records and 95,326 people. The flu conflict is one of those records.

Effect on sensitivity analysis: Drop the three `id_conflict` rows and repeat the descriptives.

---

Date: 2026-10-20

Decision: Read a blank cost component as zero.

Reason: Forty-four master records have one blank component and no record is blank in every component. On all 44, the filled components equal the stated total within Rs 0.50. That is above the 95 percent rule.

Evidence: `06_logs/premodel_run.log`, section “BLANK COMPONENTS”. `global BLANK_AS_ZERO` is 1.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Fully itemized records are 113,042. The total outcome is still the stated total.

Effect on sensitivity analysis: Composition can be repeated with those 44 rows left as partly itemised.

---

Date: 2026-10-20

Decision: Do not freeze a PBS consumption quintile. The regression covariate, when models start, is an author-constructed quintile of per-capita non-health consumption.

Reason: Rebuilding paid parts A–D from Section 6 `v1` does not match balance-sheet `z` for 12,763 households, because the part D total line is not the balance-sheet part D for every household. Adding the unpaid columns `v2+v3+v4` on the part-total lines moves the household counts close to the published quintiles, and not close enough. The differences are +97, +37, +6, −37 and −103 households. The rule requires every quintile within 1 percent. Quintile 1 differs by 1.8 percent and quintile 5 by 1.5 percent.

Evidence: `04_tables/quintile_validation.csv`. `02_work/household_consumption.dta`. `cons_q_nonhealth` is only in `02_work/household_quintiles.dta`.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: No quintile is on the master file. The gamma model is not run.

Effect on sensitivity analysis: None until the author-constructed quintile is used in a model.

---

Date: 2026-10-20

Decision: Use `singleunit(centered)` as the primary variance option for the nine singleton strata. Use `singleunit(scaled)` as a sensitivity check.

Reason: Shah, Alam and Asghar (2026) report the same 158 strata, 2,153 PSUs and 9 singleton strata for this sample and use a centred singleton treatment. The design is applied to the analysis file in `07_survey_design.do`. Stata is not installed here, so that file has not been executed.

Evidence: The Python parse reproduces 158 strata, 2,153 PSUs and 9 singleton strata, with region and quarter matching on every roster row.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Design-based intervals are still not published. No model has been run.

Effect on sensitivity analysis: Repeat the headline estimates with `singleunit(scaled)`.

---

Date: 2026-10-20

Decision: Cite Ambade et al. (2022) in the novelty statement. Keep the claim inside Pakistan.

Reason: That paper already decomposes out-of-pocket spending by disease group, provider and inpatient or outpatient care for India. Bashir et al. (2024) belongs with the Pakistan inequality papers. The sentence that survives is the one in the implementation plan’s novelty guardrail.

Evidence: The papers named in the 20 October 2026 review.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: None.

Effect on sensitivity analysis: None.

---

Date: 2026-10-20

Decision: Replace the under-15 disease exclusions with sex-impossible rows and two narrow age inspections. Do not drop the flagged rows.

Reason: Childhood diabetes, heart disease and cancer are real. The flags are a male with a gynaecological illness, delivery or antenatal reason; hypertension under age 10; and stroke under age 5.

Evidence: `04_tables/plausibility_flags.csv`. Sex-impossible rows: 24. Age rows for inspection: 33. Inpatient rows at a pharmacy: 381. Inpatient rows at a lady health worker: 2. The other skip-logic counts are zero.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Every flagged row stays in the primary file.

Effect on sensitivity analysis: `sens_plausible` drops the flagged rows. The pharmacy inpatient rows are counted and not dropped.

---

## 20 October 2026, after the four remaining checks

### Records and people

Decision: Treat the file as one main illness and one provider per sick person. The 95,326 figure is not a counting bug.

Reason: In the full master, including self-medication, 113,061 people have one row and two people have two. The primary sample is 95,327 records and 95,326 people because one person, the flu row kept despite a member-number conflict, has two primary rows. All 5,382 people with diabetes or hypertension have only that one illness on the file, and none also has a flu or fever row. `ino` equals 2 on 38 rows, and each of those rows is still that person's only row. No person–disease–provider key has two care types.

Evidence: `06_logs/premodel_run.log`, section "RECORDS PER PERSON".

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Named-disease means stay. Methods must say a hypertension record is the spending of a person whose main reported illness was hypertension, and that the record may include or omit their other care. Two chronic conditions in the same person cannot be described. Methods must also say that an inpatient row hiding a second care type is not observed in this file.

Effect on sensitivity analysis: None.

### Consumption quintiles

Decision: Do not claim that any constructed quintile reproduces the PBS household counts. Table 1 uses the author-constructed quintiles, with the agreement table in the supplement. Regressions use the non-health quintile.

Reason: Parts A, B, C and E of the paid rebuild match the balance sheet. The sum ratio is 1.0000, the median gap is zero, and Section 6 is never higher. The misses are few and one-sided. Part D is the exception: 18,373 of 30,097 households match exactly, the other gaps go both ways (Section 6 higher in 2,060, lower in 9,664), and the sum ratio is 0.9577, not a constant annualisation factor. For 28,655 households the gap between rebuilt paid consumption and `z` equals the part D gap. `z` is therefore the balance-sheet total with a part D figure that differs from the edited Section 6 part D, not a mis-mapped column. Section 6 is the better consumption source. Adding Part E durables, and dividing by all listed persons, both fail the 1 percent rule on every quintile. The closest published comparison remains paid plus unpaid parts A–D per usual member: differences +97, +37, +6, −37, −103.

Evidence: `04_tables/quintile_validation.csv` and the part-by-part lines in `06_logs/premodel_run.log`.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: No quintile is written onto the master file. The gamma model is not run. When it is, the covariate is `cons_q_nonhealth` from `02_work/household_quintiles.dta`.

Effect on sensitivity analysis: None. The published-count comparison stays in the supplement.

### Inpatient pharmacy rows

Decision: Keep the 383 inpatient rows at a pharmacy, shop, or lady health worker in the primary file. Add their exclusion to the sensitivity list and report the spending split.

Reason: Fifteen rows have room, admission or surgery spending above zero, so the hospital was coded as the outlet. One hundred and twenty-five rows are medicines only, so a pharmacy purchase was marked inpatient. The other 243 rows fit neither rule; 237 of them contain a doctor fee and no room, admission or surgery charge.

Evidence: `04_tables/inpatient_outlet_rows.csv`. Class 1 is facility spending, class 2 is medicines only, class 3 is the remainder. `flag_inpatient_outlet` is on the master.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: The rows stay. They fall in the private inpatient cell.

Effect on sensitivity analysis: Exclude `flag_inpatient_outlet == 1`.

### Sex-impossible rows

Decision: Keep the 24 rows and note them as sex-code or linkage problems, mostly on children. Do not describe them as valid male gynaecological care.

Reason: Twenty-two are a son, daughter or grandchild, and 21 are under 18. The median age is 4. Ten are a gynaecological illness on a son, daughter or grandchild. Eight are deliveries, all on a son, daughter or grandchild, and those rows are coded unrelated to illness. Six are antenatal reasons: two on a male household head and four on a child. None is a wife's delivery attached to her husband. That is a different pattern from the two member-number conflicts, where `s3dq03` was the woman.

Evidence: `06_logs/premodel_run.log`, section "SEX-IMPOSSIBLE ROWS", and `04_tables/plausibility_flags.csv`.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Fourteen of the 24 are unrelated-to-illness rows, so they are already outside the disease sample. The ten gynaecological illness rows stay in the primary file with `flag_sex_impossible`.

Effect on sensitivity analysis: `sens_plausible` drops all 24, together with the 33 age-inspection rows.

### Itemisation, person id, and the survey design

Decision: Drop the "fully itemised only" sensitivity. Keep the three member-number conflicts flagged. The design-based standard error is checked in Python because Stata is not installed.

Reason: 113,042 of 113,065 records are fully itemised and the other 23 have a small positive gap, so a fully itemised restriction would repeat the main analysis. The unallocated amount is a footnote, not a figure category. Two of two sex-specific identifier conflicts point to `s3dq03`. The primary-sample weighted mean of total spending is Rs 9,012.7, with a centred-singleton standard error of Rs 138.0. The health file has 2,145 PSUs, 158 strata and the same 9 singletons, so the design degrees of freedom are 1,987. Eight PSUs have no Section 3D row. `statsmodels` and `samplics` are not installed; the standard error is the Taylor linearization with singleton strata centred on the grand mean of PSU totals.

Evidence: `06_logs/premodel_run.log`, section "DESIGN-BASED MEAN". `hhcode` in `02_build_roster.do` must be double or string.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: Composition uses every primary-sample row. The 23 gaps are not a component category.

Effect on sensitivity analysis: The fully itemised restriction is removed. The identifier-conflict drop and the scaled singleton rule stay.

---

## Checklist

Superseded by Section 12 of the version 3 plan (`HIES_2024_25_OOPE_Implementation_v2.md`). The table below is the 20 October 2026 checklist and is kept so the history stays visible. It is not edited in place. It still says the GLM family check was not run, the primary covariates were not frozen, and the standard error used 2,145 PSUs. Those three statements were reversed later: covariates were frozen, the gamma family check was run, and the design uses all 2,153 PSUs with centred singletons (20 October 2026, checks before the version 2 scripts; 21 October 2026, gamma-model outputs seen before registration).

| Item | Status |
| --- | --- |
| Novelty matrix and database search | Ambade et al. 2022 and Bashir et al. 2024 are in the guardrail. The formal database search is not done. |
| PBS file version | These are the Stata files in this folder, dated February 2026. No newer PBS release was compared. |
| Health-to-roster link audited | Done. 12 health records are unmatched. Three member-number conflicts stay on `s3dq03` because that identifier is the woman in both delivery conflicts. |
| Balance sheet linked | Done for every matched health record. Overlapping identifiers agree. |
| Provider, disease, and pathway codes verified | Done against the male questionnaire. |
| Component-total reconciliation | Done. A blank component is zero: 44 of 44 partly blank rows already reconcile. Fully itemized records: 113,042. The fully itemised restriction is not a sensitivity analysis. The 23 gaps are a footnote. |
| Unmatched records reviewed | Done. Not deleted. |
| Age–disease anomalies reviewed | Done. Not dropped. The 24 sex-impossible rows are mostly a female-only event on a male child. |
| Cell-size table frozen | Done, with PSU and stratum counts. |
| Focal diseases selected without p-values | Done. Five diseases, cancer descriptive only. Stroke kept after the design check. |
| PSU, weight, and stratum | Verified. Stratum is the first three digits of `prcode`. Singleton variance is centred. The primary-sample mean SE is Rs 138 on a mean of Rs 9,013, from 2,145 PSUs, 158 strata and 9 singletons. Stata `svyset` has not been executed. |
| Consumption quintiles | Not a PBS reproduction. Part D accounts for the gap with `z`. Part E and the all-listed denominator both fail the 1 percent rule. Author quintiles, with the agreement table in the supplement. Non-health quintile is stored only in the work file. |
| Primary covariates | Not frozen. Quintile is still missing. |
| GLM family check | Not run. |
| Sensitivity list | Prespecified. Fully itemised-only is dropped. Inpatient pharmacy or community-worker rows are an exclusion check. Not run. |

The four checks are closed. Table 1 will use author-constructed quintiles and will not be described as the PBS quintiles. The gamma GLM stays closed until the analysis plan is frozen.

---

## 20 October 2026, checks before the version 2 scripts are run on the real files

Decision: Keep the Section 6 part-total lines. Do not rebuild part D from the item rows. Use an ordered schooling rank in the targeting features. Leave the four research-question scripts unrun.

Reason: Codes 51101–62104, summed within the household, match the part D total line (item code 5000) for no household. The item sum is about 18 percent of that line. The same comparison fails for parts A, B, C and E, so the total lines are not a raw sum of the item rows. Parts A, B, C and E of those total lines already match the balance sheet. The housing, water, education and employment names in `oope_config.py` are in the Stata files, and the person id in education and employment matches roster `s3dq03` (one education row does not). Asset columns are 1 = yes and 2 = no. `s1bq02` code 15 is disability. `s2bq05` is not a grade order: codes 25–27 are below class 1, code 28 is "other", and the field is blank for everyone still in school and everyone who never attended. Current grade is `s2bq10`. The value labels on `s5m2q17a` and `s5m2q17b` do not describe the binary codes in the file.

Evidence: the three module files are copied into `00_raw/stata`. The version 2 plan is `HIES_2024_25_OOPE_Implementation_v2.md`.

Was this decision made before or after model results were viewed? Before. The RQ1–RQ4 scripts have not been run on these files.

Effect on primary analysis: Consumption stays on the part-total lines. The targeting script ranks schooling instead of taking the maximum raw grade code.

Effect on sensitivity analysis: None. The inpatient-outlet exclusion still covers 383 rows: 15 with a facility charge, 125 medicines only, and 243 other rows, of which 237 have a doctor fee. The published design keeps all 2,153 PSUs, so its degrees of freedom are 1,995. The earlier standard error used the 2,145 PSUs present on the health file and had 1,987 degrees of freedom.

---

## 20 October 2026, why the item rows are smaller than the part D line

Decision: Keep `cons_q_nonhealth` as the part-total aggregate minus the COICOP 06 item rows, unscaled. Do not inflate those items by the part D shortfall.

Reason: The 18% figure is not a property of every part, and it is not a scale factor on the health items.

- Column. Paid consumption on the total lines is `v1`. Summing item `v1`, `v2`, `v3`, `v4`, or all four, does not recover that paid line in any part. No household ratio clusters at 1, 1/12, 1/26 or 1/6. Unpaid columns match the same column of the total line in some households (fortnightly food `v3` and `v4`, part C `v4`), and those matches do not repair the paid line.
- Coverage. Households with a part line have item rows. Part D median 13 rows, and one household has none. Fortnightly food median 27 rows, and none have none.
- Spread. Part D paid items over the part D line have median 0.17 and interquartile range 0.10–0.26. Parts A, B, C and E have median ratios about 2.4, 3.7, 1.6 and 6.2, all with a wide spread. The shortfall is part D. The other parts run above the line.
- External check. All value columns of codes 61101, 61102 and 62101–62104 are 3.36% of total consumption with household weights and 3.37% with person weights. PBS reports 3.34%. Paid item values alone are 3.08%. The Section 3D household total is 3.50%. Where both health measures are positive, the median ratio is 1.0, the sum of the items is 0.95 times the sum of Section 3D, and the correlation is 0.54.

Scaling the health items by the inverse of the part D ratio would move the share from 3.36% to something near 20%. The items are already annual: multiplying them by 12 produces a share of 37%.

Evidence: computed from `sec_6a_consum_exp.dta`, the roster weights and `master_health.dta` on 20 October 2026. The existing `cons_health` in `02_work/household_consumption.dta` is this unscaled sum.

Was this decision made before or after model results were viewed? Before.

Effect on primary analysis: The RQ3 covariate removes the COICOP 06 item rows from the part-total lines. Methods can say the subtraction is on annual rupees and matches the published health share. Methods should not say that every Section 6 item row adds up to its part line.

Effect on sensitivity analysis: Add quintiles of total consumption minus the household Section 3D total. The two health measures agree in total and differ within households.

The one education row that does not match the roster is household 21021025027, person id 52, never attended, and that person is not on the roster. The head is person id 1 and has a completed grade. That head's schooling rank is not missing. `s5m2q17a` and `s5m2q17b` stay codes 1 and 2; the incorrect value labels are noted in the data report.

---

## 21 October 2026, gamma-model outputs seen before registration

Decision: Keep the frozen focal illnesses, the frozen RQ3 cells, and the frozen covariates exactly as they are. Do not change the gamma model after seeing these numbers. When the analysis plan is registered, declare that the gamma-model outputs were seen on 20–21 October 2026, before registration: the ten cell differences, the Park test, and the three-way interaction Wald test.

Reason: `rq3_glm_check.py` was run on the real files, and `rq3_glm.R` then printed the same cell differences plus the Wald test. All of those were looked at before registration. Changing the cells or the covariates after that would be hard to defend. The Park test was a pre-specified check of the variance family. λ = 2.10, with an interval from 2.02 to 2.17, settles gamma. That check does not count as a result-driven change. The Wald test of illness × sector × pathway is F = 3.190 on 4 and 1,995 degrees of freedom, p = 0.0127. The 4 degrees of freedom are the full three-way interaction: five illnesses, two sectors and two pathways leave (5−1)(2−1)(2−1) = 4 terms, and none of those terms was dropped. It is reported and not headlined. Seeing it does not change the model.

The parts that have not been seen, and that stay blind until registration, are RQ1, RQ2, the AIPW component decomposition, RQ4, and the sensitivity runs.

After those numbers had already been seen, `rq3_glm.R` was run on the same files. It uses the same design: 2,153 PSUs, 158 strata, 9 singletons, 1,995 degrees of freedom, and 8 placeholder PSUs that keep their roster weight. The primary-sample mean is Rs 9,012.7 with a standard error of Rs 138.0. The Park test is the same, λ = 2.096 (2.022 to 2.170). The ten cell differences agree with the NumPy file to within Rs 0.12. The linearised coefficient standard errors agree with `svyglm` to a relative difference of 2.5e-14. The Wald test printed in that run is the one recorded above. This confirmation does not change the cells or the covariates.

Evidence: `06_logs/rq3_glm_check.log` and `04_tables/rq3_glm_check_cells.csv`. Design: 2,153 PSUs, 158 strata, 9 singletons, 1,995 degrees of freedom. Model domain: 8,115 records. The placeholder rows for PSUs with no Section 3D record keep their roster weight and sit outside the domain, so they add zero scores. They are not zero-weight rows.

Was this decision made before or after model results were viewed? After the NumPy gamma-model outputs were viewed, and before registration. The other research questions have not been viewed.

Effect on primary analysis: The gamma family stays. The focal cells and the covariate list stay. The cell differences are not used as findings until the plan is registered and the declaration above is in the registration.

Effect on sensitivity analysis: None of the sensitivity runs has been seen. They stay as written.

---

## 21 October 2026, gamma-model diagnostic battery seen before registration

Decision: Keep the gamma model, the frozen cells, and the frozen covariates. Add the Part B diagnostics to the registration declaration, alongside the ten cell differences, the Park test, and the three-way Wald test. Do not switch the variance family because another model has a lower error on one measure.

Reason: `validate_eval.py` was run with `--stage glm` only. That stage uses the gamma model whose outputs were already declared as seen. Parts A, C, and D were not run. The design is unchanged: 8,115 records, 38 parameters, 18 IRLS iterations, 2,153 PSUs, 158 strata, 9 singletons, 1,995 degrees of freedom.

The modified Park test is λ = 2.096 (2.022 to 2.170), the same value as the earlier R and NumPy runs. The Pregibon link test for eta-hat squared is 0.0056 (−0.043 to 0.054), p = 0.82. The Pearson slope of the raw residual on the fitted value is −0.002 (−0.236 to 0.232), p = 0.99. The modified Hosmer–Lemeshow test is F = 1.52 on 10 and 1,986 degrees of freedom, p = 0.13. None of these three tests is evidence against the log link or against the fitted mean. The 10 degrees of freedom are the ten deciles, not the three-way interaction.

Out-of-fold weighted RMSE, five PSU-grouped folds: gamma-log Rs 51,042, Poisson-log Rs 51,093, log-OLS with smearing Rs 51,184, OLS on levels Rs 51,523. Gamma has the lowest RMSE and a mean bias of Rs 36. Log-OLS has a slightly lower MAE (Rs 19,209 against Rs 19,397) but a mean bias of Rs 309 and a largest decile bias of Rs 9,307, against Rs 3,059 for gamma. OLS on levels produced 581 negative predictions. Gamma stays.

The most influential PSU in each pre-specified cell changes that cell’s gap by less than one standard error. The largest is 0.74 standard errors (stroke, outpatient). One liver/kidney inpatient PSU holds 34 records in that cell; its influence is 0.53 standard errors. No cell is dropped and no PSU is removed.

Evidence: `06_logs/validation_report_glm.md`, `04_tables/val_b_glm_tests.csv`, `04_tables/val_b4_hosmer_lemeshow.csv`, `04_tables/val_b5_family_cv.csv`, `04_tables/val_b6_psu_influence.csv`, `05_figures/val_b_glm_diagnostics.png`.

Was this decision made before or after model results were viewed? After the gamma-model diagnostics were viewed, and before registration. RQ1, RQ2, the AIPW decomposition, RQ4, and the sensitivity runs have not been viewed. `validate_eval.py --stage all` has not been run.

Effect on primary analysis: None. The gamma family, the cells, and the covariates stay as registered in the plan.

Effect on sensitivity analysis: None. Those runs stay locked until the literature search, the Sehat Sahulat primary sources, and the OSF registration are done.

---

## 21 October 2026, copied bills in primary sampling unit 29314028

Decision: Leave primary sampling unit `29314028` in the primary analysis. Add sensitivity 10, which repeats the estimates with that unit removed. Do not drop any cell. When the gamma-model root-mean-square error is reported, place it next to the standard deviation of spending in the model domain, and state that the model is for adjusted means.

Reason: The influence check found 34 liver/kidney inpatient records in this one unit. A unit in this stratum has 16 households. Thirty-four inpatient records would be two or three admissions in every household, so the rows were inspected before registration.

The unit is rural Punjab, stratum 293, quarter 4, weight 1,499.2. It has 16 households and 100 usual members. Its 57 Section 3D rows are the median for the 28 units in the stratum, so the unit as a whole is ordinary. The 34 rows are 34 different people in 7 households, all in the primary sample, all at provider code 1 (private hospital). There is no second row for the same person. There are 7 distinct bills, and each household has only one of them. Within a household the doctor fee, the medicine amount, and the total are identical on every row that was filled. Five households have that bill on every usual member. The ages on those rows include children of 2, 3, 6, 8, 9, 10 and 12. None of the 34 rows has a transport, admission, room, surgery, or diagnostic charge. Thirty-three are a doctor fee plus medicines only. One household’s bill also has Rs 5,000 under other. These seven households have no other Section 3D row. The other eight households in the unit have 23 outpatient rows, 19 of them flu at a private clinic, with a median of Rs 3,700. Those rows look ordinary. They leave the estimates only in the sensitivity, because the exclusion is the whole unit.

This is the largest liver/kidney inpatient count in the file. That cell has 350 records in 244 units, and the median unit has 1. The next unit, `22211001`, has 14 records and a different amount on every person, so it is not the same pattern and it is not part of this sensitivity. Unit `29314028` holds 34 of the 246 private liver/kidney inpatient records in the primary sample, and 16.7% of their weight. Its influence on the adjusted gap is 0.53 standard errors, under the threshold of 1. The rows stay in the primary analysis because the sensitivity is the place for a data-quality exclusion, and because removing them after seeing the gap would change a frozen cell.

The out-of-fold root-mean-square error of about Rs 51,000 sits next to a weighted standard deviation of Rs 54,442 in the gamma-model domain (8,115 records). The error is 0.94 of that standard deviation. It describes the skew of individual spending. The model is used for adjusted means.

Evidence: `04_tables/val_b6_psu_influence.csv` and the household-level check of unit `29314028` on `03_derived/master_health.dta` and `02_work/roster_person.dta`.

Was this decision made before or after model results were viewed? After the gamma-model diagnostics, including this unit’s influence, and before registration. The sensitivity itself has not been run.

Effect on primary analysis: None. The unit stays. No cell is dropped.

Effect on sensitivity analysis: Sensitivity 10 is now pre-specified and has not been run. It waits with the rest of the sensitivity list.

---

## 21 October 2026, copied bills across the file

Decision: Replace the single-unit version of sensitivity 10 with a rule that applies to RQ1–RQ4. Keep every row in the primary analysis. In Table 3, report the primary estimate and this sensitivity side by side for liver/kidney inpatient and for stroke inpatient. Do not put either sensitivity in the supplement.

Reason: The same key was applied to every Section 3D row: household, illness, provider code, care type, and the amount on every component. A group of three or more people is the copy pattern. That pattern is not confined to unit `29314028`.

The scan finds 1,911 groups, 7,415 rows, 1,850 households and 882 primary sampling units. Every group is one row per person. Flu or fever accounts for 1,436 groups and 5,192 rows. The other illnesses account for 475 groups, 2,223 rows, 469 households and 360 units. Unit `29314028` contributes 4 of those 475 groups and 29 rows. The other 471 groups, 2,194 rows, sit in 359 units. Most of the non-flu groups are an inpatient bill at a private hospital (388 of 475 groups are provider code 1; 391 are inpatient), with no facility charge, often written onto every usual member, including children. The extra copies, counted as `(n − 1)` times the bill and not as a catastrophic-spending rate, come to about Rs 12.8 million outside the known unit for the non-flu groups.

Flu or fever can be a shared course of ordinary medicines, so it is not automatically a copy. Outpatient and self-medication flu bills of Rs 10,000 or less are left unchanged: 1,360 groups. That line sits above the 90th percentile of the outpatient flu groups (Rs 7,300). Flu bills above Rs 10,000 are copies: 72 groups, 271 rows, the largest Rs 174,400. Flu coded as inpatient is a copy as well: 4 groups, 14 rows, all Rs 4,900 or less, and three of the four include a child under 5. Pairs, two people with the same bill, stay in both analyses. In unit `29314028` that leaves 4 rows, plus the woman living alone.

The sensitivity keeps, in each copied group, the row of the oldest member. If two ages tie, or age is missing, it keeps the lowest person id. The kept row keeps its own amount. The other rows in the group are dropped. The rule has not been run.

Among the pre-specified cells, copied rows appear in two private inpatient cells and in no others. Liver/kidney inpatient: 50 of 246 private records, 21.1% of the private weight. The single unit inspected earlier was 16.7% of that weight; the rest of the file adds the remainder. Stroke inpatient: 89 of 233 private records, 28.7% of the private weight. The public side of both cells has no copied row. Outpatient cells for all five focal illnesses, and the heart, hypertension, diabetes and cancer cells, have none. Both affected cells therefore carry the primary estimate and the sensitivity in Table 3. The other cells do not need a second column for this reason.

Evidence: the group count on `03_derived/master_health.dta` using household, `disease`, `s3dq05`, `care_path`, the eleven component columns and `oope_total`.

Was this decision made before or after model results were viewed? After the gamma-model results and the unit inspection, and before registration. The sensitivity has not been viewed. The two cells were chosen from the copy counts, not from the gaps.

Effect on primary analysis: None. Copied rows stay. No cell and no unit is dropped.

Effect on sensitivity analysis: Sensitivity 10 is the rule above. It has not been run. It waits with the rest of the sensitivity list.

---

## 21 October 2026, two copy-rule versions and the pairs

Superseded in part by 21 October 2026, main-text exhibits. This entry puts sensitivities 10a, 10b and 10c in the main gap table. The exhibits entry keeps 10a in Table 2 for stroke and liver/kidney inpatient, and moves 10b and 10c to supplement S8. The definitions of 10a, 10b and 10c in this entry still stand.

Decision: Split sensitivity 10 into 10a and 10b, and add 10c for the pair pattern. Keep every row in the primary analysis. Table 3 carries the primary estimate and all three sensitivities for liver/kidney inpatient and for stroke inpatient. The Rs 10,000 flu line stays in 10a only. Sensitivities 10a, 10b and 10c rebuild the household total and the Tier B chronic-illness features from the rows that remain. A note to the PBS data desk is drafted and has not been sent.

Reason: The Rs 10,000 line was set before any outcome under the rule was seen, and a reviewer can ask why it is not Rs 7,300 or Rs 15,000. Version 10a leaves flu or fever, outpatient or self-medication, unchanged at Rs 10,000 or less. Version 10b reduces every copied group of three or more to one row, flu included. If the two versions agree, the cut-off does not matter. Version 10b is the one that can move RQ4, because 1,360 small flu groups can still add to a household total.

Pairs were counted before registration. An identical bill on exactly two people is common (4,845 groups). The copy pattern inside those pairs is narrower: non-flu, inpatient, private hospital, and no admission, room or surgery charge. That pattern is 238 groups, 476 rows, 236 households and 200 primary sampling units. The median bill is Rs 4,000. Of the 238, 120 include a person under 18 and 104 include a person under 10. The other 118 are two adults. The same pattern at three or more people is 385 groups, so the pairs are the same kind of recording and they are not a handful of couples. Seven of the pairs are liver or kidney disease and nine are stroke. Other pairs, including flu, outpatient care, and bills that include a facility charge, stay in every version. The tie-break is unchanged: the oldest member, then the lowest person id.

Three of the 383 inpatient pharmacy, shop and lady-health-worker rows sit in a copied group of three or more, and 18 sit in a pair. The copy rule does not remove that set. Methods says the two findings share a shape, an inpatient label with no facility charge, and that the private-hospital copies are household bills written onto each member.

Evidence: the pair count on `03_derived/master_health.dta`, using the same key as the groups of three or more, restricted to `copy_n` of 2, illness other than flu or fever, care type inpatient, provider code 1, and zero admission, room and surgery. The note is `02_work/note_to_pbs_copied_bills.md`.

Was this decision made before or after model results were viewed? After the gamma-model results and the copy count, and before registration. Sensitivities 10a, 10b and 10c have not been run.

Effect on primary analysis: None.

Effect on sensitivity analysis: 10a, 10b and 10c are pre-specified and have not been run. They wait with the rest of the sensitivity list.

---

## 21 October 2026, version 3 addendum merged

Superseded in part by 21 October 2026, RQ5 rule and the two targeting scores. This entry still describes a concentration rule, the households with no Section 3D row as the coping reference, and only sensitivities 10a and 10b. The later entry drops concentration from the class rule, uses flu or fever as the primary reference, and applies 10a, 10b and 10c. The Section 9B and FIES name checks in this entry still stand.

Decision: Merge the six-question addendum into the implementation plan as version 3, before registration. Leave RQ1–RQ4, the frozen cells, and the frozen covariates as they are. Do not compute or inspect any RQ5 or RQ6 outcome before registration.

Reason: The paper is one story in three steps. RQ5 classifies the five focal illnesses, cancer, and flu or fever as a shock, a drain, or mixed, using cut-offs fixed in the plan: inpatient share or top-10% concentration at least 50% for a shock, and medicine share at least 70% with outpatient plus self-medication at least 80% for a drain. A sensitivity moves only the two 50% cut-offs to 40% and to 60%. RQ5b compares coping markers by the household's dominant illness, the illness on its largest Section 3D bill, against households with no Section 3D row. RQ6 is a static microsimulation of scenarios S1–S8. It removes covered spending, keeps the consumption denominator fixed, and recomputes catastrophic spending. No behavioural response is modelled. S7 uses the RQ4 Tier A score, so it runs after RQ4. Sensitivities 10a and 10b are repeated on the scenario results.

The main-text gap table is Table 2 in version 3. The decision log's earlier "Table 3" for stroke and liver/kidney inpatient is that same table. Coping is the new Table 3. Benefit scenarios are Table 4.

`sec_9b.dta` was then opened. It has eight columns: `prcode`, `hhno`, `province`, `region`, `quater`, `code`, `c02`, `hhcode`. One row per household per line, and no household has the same line twice. Codes 954, 956, 964 and 967 are values of `code`, not columns. On 954, 956 and 964, `c02` is a rupee amount. On 967, `c02` is 1 or 2 when filled: the stored labels are household expenditure and others. Those labels sit on `c02` for the whole file and must not be applied to the amount lines. A blank `c02` is not a positive marker. No count of households with a coping marker was taken. FIES questions 4–8 are `q4`–`q8` in `sec_05m4_fies.dta`, with yes coded 1. That marker is raw, not the official FIES prevalence. Both files are copied into `00_raw/stata`. Their values were not edited.

Search lines (e) and (f) are added to Section 2. The contribution sentence is the six-question sentence in version 3. The formal search is still undone.

Evidence: `HIES_2024_25_OOPE_Implementation_v2.md`, now headed version 3. `HIES_2024-25_Pakistan_Data_Report.md` for the Section 9B and FIES names.

Was this decision made before or after model results were viewed? After the gamma-model results, and before any RQ5 or RQ6 result. Those outcomes have not been computed.

Effect on primary analysis: None for RQ1–RQ4. RQ5 and RQ6 are added and have not been run.

Effect on sensitivity analysis: The 40/60 classification check and the 10a/10b repeats on the benefit scenarios are pre-specified. They have not been run.

---

## 21 October 2026, main-text exhibits

Decision: The main paper has six figures and four tables, as listed in Section 10 of the version 3 plan. Everything else is in the supplement, items S1–S9. If space is short, Figure 1 and Table 1 can move. Figures 2–6 and Tables 2–4 stay.

Table 2 shows the primary gap and, for stroke and liver/kidney inpatient, the copied-bill estimate from sensitivity 10a. Sensitivities 10b and 10c are in supplement S8 beside that column, so the flu cut-off and the pairs are still reported. No research-question script is run for this decision. Figure 5, Table 3 and Table 4 still need `rq5_illness_profiles.py` and `rq6_benefit_simulation.py`. Superseded by 21 October 2026, illness wording when a cut-off is inside the interval: both scripts are written and tested on synthetic data, and have not been run on the real files.

---

## 21 October 2026, RQ5 rule and the two targeting scores

Decision: Drop concentration from the shock/drain rule. Keep it as the vertical axis of Figure 5. Classify a shock by an inpatient share of spending of at least 50%, and a drain by a medicine share of at least 70% together with at least 80% of spending outside inpatient care. Mixed is neither or both. The sensitivity moves only that 50% inpatient cut-off, to 40% and to 60%.

Use households whose largest bill was flu or fever as the primary coping reference. Keep the 307 households with no Section 3D row as a secondary comparison.

Apply sensitivities 10a, 10b and 10c to RQ1–RQ6. RQ6 reports all three.

S7 enrols the highest 20% of households by the out-of-fold Tier A gradient-boosting prediction for `che10`. S8 enrols the poorest 20% on the proxy means test. In both, 20% is a weighted share of households.

Reason: The data report’s means and medians, read as a rough log-normal shape, put the top 10% of bills near half the spending for high blood pressure (about 47%), diabetes (about 47%), heart disease (about 51%) and cancer (about 57%). A 50% concentration line would class illnesses by noise around that line. Those figures are not RQ5 outputs. The 307 households with no health row are about 1% of 30,123 and reported no illness in the year. Flu or fever is the common low-cost acute bill. Copied bills change burden, the dominant illness and the catastrophic link in RQ5, and the household total in RQ6, so the copy rule covers those questions too. Naming the S7 score and the weighted 20% stops a later run from using a different prediction.

No RQ5 or RQ6 output was computed for this decision.

Effect on primary analysis: The RQ5 classification and the RQ5b reference change before any of those estimates are seen. RQ1–RQ4 are unchanged.

Effect on sensitivity analysis: The 40/60 check is the inpatient-share cut-off only. Sensitivities 10a, 10b and 10c now include RQ5 and RQ6. They have not been run.

---

## 21 October 2026, illness wording when a cut-off is inside the interval

Decision: On the real data, any illness whose 95% interval straddles a classification cut-off is described as “near the shock threshold or near the drain threshold, as Part E reports”, not given a firm shock, drain or mixed label. This wording is fixed before registration.

Reason: A point estimate can sit on one side of a cut-off while the interval crosses the line, so a firm class would overstate what the sample supports. Part E checks three cut-offs: inpatient share of 50% (shock), medicine share of 70% (drain), and outside-inpatient share of 80%, which is the same as an inpatient share of 20% (drain). It writes “near the shock threshold”, “near the drain threshold”, or both, and saves the result to `val_e_rq5_wording.csv`. On the synthetic test, heart disease, liver/kidney disease and stroke sat near a 50% inpatient share, and hypertension was near the drain threshold, which the earlier check had missed. Those synthetic results are not estimates for Pakistan.

No real-file RQ5 or RQ6 output was computed for this decision. The scripts were installed and syntax-checked only. Part E was not run on the real files.

Effect on primary analysis: None until RQ5 is run, and then only the words used for a flagged illness. The cut-offs themselves are unchanged.

Effect on sensitivity analysis: None. The 40% and 60% check is unchanged.

---

## 26 October 2026, three documentation checks before the report is treated as current

Decision: Keep the centred-singleton design. Withdraw the 47–57 percent concentration sketches. Fill the two placeholder titles. Do not treat the 2.52 × 10⁻¹⁴ figure as a Python-to-R comparison of coefficients.

Reason: `rq3_glm.R` prints “linearised coefficient SEs vs svyglm, max relative difference 2.52e-14”. Both sides of that ratio are inside the R fit: a hand-calculated linearised variance against `vcov(svyglm)`. The Python twin uses cell indicators, so its coefficients are a different parameterisation. The cross-language agreement is the ten cell gaps, to within Rs 0.12, and the primary-sample mean of Rs 9,012.7 with standard error Rs 138.0.

The 47, 47, 51 and 57 percent figures in the 21 October RQ5 entry were a log-normal sketch from means and medians in section 9.1 of the data report (high blood pressure Rs 10,839 against Rs 5,200, diabetes Rs 20,106 against Rs 9,600, heart disease Rs 38,410 against Rs 16,200, cancer Rs 89,211 against Rs 30,500). A top-10 percent share was not computed. Those percentages are withdrawn. They are not an RQ5 output, and they do not have to be declared as one. The means and medians themselves are in the data report. They are not the RQ5 concentration metric.

The Shah, Alam and Asghar PDF (doi:10.3389/frph.2026.1976275, 9 October 2026) states 30,123 households, 2,153 units, 158 strata, nine centred singletons and 1,995 degrees of freedom. The citation can stay. The Bureau’s sample description remains the authority for the stratum definition.

Ram H. The title is “Public and Private Divide in Health Care Spending in India: What Factors Explains the Gap?”, MPRA Paper 109768, 2019. Durr-e-Nayab, Farooq and Kunwal. The title is “Utilisation Challenges of Public Health Insurance Initiatives: Evidences from Sehat Sahulat Programme (SSP) in Pakistan”, *The Pakistan Development Review* 2024;63(2):247–288.

The plan’s contribution wording now says “the kind of financial harm their bills show”. No separate “Plan changes” spreadsheet is in this project folder.

No research-question script was run on the real files for this entry. The RQ6 inpatient-total check was changed in code only: S5 is compared on households with positive consumption, and inpatient spending in the dropped households is logged. That check was not run on the real file.

Effect on primary analysis: None. The gamma model, the cells and the covariates are unchanged.

Effect on sensitivity analysis: None. The copy rules are unchanged.

---

## 13 December 2026, implementation consistency, empirical status, and what the literature supports

Decision: Align the version 3 plan, the implementation report, and the superseded project note on three points. Do not compute a new estimate to do it.

Implementation consistency. The plan’s framing no longer says that private care costs more, that illnesses do the damage, or that RQ6 prices a rupee of public money. Those phrases misstate the estimands. The plan now matches the report: adjusted private–public differences; illnesses that carry a large inpatient share or a medicines-heavy bill; a cost equal to household spending removed. RQ5 no longer says “rare” or “steady”, because concentration was removed from the classification. The earlier project note (`HIES_2024_25_OOPE_Project_Implementation.md`) is marked superseded. Its title, its narrower contribution sentence, and the Belotti two-part model are not the current design. The Commonwealth Fund profile is not a citation. Ambade et al. (2022) are cited for component shares. Ram (2019) is cited for the Indian hospitalisation-gap decomposition. The uncited claim that machine-learning prediction of catastrophic spending is already established for China, Korea, Vietnam and Turkey is removed until search line (d) is run.

Empirical evidence. It is preliminary and incomplete. Estimated on the real files: the file build, the design, the consumption checks, the copy scan, and the gamma-log model for the total gap. Those gamma outputs were seen before registration and do not answer the six questions. Not estimated: RQ1, RQ2, the item decomposition, RQ4, RQ5, RQ6, and the sensitivities. The report’s status line, results opening, and conclusion say so.

Literature. Section 2.1 of the report now states, for each question, which published study supports asking it and which estimate that study does not replace. The contribution sentence stays provisional until the six database lines are run.

No research-question script was run on the real files for this entry.

Effect on primary analysis: None. The gamma model, the cells and the covariates are unchanged.

Effect on sensitivity analysis: None. The copy rules and the classification cut-offs are unchanged.

---

## 13 December 2026, reading of the estimates already computed

Decision: Write the pattern in the gamma table, the copy scan and the cell counts into the report (Section 5.8) and into the plan, so the paper states what those estimates can be used for. Do not run a research-question script to produce the reading.

The reading, from numbers already on the record:

- The eight pre-specified cells do not share a sign or a ratio. Outpatient ratios of adjusted means run from 1.05 to 1.80. Inpatient ratios run from 0.47 to 1.83.
- For outpatient high blood pressure, diabetes and heart disease, 81, 77 and 84 percent of the rounded raw gaps remain after adjustment (4,763/5,868, 9,989/13,002, 12,975/15,488).
- Inpatient heart disease: the adjusted gap is about 11 percent larger than the raw gap (49,305/44,540), and the interval runs from Rs 9,510 to Rs 89,100.
- Inpatient stroke: 66 percent of the absolute raw gap remains (20,668/31,280), the interval lies below zero, and copied groups are 28.7 percent of the private weight. The collapsed estimate has not been run.
- The liver or kidney inpatient unit 29314028 moves that gap by 0.53 of a standard error. No pre-specified cell has a unit at one standard error. The file-wide scan is what found the copied bills.
- Unweighted inpatient records are 121 of 2,667 high-blood-pressure inpatient-plus-outpatient records (4.5 percent) and 275 of 529 stroke records (52.0 percent). These are record counts, not spending shares.
- Data-report section 9.1 means and medians stay a file description. They are not design-weighted and not an RQ5 output. The data-report figure of about 10.9 percent of households at or above 10 percent of balance-sheet consumption is not this paper’s catastrophic rate.

The cells and the covariates stay frozen. The stroke sign is not a reason to drop the cell.

No research-question script was run on the real files for this entry.

Effect on primary analysis: None.

Effect on sensitivity analysis: None.

Superseded in part by 13 December 2026, fact recheck of the claims in the reading. The range of point ratios is not the interval result. The file-wide scan found the copies beyond unit 29314028. The influence table is what showed that unit.

---

## 13 December 2026, fact recheck of the claims in the reading

Decision: Correct three readings that the cell file and the master file do not support. Do not run a research-question script.

The rupee-gap interval and the ratio interval are different objects. Both exclude the null for outpatient high blood pressure (ratio interval 1.43 to 1.85), outpatient diabetes (1.48 to 1.99) and outpatient heart disease (1.41 to 2.02), and both exclude it for inpatient stroke (0.19 to 0.75). For outpatient stroke and inpatient heart disease, the rupee-gap interval excludes zero and the ratio interval includes 1 (0.80 to 2.81, and 0.94 to 2.72). Inpatient diabetes, descriptive only, has the same split (ratio interval 0.89 to 3.25). Source: `04_tables/rq3_glm_cells.csv`.

The figures 77, 81 and 84 percent are 4,763/5,868, 9,989/13,002 and 12,975/15,488. They are ratios of the rounded point estimates. They are not a confidence interval.

The influence table showed 34 liver or kidney inpatient records in unit 29314028, at 0.53 of a standard error. A rule that drops a unit only at one standard error would have kept it. The file-wide scan found the copies in the other units. Recomputed on the master file: copied groups are 50 of 246 private liver or kidney inpatient records, 21.1 percent of that private weight, and 89 of 233 private stroke inpatient records, 28.7 percent of that private weight. The public side of both cells has none. The 34-record unit is seven households, each with one bill, provider code 1 and no facility charge; 29 rows are in groups of three or more, four are in pairs, and one is a woman aged 55. Sixteen of the 34 are under 18.

The largest absolute difference between the R cell gaps and the Python cell gaps is Rs 0.101, on inpatient stroke. The earlier ceiling of Rs 0.12 was true and is now stated as at most Rs 0.10. The weighted standard deviation in the 8,115-record domain recomputes as Rs 54,442. Decile 4 is 2.0 standard errors from zero and decile 6 is 2.3. The outlet file has 383 rows: 15, 125 and 243, of which 237 have a doctor fee and no facility charge.

The data-report illness means match an unweighted calculation on the master file. High blood pressure is the exception in the count: the master has 2,896 records and an unweighted mean of Rs 10,842; the data report prints Rs 10,839 on 2,897 episodes. The medians match. Those figures remain a file description, not a design-weighted estimate.

No research-question script was run.

Effect on primary analysis: None. The gamma model, the cells and the covariates are unchanged.

Effect on sensitivity analysis: None.

---

## 13 December 2026, folder layout

Decision: Keep one project folder, `HIES_OOPE_2024_25`, and move files that are not part of this analysis into `archive/`.

Python scripts are in `01_code/python`. Stata do-files are in `01_code/stata`. The synthetic-data script is in `01_code/tests`. The plan, the implementation report, and the data report are in `08_manuscript`. Questionnaires are in `00_raw/questionnaires`. The coding scheme and the published tables are in `00_raw/published_tables`.

`oope_config.py`, `run_premodel.py`, and `rq3_glm.R` now find the project root two folders above the script. `00_master.do` points `CODE` at `01_code/stata`. Decorative comment rules were removed from the scripts. The commands and the estimates were not changed.

No research-question script was run.

Effect on primary analysis: None.

Effect on sensitivity analysis: None.

---

## 13 December 2026, depth within the six questions

Decision: Specify additional checks inside the six questions. Do not add a question. Do not add a primary machine-learning algorithm. Do not run a research-question script.

The primary estimators stay as they were. The gamma-log model remains the model for the total gap. Gradient boosting remains the primary decomposition. The targeting models keep their fixed hyperparameters. Shock remains an inpatient share of at least 50 percent, and drain remains medicines of at least 70 percent with at least 80 percent of spending outside inpatient care. Scenarios S1–S8 at full removal remain the primary policy table. The eight cells and the covariates stay frozen.

Section 14 of the plan records the gates and the additions: ten cross-fitting partitions with median aggregation and averaged influence functions; nuisance-model checks including a two-part model; a clipping grid and an overlap-weighted contrast only for a flagged cell; a benchmark of the robustness value against quintile, age, province and urban or rural; rupee gaps as the decomposition, with shares suppressed when the net gap is within two standard errors of zero; operational targeting metrics, recalibration, subgroup checks, 1,000 fixed-prediction replicates and 200 refit replicates; a 27-combination class grid and a class bootstrap; overshoot; equal allocation of copied bills (10d); partial reimbursement and two common removed-spending budgets; a benefit-responsive score that is a label from the static simulation, not a programme effect; paired scenario ranks; agreement of the two health numerators; and a Monte Carlo module that is not yet written.

The constants are in `oope_config.py`. The fixed-prediction bootstrap count in `rq4_targeting.py` and `validate_eval.py` now reads `N_BOOT_FIXED` (1,000). The decomposition script does not yet loop over the ten seeds. No estimate was computed.

The copied-bill note remains unsent. Sending it is a gate. A reply is not.

Effect on primary analysis: None. Nothing new was estimated.

Effect on sensitivity analysis: The checks above are now part of the registered plan. They have not been run.

---

## 13 December 2026, aggregation, overlap, folds, 10d and budgets

Decision: Make five rules explicit, implement them, and test them on synthetic data. Do not open the real analysis file.

The reported decomposition is the average of the partition scores. Those averages add across components. The median of the ten totals is a robustness figure. The interval uses the averaged scores. The standard deviation of the ten totals is reported beside the interval and is not turned into a standard error.

A cell is flagged for the overlap-weighted contrast when the clipped share exceeds 0.05, the effective sample size is below 50, the effective sample size in either sector is below 30, the weighted central 90 percent of the two propensities do not overlap, or a weighted standardised difference exceeds 0.10. The contrast is a different population.

A refit bootstrap assigns the fold from the original sampling unit. Copies of a unit stay in that fold.

Version 10d divides the groups that 10b collapses, and no others. Household component totals must match. Person counts need not.

The reimbursement share is min(1, B/C). Unused budget is reported. A benefit that cannot absorb B is not an equal-spend comparison. The primary bootstrap holds B fixed at the full-sample costs of S1 and S6. A sensitivity recomputes B inside each replicate.

`test_invariants.py` passed. A short Monte Carlo, 80 replicates for M1 and M9 and 30 for the other conditions, is in `06_logs/synthetic/`. It is not the registered size and not an estimate for Pakistan. M1 coverage was 0.96 and M9 coverage was 0.95. M4 and M6, the two badly misspecified conditions, did not cover. The largest 10d household-total gap on the copied-bill draws was numerical noise. The research-question scripts still exit unless `HIES_UNLOCK_REAL=1`.

Effect on primary analysis: None.

Effect on sensitivity analysis: The rules are now in code. They have not been applied to the survey file.

---

## 13 December 2026, 10d wording, bootstrap weights, and acceptance checks

Decision: Freeze the methodological scope. Clarify two specifications. Do not add a question, an estimator, or a model family. Do not open the survey file.

Version 10d allocates every group that 10b collapses, and that includes flu. There is no flu exemption on 10d. The pairs added by 10c are not divided. The household reconciliation test now includes a flu group and a pair.

The bootstrap draws units with replacement inside strata. A singleton is kept once and is not rescaled. Otherwise the replicate weight is m × n / (n − 1) times the original weight. Denominators are recomputed from those weights. The fold map is fixed before the replicates. Redrawing folds inside a replicate is not the registered procedure.

`test_invariants.py` passed. It includes the Python comparison with R survey 4.2-1 on a synthetic design, and it confirms the five research-question scripts exit when the unlock flag is absent. The Monte Carlo log now carries the standard error of the coverage rate. M4 and M6 remain in that log as estimator failures.

Effect on primary analysis: None.

Effect on sensitivity analysis: None on the survey file.

---

## 13 December 2026, Rao–Wu draw size

Decision: Draw n − 1 primary sampling units with replacement in a stratum of n, not n. Keep the multiplier m × n / (n − 1). Do not open the survey file.

Drawing n units and then applying that multiplier makes the expected replicate weight n / (n − 1) times the original weight. Drawing n − 1 units makes the scale factors in the stratum add to n, so the expected scale is 1. A singleton is still kept once, with its original weight.

The acceptance checks now require the draw count, the sum of the scale factors, a common scale for every record in a unit, and the mean of the replicate weight totals across 4,000 draws. They passed. No bootstrap percentile file had been written, so there was nothing of that kind to recompute. The Monte Carlo in `06_logs/synthetic/` uses the Taylor standard error from `svy.py`. It does not use these replicate weights, and it was not rerun.

Effect on primary analysis: None.

Effect on sensitivity analysis: None on the survey file. The bootstrap that has not yet been run will use the corrected draw.
