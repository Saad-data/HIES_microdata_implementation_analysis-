* Step 4. Link health, roster, balance sheet, and interview record.
* Changes from the previous version (review 20 Oct 2026):
*   C3  final assert allows a blank memno
*   C4  arbitration file. On this release, s3dq03 is the woman in every
*       sex-specific conflict that names two roster people, so the primary
*       link stays s3dq03. id_conflict is kept as a sensitivity flag.
use "$WORK/health_recoded.dta", clear

preserve
    keep hhcode s3dq03 prcode province region
    tempfile health_geo
    save `health_geo'
    use "$WORK/roster_person.dta", clear
    keep hhcode s3dq03 prcode province region
    rename prcode prcode_r
    rename province province_r
    rename region region_r
    merge 1:m hhcode s3dq03 using `health_geo'
    keep if _merge == 3
    assert prcode == prcode_r
    assert province == province_r
    assert region == region_r
restore

* Stata keeps the master's value when a non-key name exists on both sides.
local roster_vars quarter weight ict pbs_stratum encoded_region encoded_quarter ///
    s1aq02 s1aq03 s1aq04 s1aq51 s1aq06 s1aq10 usual_member hhsize
foreach v of local roster_vars {
    capture confirm variable `v'
    if !_rc {
        display as error "`v' already exists in Section 3D; drop or rename it before the merge."
        exit 110
    }
}

merge m:1 hhcode s3dq03 using "$WORK/roster_person.dta", keepusing(`roster_vars')
tab _merge

gen byte id_conflict = (_merge == 3 & memno != s3dq03 & !missing(memno, s3dq03))
count if id_conflict == 1
display as text "Rows where memno names a different roster person: " r(N)

preserve
    keep if _merge == 1
    gen str40 link_problem = "person_id_not_on_roster" if _merge == 1
    replace link_problem = "blank_person_id" if missing(s3dq03)
    replace link_problem = "person_id_disagrees_not_on_roster" ///
        if _merge == 1 & !missing(s3dq03) & memno != s3dq03
    gen str32 merge_status = "left_only" if _merge == 1
    drop _merge
    rename merge_status _merge
    save "$WORK/unmatched_health_roster.dta", replace
restore

* C4. Which identifier is right? Look up the person named by each ID.
* Rows that can only belong to a woman decide it: gynaecological illness (22),
* delivery (HE07 = 1) or antenatal check-up (HE07 = 6).
preserve
    keep if id_conflict == 1
    keep hhcode s3dq03 memno disease s3dq07 care_path s3dq05 oope_total
    gen long rowid = _n
    tempfile conflicts
    save `conflicts'

    use "$WORK/roster_person.dta", clear
    keep hhcode s3dq03 s1aq03 s1aq51
    tempfile who
    save `who'

    use `conflicts', clear
    merge m:1 hhcode s3dq03 using `who', keep(master match) nogen
    rename (s1aq03 s1aq51) (sex_by_s3dq03 age_by_s3dq03)

    rename s3dq03 s3dq03_recorded
    gen s3dq03 = memno
    merge m:1 hhcode s3dq03 using `who', keep(master match) nogen
    rename (s1aq03 s1aq51) (sex_by_memno age_by_memno)
    drop s3dq03
    rename s3dq03_recorded s3dq03

    gen byte female_only = (disease == 22) | inlist(s3dq07, 1, 6)
    display as text "Sex-specific conflict rows: rows = sex under s3dq03, columns = sex under memno"
    tab sex_by_s3dq03 sex_by_memno if female_only == 1, missing
    save "$WORK/id_conflict_arbitration.dta", replace
restore

keep if _merge == 3
drop _merge
assert memno == s3dq03 if !missing(memno) & id_conflict != 1
assert pbs_stratum == real(substr(string(prcode, "%08.0f"), 1, 3))

preserve
    keep hhcode prcode province region
    duplicates drop
    tempfile master_geo
    save `master_geo'
    use "$RAW/health_balance/balancesheet.dta", clear
    isid hhcode
    keep hhcode prcode province region
    rename prcode prcode_b
    rename province province_b
    rename region region_b
    merge 1:1 hhcode using `master_geo'
    count if _merge == 2
    assert r(N) == 0
    keep if _merge == 3
    assert prcode == prcode_b
    assert province == province_b
    assert region == region_b
restore

preserve
    use "$RAW/health_balance/balancesheet.dta", clear
    isid hhcode
    capture drop prcode province region hhno
    save "$WORK/balancesheet_tomerge.dta", replace
restore
merge m:1 hhcode using "$WORK/balancesheet_tomerge.dta"
tab _merge
* Balance-sheet households without a Section 3D row are expected (307).
drop if _merge == 2
assert _merge == 3
drop _merge

preserve
    keep hhcode prcode province region
    duplicates drop
    tempfile master_geo2
    save `master_geo2'
    use "$RAW/stata/section_info.dta", clear
    isid hhcode
    assert fstatus == 1
    keep hhcode prcode province region
    rename prcode prcode_i
    rename province province_i
    rename region region_i
    merge 1:1 hhcode using `master_geo2'
    count if _merge == 2
    assert r(N) == 0
    keep if _merge == 3
    assert prcode == prcode_i
    assert province == province_i
    assert region == region_i
restore

preserve
    use "$RAW/stata/section_info.dta", clear
    isid hhcode
    capture drop prcode hhno province region
    save "$WORK/section_info_tomerge.dta", replace
restore
merge m:1 hhcode using "$WORK/section_info_tomerge.dta"
tab _merge
drop if _merge == 2
assert _merge == 3
drop _merge

save "$DERIVED/master_health.dta", replace
