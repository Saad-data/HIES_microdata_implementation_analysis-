# HIES 2024–25 OOPE Project Implementation

**Superseded.** This file is the earlier project note. The current plan is `HIES_2024_25_OOPE_Implementation_v2.md` (version 3). The current account of what has been estimated is `HIES_OOPE_2024_25/HIES_2024_25_OOPE_Implementation_Report.md`. Where this file disagrees with those two, those two govern. The title below, the narrower contribution sentence, and the Belotti two-part model are not the current design. The empirical evidence in the current report is preliminary and incomplete.

## Working title
**Where Does the Financial Burden Come From? Disease-, Provider-, and Care-Pathway Differences in the Composition of Out-of-Pocket Healthcare Expenditure in Pakistan: Evidence from HIES 2024–25**

## 1. Project objective

Main question:

> For explicitly identified diseases in Pakistan, how do the **amount and composition** of out-of-pocket healthcare expenditure (OOPE) vary by **provider sector** and **care pathway**?

Primary analytical structure:

`Disease × Provider × Care Pathway × Expenditure Component`

Primary unit of analysis: **person–disease–provider expenditure record during the previous 12 months**.

In this release that unit is almost one row per person. Of 113,063 people with a non-missing person id, 113,061 have one Section 3D row and two have two rows. Nobody with diabetes or hypertension has a second illness on the file, and none of those 5,382 people also has a flu or fever row. `ino` is 2 on 38 rows, but those rows are still the person's only row, so `ino` is not a count of stacked illnesses. No person–disease–provider key appears under two care types. Methods must say that interviewers recorded one main illness and one provider per sick person. A hypertension record is the spending of a person whose main reported illness was hypertension. That record may include other care, or it may leave it out. Named-disease comparisons still work. Two chronic conditions in the same person cannot be described.

### Novelty guardrail

Existing literature already covers:
- public/private and inpatient/outpatient OOPE in Pakistan (Khalid et al., 2021, and the 2021 correction);
- hypertension/diabetes medication burden and CHE (Datta et al., 2019);
- socioeconomic inequality in OOPE/CHE (Zubair et al., 2024; Bashir, Kishwar, Nasir and Ali, 2024);
- disease-related OOPE using HIES 2018–19 (Naz & Sriram, 2024);
- a disease-group × provider × inpatient/outpatient × component decomposition for India (Ambade et al., 2022, JAMA Network Open).

Therefore do **not** claim that disease-specific OOPE, public/private differences, medicine burden, or CHE are individually new. Do **not** claim that a component decomposition by disease and provider is new outside Pakistan.

Use, until the formal search is finished:

> We found no nationally representative Pakistani study that estimated out-of-pocket spending for named illnesses jointly by provider sector, care pathway and itemised expenditure component. A comparable decomposition exists for India (Ambade et al., 2022) at the level of broad disease groups.

Keep “in Pakistan” in that sentence. The formal PubMed/Scopus/Web of Science search is still required, and it needs a search line that is not restricted to Pakistan.

---

## 2. Literature basis for the methods

1. **Khalid et al. 2021, BMC Health Services Research**  
   DOI: `10.1186/s12913-021-06170-4`  
   Supports public/private classification, inpatient/outpatient analysis, expenditure composition, survey weighting, and GLM with log link + gamma family for skewed positive OOPE.

2. **Datta et al. 2019, International Journal for Equity in Health**  
   DOI: `10.1186/s12939-018-0906-x`  
   Shows hypertension/diabetes medication burden is already established in Pakistan.

3. **Naz & Sriram 2024, BMC Public Health**  
   DOI: `10.1186/s12889-024-18320-4`  
   Shows HIES can support disease-related OOPE analysis and quantile regression.

4. **Zubair et al. 2024, BMC Health Services Research**  
   DOI: `10.1186/s12913-024-11203-9`  
   Shows inequality/CHE is already well studied.

5. **Manning & Mullahy 2001, Journal of Health Economics**  
   DOI: `10.1016/S0167-6296(01)00086-8`  
   Supports model selection for skewed healthcare expenditure.

6. **Belotti et al. 2015, The Stata Journal**  
   DOI: `10.1177/1536867X1501500102`  
   Supports two-part models for semicontinuous expenditure components with many zeros.

7. Use **STROBE** for reporting the cross-sectional study and **PRISMA-S** for documenting the novelty-search strategy.

---

## 3. Required HIES files

From `Out-of-Pocket-Health-Exp-Balance-sheet.rar`:
- `sec_3d_outofpockethealthexp.dta`
- `balancesheet.dta`

From `Stata-data-1.zip`:
- `plist_roster.dta`
- `section_info.dta`
- `weight.dta`
- `sec_2ab_education.dta`

Supporting:
- male/female English questionnaires;
- HIES 2024–25 manual;
- geography coding workbook;
- `TABLE_14-1.xls`;
- `TABLE_21-1.xls`.

Known variables from the current HIES report:
- `hhcode` household ID;
- `idc` roster person ID;
- `s3dq03` health-record person ID;
- `prcode` PSU;
- `weight` sampling weight;
- `s3dq04` care type;
- `s3dq05` provider;
- `s3dq06` illness;
- `s3dq08`–`s3dq18` cost components;
- `s3dq19` total OOPE.

**Do not finalize survey inference until the exact stratum variable/derivation is verified from PBS documentation/raw data.**

---

## 4. Project folders

```text
HIES_OOPE_2024_25/
├── 00_raw/
├── 01_code/
├── 02_work/
├── 03_derived/
├── 04_tables/
├── 05_figures/
├── 06_logs/
├── 07_literature/
└── 08_manuscript/
```

Never edit `00_raw`.

Recommended scripts:

```text
00_master.do
01_inventory.do
02_build_roster.do
03_build_health.do
04_merge_master.do
05_quality_control.do
06_sample_and_recodes.do
07_survey_design.do
08_descriptives.do
09_primary_glm.do
10_component_models.do
11_gap_decomposition.do
12_sensitivity.do
13_export.do
```

---

## 5. Master Stata script

```stata
version 18
clear all
set more off
capture log close

global ROOT "C:/YOUR_PATH/HIES_OOPE_2024_25"
global RAW "$ROOT/00_raw"
global CODE "$ROOT/01_code"
global WORK "$ROOT/02_work"
global DERIVED "$ROOT/03_derived"
global TABLES "$ROOT/04_tables"
global FIGURES "$ROOT/05_figures"
global LOGS "$ROOT/06_logs"

log using "$LOGS/master.log", replace text

do "$CODE/01_inventory.do"
do "$CODE/02_build_roster.do"
do "$CODE/03_build_health.do"
do "$CODE/04_merge_master.do"
do "$CODE/05_quality_control.do"
do "$CODE/06_sample_and_recodes.do"
do "$CODE/07_survey_design.do"
do "$CODE/08_descriptives.do"
do "$CODE/09_primary_glm.do"
do "$CODE/10_component_models.do"
do "$CODE/11_gap_decomposition.do"
do "$CODE/12_sensitivity.do"
do "$CODE/13_export.do"

log close
```

---

## 6. Step 1 — Inventory and verify raw variables

```stata
use "$RAW/health_balance/sec_3d_outofpockethealthexp.dta", clear
describe
count
codebook hhcode s3dq03 s3dq04 s3dq05 s3dq06 s3dq19
tab s3dq04, missing
tab s3dq05, missing
tab s3dq06, missing
summarize s3dq08-s3dq19, detail

assert inlist(s3dq04,1,2,3,4) if !missing(s3dq04)
assert inrange(s3dq05,1,15) if !missing(s3dq05)
assert inrange(s3dq06,1,29) if !missing(s3dq06)

duplicates report hhcode s3dq03
duplicates report hhcode s3dq03 s3dq06 s3dq05 s3dq04
```

Repeat inventory for roster, balance sheet, section info and weight files.  
If labels/names differ from documentation, stop and verify against questionnaire/manual before proceeding.

---

## 7. Step 2 — Build roster-person file

```stata
use "$RAW/stata/plist_roster.dta", clear

gen usual_member = (s1aq10==1) if !missing(s1aq10)

preserve
    keep if usual_member==1
    gen one=1
    collapse (sum) hhsize=one, by(hhcode)
    save "$WORK/hhsize.dta", replace
restore

keep hhcode idc prcode province region weight ///
     s1aq02 s1aq03 s1aq04 s1aq51 s1aq06 s1aq10

rename idc s3dq03
isid hhcode s3dq03

merge m:1 hhcode using "$WORK/hhsize.dta"
assert _merge==3
drop _merge

save "$WORK/roster_person.dta", replace
```

---

## 8. Step 3 — Recode the Section 3D health file

```stata
use "$RAW/health_balance/sec_3d_outofpockethealthexp.dta", clear

rename s3dq19 oope_total

gen care_path=s3dq04
label define carelbl 1 "Inpatient" 2 "Outpatient" ///
    3 "Unrelated to illness" 4 "Self-medication"
label values care_path carelbl

gen provider_sector=.
replace provider_sector=1 if inrange(s3dq05,1,6)
replace provider_sector=0 if inrange(s3dq05,7,15)
label define sectorlbl 0 "Public" 1 "Private"
label values provider_sector sectorlbl

gen disease=s3dq06

rename s3dq08 c_transport
rename s3dq09 c_admission
rename s3dq10 c_doctor
rename s3dq11 c_medicine
rename s3dq12 c_supplies
rename s3dq13 c_durables
rename s3dq14 c_diagnostics
rename s3dq15 c_room
rename s3dq16 c_surgery
rename s3dq17 c_attendant
rename s3dq18 c_other

save "$WORK/health_recoded.dta", replace
```

Keep the original 15 provider codes for secondary analysis.

---

## 9. Step 4 — Merge health, roster and household files

```stata
use "$WORK/health_recoded.dta", clear

merge m:1 hhcode s3dq03 using "$WORK/roster_person.dta"
tab _merge
preserve
    keep if _merge!=3
    save "$WORK/unmatched_health_roster.dta", replace
restore
keep if _merge==3
drop _merge

merge m:1 hhcode using "$RAW/health_balance/balancesheet.dta"
tab _merge
drop _merge

merge m:1 hhcode using "$RAW/stata/section_info.dta"
tab _merge
drop _merge

save "$DERIVED/master_health.dta", replace
```

Do not silently delete unmatched records; audit them first.

---

## 10. Step 5 — Component-total reconciliation

Do not assume the itemized components always equal total OOPE.

```stata
use "$DERIVED/master_health.dta", clear

egen component_sum=rowtotal( ///
    c_transport c_admission c_doctor c_medicine ///
    c_supplies c_durables c_diagnostics c_room ///
    c_surgery c_attendant c_other )

gen unallocated=oope_total-component_sum

gen fully_itemized=(abs(unallocated)<0.01) ///
    if !missing(oope_total,component_sum)

gen has_unallocated=(unallocated>0.01) if !missing(unallocated)
gen inconsistent_total=(unallocated< -0.01) if !missing(unallocated)

tab fully_itemized
tab has_unallocated
tab inconsistent_total

preserve
    keep if inconsistent_total==1
    save "$WORK/component_inconsistencies.dta", replace
restore
```

Primary rules:
- use `oope_total` as the total-outcome variable;
- retain positive `unallocated` as an explicit decomposition category;
- investigate negative residuals;
- do not force percentages to 100% by arbitrary rescaling.

---

## 11. Step 6 — Data-quality checks

```stata
summarize oope_total, detail

gsort -oope_total
list hhcode s3dq03 disease care_path s3dq05 oope_total in 1/100

list hhcode s3dq03 s1aq51 disease s3dq05 care_path oope_total ///
    if disease==21 & s1aq51<15
```

Diseases are **survey-reported reasons for care**, not clinically verified diagnoses.

Primary analysis should retain valid high-cost observations. Any upper-tail treatment belongs in sensitivity analysis.

---

## 12. Step 7 — Define analysis samples

Pakistan precedent supports separating formal care from self-medication.

```stata
gen primary_sample=inlist(care_path,1,2) & !missing(disease)
gen selfmed_sample=(care_path==4 & !missing(disease))
```

Primary:
- inpatient;
- outpatient;
- illness-related.

Secondary:
- self-medication.

Exclude `care_path=3` from disease analyses because it is explicitly unrelated to illness.

---

## 13. Step 8 — Cell-size audit before choosing focal diseases

```stata
preserve
keep if primary_sample==1
contract disease provider_sector care_path
sort disease provider_sector care_path
export excel using "$TABLES/cell_size_audit.xlsx", ///
    firstrow(variables) replace
restore
```

Choose focal diseases **before hypothesis testing**, based on:
1. overall N;
2. public/private cell N;
3. inpatient/outpatient cell N;
4. scientific importance;
5. precision of survey-weighted estimates.

Likely candidates from the current report:
- high blood pressure;
- diabetes;
- heart disease;
- liver/kidney disease;
- possibly stroke if cells permit.

Keep sparse but important diseases such as cancer in descriptive analysis.

---

## 14. Step 9 — Socioeconomic measure

Candidate consumption denominator from the balance sheet:

```stata
gen pc_consumption=z/hhsize if z>0 & hhsize>0
summarize pc_consumption, detail
```

Before final quintiles:
- verify construction/annualization of `z` in the PBS manual;
- verify PBS official quintile definition;
- compare with `TABLE_14-1.xls`;
- only then freeze `cons_quintile`.

Do not invent PBS quintile cut-offs.

Primary adjustment variables:
- age;
- sex;
- household size;
- consumption quintile;
- province;
- urban/rural;
- survey quarter/time.

Education may be added in an extended model if coverage is suitable.

---

## 15. Step 10 — Survey design

Known:
- `prcode` = PSU;
- `weight` = sampling weight.

Unknown until verified:
- exact final stratum variable/derivation.

```stata
codebook prcode weight province region

* ONLY AFTER PBS stratum verification:
* svyset prcode [pweight=weight], strata(STRATUM_VAR)
* svydescribe
```

Do not publish national inference using only unweighted statistics.

---

## 16. Step 11 — Descriptive analysis

Main descriptive outputs:
1. disease frequency;
2. public/private share;
3. inpatient/outpatient share;
4. weighted mean OOPE;
5. median/IQR;
6. component composition.

```stata
tab disease if primary_sample==1
tab disease provider_sector if primary_sample==1, row
tab disease care_path if primary_sample==1, row

* after final svyset:
svy, subpop(if primary_sample==1): mean oope_total, over(disease)
```

### Component shares

Use **ratio of weighted sums**, not mean individual shares.

```stata
preserve
keep if primary_sample==1

gen w_total=weight*oope_total
gen w_med=weight*c_medicine
gen w_doc=weight*c_doctor
gen w_diag=weight*c_diagnostics
gen w_trans=weight*c_transport
gen w_surg=weight*c_surgery
gen w_unalloc=weight*max(unallocated,0)

collapse (sum) w_total w_med w_doc w_diag w_trans w_surg w_unalloc, ///
    by(disease provider_sector care_path)

gen medicine_share=100*w_med/w_total
gen doctor_share=100*w_doc/w_total
gen diagnostic_share=100*w_diag/w_total
gen transport_share=100*w_trans/w_total
gen surgery_share=100*w_surg/w_total
gen unallocated_share=100*w_unalloc/w_total

export excel using "$TABLES/component_shares.xlsx", ///
    firstrow(variables) replace
restore
```

---

## 17. Step 12 — Primary total-OOPE regression

A gamma-log GLM is literature-supported and used in the closest Pakistan study, but verify the variance structure before freezing the family.

```stata
svy, subpop(if primary_sample==1): ///
    glm oope_total ///
        i.disease##i.provider_sector##i.care_path ///
        c.s1aq51 i.s1aq03 c.hhsize ///
        i.cons_quintile i.province i.region i.quarter, ///
        family(gamma) link(log)
```

Run a modified Park-style variance diagnostic before treating gamma as final.

### Main novelty test

```stata
testparm i.disease#i.provider_sector#i.care_path
```

If the three-way interaction is too sparse/unstable:
- retain `disease × provider`;
- retain `disease × care`;
- run pathway-stratified models.

Do not simplify only because a p-value is >0.05.

### Report adjusted predictions

```stata
margins disease#provider_sector#care_path, predict(mu)
marginsplot
```

Headline results should be adjusted predicted PKR expenditure with 95% CI, not a wall of interaction coefficients.

---

## 18. Step 13 — Component-specific two-part models

For components with many zeros:

\[
E(C)=P(C>0)	imes E(C|C>0)
\]

Example: diagnostics.

```stata
gen pos_diagnostics=(c_diagnostics>0) if !missing(c_diagnostics)

svy, subpop(if primary_sample==1): ///
    logistic pos_diagnostics ///
        i.disease##i.provider_sector##i.care_path ///
        c.s1aq51 i.s1aq03 c.hhsize ///
        i.cons_quintile i.province i.region i.quarter

margins disease#provider_sector#care_path, predict(pr)

svy, subpop(if primary_sample==1 & c_diagnostics>0): ///
    glm c_diagnostics ///
        i.disease##i.provider_sector##i.care_path ///
        c.s1aq51 i.s1aq03 c.hhsize ///
        i.cons_quintile i.province i.region i.quarter, ///
        family(gamma) link(log)

margins disease#provider_sector#care_path, predict(mu)
```

Priority components:
- medicines;
- doctor/professional fees;
- diagnostics;
- transport;
- surgery.

For final unconditional predictions and CIs, combine both parts using a survey-compatible two-part implementation or a PSU bootstrap. `twopm` (Belotti et al., 2015) is the methodological reference, but survey-design preservation must be verified.

---

## 19. Step 14 — Public/private spending-gap decomposition

For each focal disease and pathway:

\[
\Delta Total =
E(OOPE|Private)-E(OOPE|Public)
\]

For each component:

\[
\Delta C_k =
E(C_k|Private)-E(C_k|Public)
\]

Contribution:

\[
Contribution_k =
rac{\Delta C_k}{\Delta Total}	imes100
\]

Only report contribution percentages when the denominator is meaningful.

Always include:
- total gap in PKR;
- component gaps in PKR;
- unallocated/lump-sum gap;
- 95% CI.

Negative contributions or totals >100% can occur when some components offset others; explain rather than suppress them.

---

## 20. Step 15 — Secondary self-medication analysis

Analyze `care_path=4` separately.

Potential focal comparisons:
- high blood pressure;
- diabetes;
- flu/fever;
- respiratory infections.

Questions:
- which diseases rely most on self-medication?
- how medicine-heavy is the spending?
- does self-medication differ by SES, province and urban/rural residence?

Do not infer causality.

---

## 21. Step 16 — Sensitivity analyses

Pre-specify:
1. detailed provider categories rather than binary public/private;
2. inpatient and outpatient models separately;
3. include self-medication;
4. exclude the 383 inpatient rows at a pharmacy, shop, or lady health worker;
5. exclude pre-specified implausible age–disease combinations;
6. upper-tail cost sensitivity while retaining all valid extremes in the primary model;
7. broad communicable/NCD/injury grouping as a comparison with older literature;
8. province and urban/rural stratified results where cell sizes permit.

Named-disease results remain primary because they carry the novelty.

---

## 22. Step 17 — Validation

Before manuscript submission:
- reproduce household/PSU/province counts;
- validate consumption ranking against `TABLE_14-1.xls`;
- compare aggregate health-spending patterns with `TABLE_21-1.xls`.

Important: Section 6 also contains health-consumption items. Do **not** add Section 6 expenditure to Section 3D unless PBS documentation proves they are non-overlapping measures.

---

## 23. Planned manuscript outputs

Main paper:
1. Figure 1 — sample flow;
2. Table 1 — sample characteristics;
3. Table 2 — disease × provider × pathway;
4. Figure 2 — OOPE by disease;
5. Figure 3 — component composition by disease;
6. Figure 4 — composition by disease and public/private provider;
7. Table 3 — adjusted total OOPE;
8. Figure 5 — adjusted disease × provider × pathway predictions;
9. Table 4 — component models;
10. Figure 6 — public/private OOPE gap decomposition.

Supplement:
- all 29 diseases;
- all 15 provider codes;
- self-medication;
- missingness;
- component-total reconciliation;
- age-disease audit;
- alternative provider/disease groupings;
- outlier sensitivity.

---

## 24. Language rules

Use:
- “associated with”;
- “differed by”;
- “adjusted predicted OOPE”;
- “survey-reported illness”;
- “accounted for X% of the observed/adjusted expenditure difference.”

Avoid:
- “caused”;
- “effect of private care” without causal identification;
- “clinically diagnosed hypertension”;
- “first ever” without formal search;
- “hypertension prevalence” from Section 3D.

---

## 25. Pre-model stopping checklist

Do not interpret the headline model until:

- [ ] novelty matrix completed;
- [ ] PubMed/Scopus/Web of Science search documented;
- [ ] latest PBS data version verified;
- [ ] health-to-roster linkage audited;
- [ ] balance sheet linked;
- [ ] provider/disease/pathway codes verified;
- [ ] component-total reconciliation complete;
- [ ] unmatched records reviewed;
- [ ] disease-age anomalies reviewed;
- [ ] cell-size table frozen;
- [ ] focal diseases selected without p-values;
- [ ] PSU, weight and stratum specification verified;
- [ ] consumption quintiles validated;
- [ ] primary covariates frozen;
- [ ] GLM family checked empirically;
- [ ] sensitivity analyses prespecified.

---

## 26. Implementation pipeline

```text
Literature novelty audit
        ↓
Official PBS raw files
        ↓
Inventory and variable verification
        ↓
Health Section 3D cleaning
        ↓
Roster + balance-sheet linkage
        ↓
Survey-design verification
        ↓
Component-total reconciliation
        ↓
Disease/provider/pathway recoding
        ↓
Cell-size audit
        ↓
Freeze analysis plan
        ↓
Survey-weighted descriptives
        ↓
Total-OOPE GLM
        ↓
Adjusted margins
        ↓
Component two-part models
        ↓
Public/private gap decomposition
        ↓
Self-medication analysis
        ↓
Sensitivity analyses
        ↓
PBS benchmark validation
        ↓
STROBE-compliant manuscript
```

---

## 27. Analysis decision log

Maintain `02_work/analysis_decision_log.md`.

```text
Date:
Decision:
Reason:
Evidence:
Was this decision made before or after model results were viewed?
Effect on primary analysis:
Effect on sensitivity analysis:
```

Record all changes to:
- focal diseases;
- provider grouping;
- survey-stratum construction;
- consumption quintiles;
- age-disease exclusions;
- handling of unallocated expenditure;
- outlier rules.

---

## 28. Novelty anchor

> Existing Pakistan studies establish that OOPE varies by provider, care setting, socioeconomic status and disease burden. The proposed HIES 2024–25 analysis asks a more granular question: **for a named disease, through which provider and care pathway is expenditure incurred, and which specific expenditure components account for the observed financial burden?**

Any analysis that does not strengthen this question should normally be moved to the supplement or a separate paper.
