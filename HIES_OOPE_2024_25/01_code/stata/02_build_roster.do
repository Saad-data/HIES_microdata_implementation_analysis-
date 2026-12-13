* Step 2. Person file.
* Changes from the previous version (review 20 Oct 2026):
*   C1  identifier storage types are checked; hhcode = prcode*1000 + hhno is checked
*   C2  ICT flag added from prcode position I
use "$RAW/stata/plist_roster.dta", clear

* prcode is 8 digits and fits in long. hhcode is 11 digits and does not:
* Stata long stops at 2,147,483,647.
local tpr : type prcode
if !inlist("`tpr'", "long", "double") & substr("`tpr'", 1, 3) != "str" {
    display as error "prcode is stored as `tpr'. Recast before any merge."
    exit 459
}
local thh : type hhcode
if "`thh'" != "double" & substr("`thh'", 1, 3) != "str" {
    display as error "hhcode is stored as `thh'. An 11-digit code must be double or string."
    exit 459
}

* This release stores an 11-digit household code: 8-digit PSU plus a
* household number of up to 3 digits. prcode*100 + hhno matches no household.
capture confirm numeric variable hhcode hhno
if !_rc {
    assert hhcode == prcode * 1000 + hhno
}
else {
    display as text "hhcode or hhno is not numeric; household-code check skipped."
}

gen usual_member = (s1aq10 == 1) if !missing(s1aq10)

* Cover page: province/region, stratum, urban/rural, quarter, PSU.
* Positions I-III stratum, IV urban/rural, V quarter, VI-VIII PSU within stratum.
assert !missing(prcode)
gen str8 pr8 = string(prcode, "%08.0f")
assert strlen(pr8) == 8
gen pbs_stratum     = real(substr(pr8, 1, 3))
gen encoded_region  = real(substr(pr8, 4, 1))
gen encoded_quarter = real(substr(pr8, 5, 1))
gen byte ict        = (substr(pr8, 1, 1) == "6")
assert encoded_region == region
assert encoded_quarter == quater
assert province == 2 if ict == 1
drop pr8

preserve
    keep if usual_member == 1
    gen one = 1
    collapse (sum) hhsize = one, by(hhcode)
    save "$WORK/hhsize.dta", replace
restore

* All listed persons, for the PBS quintile test in 09.
preserve
    gen one = 1
    collapse (sum) hhsize_all = one, by(hhcode)
    save "$WORK/hhsize_all.dta", replace
restore

keep hhcode idc prcode province region quater weight ict ///
     pbs_stratum encoded_region encoded_quarter ///
     s1aq02 s1aq03 s1aq04 s1aq51 s1aq06 s1aq10 usual_member
rename idc s3dq03
rename quater quarter
isid hhcode s3dq03

merge m:1 hhcode using "$WORK/hhsize.dta"
assert _merge == 3
drop _merge

save "$WORK/roster_person.dta", replace
