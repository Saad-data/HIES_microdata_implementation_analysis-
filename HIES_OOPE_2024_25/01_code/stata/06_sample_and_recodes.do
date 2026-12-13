* Step 7. Analysis samples, skip-logic audits, plausibility flags, covariates.
* Changes from the previous version (review 20 Oct 2026):
*   C5  skip-logic audits
*   C7  plausibility flags limited to sex-impossible rows and two narrow age rules
*   F4  age bands
use "$DERIVED/master_health.dta", clear

gen primary_sample = inlist(care_path, 1, 2) & !missing(disease)
gen selfmed_sample = (care_path == 4 & !missing(disease))

tab primary_sample
tab selfmed_sample
tab care_path, missing

* C5. Skip-logic audits. Each count should be zero or explained.
display as text "Illness pathway (1, 2, 4) with blank illness:"
count if inlist(care_path, 1, 2, 4) & missing(disease)
display as text "Unrelated-to-illness rows with an illness code (HE06 not asked):"
count if care_path == 3 & !missing(disease)
display as text "Illness rows with an unrelated-visit reason (HE07):"
count if care_path != 3 & !missing(s3dq07)
display as text "Inpatient or outpatient rows with a blank provider:"
count if inlist(care_path, 1, 2) & missing(s3dq05)
display as text "Inpatient rows at pharmacy/shop, LHV or LHW:"
count if care_path == 1 & inlist(s3dq05, 4, 9, 10)
tab s3dq05 care_path, missing
capture confirm variable s3dq01
if !_rc {
    display as text "Rows from households that answered HE01 = 2 (no illness) but carry an illness pathway:"
    count if s3dq01 == 2 & care_path != 3
}

* C7. Plausibility flags. Primary analysis keeps every row.
* Childhood diabetes, heart disease and cancer are real; they are not flagged.
gen byte flag_sex_impossible = (s1aq03 == 1) & ///
    (disease == 22 | inlist(s3dq07, 1, 6))
gen byte flag_inspect_age = (disease == 21 & s1aq51 < 10) | ///
                            (disease == 12 & s1aq51 < 5)
tab flag_sex_impossible
tab flag_inspect_age
list hhcode s3dq03 s1aq51 s1aq03 disease s3dq07 s3dq05 care_path oope_total ///
    if flag_sex_impossible == 1 | flag_inspect_age == 1, abbreviate(20)

* Sensitivity sample: excludes flagged rows after inspection.
gen byte sens_plausible = (flag_sex_impossible == 0 & flag_inspect_age == 0)

* F4. Age bands (replace linear age in all models).
recode s1aq51 (0/4 = 1 "0-4") (5/14 = 2 "5-14") (15/29 = 3 "15-29") ///
              (30/44 = 4 "30-44") (45/59 = 5 "45-59") (60/max = 6 "60+"), ///
              gen(ageband)

* focal is created after the cell audit (08) and the SAP freeze; see the review, F5.

save "$DERIVED/master_health.dta", replace
