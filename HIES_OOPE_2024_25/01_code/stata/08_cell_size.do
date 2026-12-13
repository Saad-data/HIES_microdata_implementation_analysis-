* Step 8. Cell-size audit before any hypothesis test.
* Focal diseases are recorded in 02_work/analysis_decision_log.md.
* People, households, PSUs, and strata are design counts, not record counts.
use "$DERIVED/master_health.dta", clear
keep if primary_sample == 1
assert !missing(pbs_stratum, prcode, weight, oope_total)

gen double w_oope = weight * oope_total
collapse (count) records = oope_total ///
         (sum) weighted_records = weight w_oope = w_oope ///
         (median) unweighted_median_oope = oope_total, ///
         by(disease provider_sector care_path)
gen weighted_mean_oope = w_oope / weighted_records
drop w_oope
tempfile base
save `base'

use "$DERIVED/master_health.dta", clear
keep if primary_sample == 1
contract hhcode s3dq03 disease provider_sector care_path
collapse (count) people = hhcode, by(disease provider_sector care_path)
tempfile people
save `people'

use "$DERIVED/master_health.dta", clear
keep if primary_sample == 1
contract hhcode disease provider_sector care_path
collapse (count) households = hhcode, by(disease provider_sector care_path)
tempfile households
save `households'

use "$DERIVED/master_health.dta", clear
keep if primary_sample == 1
contract prcode disease provider_sector care_path
collapse (count) psus = prcode, by(disease provider_sector care_path)
tempfile psus
save `psus'

use "$DERIVED/master_health.dta", clear
keep if primary_sample == 1
contract pbs_stratum disease provider_sector care_path
collapse (count) strata = pbs_stratum, by(disease provider_sector care_path)

merge 1:1 disease provider_sector care_path using `base', assert(match) nogen
merge 1:1 disease provider_sector care_path using `people', assert(match) nogen
merge 1:1 disease provider_sector care_path using `households', assert(match) nogen
merge 1:1 disease provider_sector care_path using `psus', assert(match) nogen
sort disease provider_sector care_path
export excel using "$TABLES/cell_size_audit_stata.xlsx", ///
    firstrow(variables) replace
