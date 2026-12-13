* Step 10. Survey design.
* Changes from the previous version (review 20 Oct 2026):
*   C3  assert allows a blank memno
*   C6  svyset applied to the analysis file; singleunit(centered) as primary,
*       matching Shah, Alam & Asghar (Front Reprod Health 2026): 158 strata,
*       2,153 PSUs, 9 singleton strata, centred handling.
use "$WORK/roster_person.dta", clear

confirm variable pbs_stratum encoded_region encoded_quarter quarter region prcode weight
gen str8 pr8 = string(prcode, "%08.0f")
assert strlen(pr8) == 8
assert pbs_stratum == real(substr(pr8, 1, 3))
assert encoded_region == real(substr(pr8, 4, 1))
assert encoded_quarter == real(substr(pr8, 5, 1))
assert encoded_region == region
assert encoded_quarter == quarter
drop pr8

* Design on the full roster: the reference for strata, PSUs and singletons.
svyset prcode [pweight = weight], strata(pbs_stratum) singleunit(centered)
svydescribe, single

preserve
    contract pbs_stratum prcode
    contract pbs_stratum, freq(n_psu)
    count if n_psu == 1
    assert r(N) == 9
    count
    assert r(N) == 158
restore

use "$DERIVED/master_health.dta", clear
confirm variable pbs_stratum
assert memno == s3dq03 if !missing(memno) & id_conflict != 1
assert pbs_stratum == real(substr(string(prcode, "%08.0f"), 1, 3))

svyset prcode [pweight = weight], strata(pbs_stratum) singleunit(centered)
svydescribe
* Sensitivity: rerun headline estimates with singleunit(scaled).

save "$DERIVED/master_health_svy.dta", replace
