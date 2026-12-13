* Step 5. Component reconciliation and cost audits.
* Changes from the previous version (review 20 Oct 2026):
*   F2  test whether a blank component behaves as a zero; switch $BLANK_AS_ZERO
*   F3  one composition rule for every row (unalloc_pos, scaled components)
use "$DERIVED/master_health.dta", clear

local comps c_transport c_admission c_doctor c_medicine c_supplies ///
            c_durables c_diagnostics c_room c_surgery c_attendant c_other

egen n_components_missing = rowmiss(`comps')
tab n_components_missing

* F2. Do blanks reconcile with HE19 when read as zero?
egen comp_sum_nb = rowtotal(`comps')
gen byte any_blank = (n_components_missing > 0)
gen byte blank_reconciles = (abs(oope_total - comp_sum_nb) < 0.5) if any_blank == 1
gen byte all_blank = (n_components_missing == 11)
quietly count if any_blank == 1 & all_blank == 0
local nb = r(N)
quietly count if blank_reconciles == 1 & all_blank == 0
local nr = r(N)
display as text "Rows with some (not all) components blank: `nb'"
display as text "Of these, HE19 equals the sum of the filled components: `nr'"
if `nb' > 0 display as text "Share reconciling: " %5.1f 100*`nr'/`nb' "%"
quietly count if all_blank == 1
display as text "Rows with every component blank (lump sum only): " r(N)

* Decision rule, recorded in 02_work/analysis_decision_log.md:
* if at least 95% of partly blank rows reconcile, set global BLANK_AS_ZERO 1 in 00_master.do.
* Rows with every component blank stay lump-sum records in both branches.
if "$BLANK_AS_ZERO" == "1" {
    foreach v of local comps {
        replace `v' = 0 if missing(`v') & all_blank == 0
    }
    display as text "Blank components set to zero (BLANK_AS_ZERO = 1)."
}
drop comp_sum_nb

egen n_components_missing2 = rowmiss(`comps')
gen complete_components = (n_components_missing2 == 0)
egen component_sum = rowtotal(`comps') if complete_components == 1

gen unallocated        = oope_total - component_sum if complete_components == 1
gen fully_itemized     = (abs(unallocated) < 0.5) if complete_components == 1
gen has_unallocated    = (unallocated >  0.5) if complete_components == 1
gen inconsistent_total = (unallocated < -0.5) if complete_components == 1
gen lump_sum_only      = (all_blank == 1)

tab fully_itemized, missing
tab has_unallocated, missing
tab inconsistent_total, missing
tab lump_sum_only
summarize unallocated, detail

* F3. Composition variables that add to HE19 on every row.
*   - complete rows: components as recorded; positive remainder -> unalloc_pos
*   - components above HE19: scaled down to HE19, flagged
*   - lump-sum-only rows, or rows still partly blank: whole HE19 is unallocated
gen double unalloc_pos = .
replace unalloc_pos = max(unallocated, 0) if complete_components == 1
replace unalloc_pos = oope_total if complete_components == 0

foreach v of local comps {
    gen double s_`v' = `v' if complete_components == 1
    replace s_`v' = `v' * oope_total / component_sum ///
        if inconsistent_total == 1 & component_sum > 0
    replace s_`v' = 0 if complete_components == 0
}
egen double s_check = rowtotal(s_c_* unalloc_pos)
assert abs(s_check - oope_total) < 1
drop s_check

preserve
    keep if inconsistent_total == 1
    save "$WORK/component_inconsistencies.dta", replace
restore
preserve
    keep if has_unallocated == 1
    save "$WORK/positive_unallocated_records.dta", replace
restore

summarize oope_total, detail
gsort -oope_total
list hhcode s3dq03 disease care_path s3dq05 oope_total in 1/20, abbreviate(20)

save "$DERIVED/master_health.dta", replace
