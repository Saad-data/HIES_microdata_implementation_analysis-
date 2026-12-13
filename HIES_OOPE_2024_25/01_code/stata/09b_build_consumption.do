* Step 9b. Household consumption from Section 6 part-total lines.
*
* Checked against sec_6a_consum_exp.dta on 20 October 2026:
*   pp is not the part identifier.
*   Part totals are itc 1000 (A), 2000 (B), 4000 (C), 5000 (D), 6000 (E).
*   Paid and consumed is v1 in every part. v1 of 1000 x 26, 2000 x 12 and
*   4000 x 12 reproduce the balance-sheet part totals. Part D does not:
*   v1 of 5000 equals sum_v1_5000_d for 18,373 of 30,112 households.
*   Unpaid consumption on the same lines is v2 + v3 + v4.
*   Health items are 61101, 61102, 62101, 62102, 62103 and 62104 (yearly).
*
* The paid rebuild is the gate. It does not match z for every household,
* so these aggregates are not the PBS consumption total. 09 still compares
* them with Table 2.
use "$RAW/stata/sec_6a_consum_exp.dta", clear

keep if inlist(itc, 1000, 2000, 4000, 5000)
gen double mult = 1
replace mult = 26 if itc == 1000
replace mult = 12 if inlist(itc, 2000, 4000)
gen double paid_ann = v1 * mult
egen double unpaid_ann = rowtotal(v2 v3 v4)
replace unpaid_ann = unpaid_ann * mult

collapse (sum) paid_ann unpaid_ann, by(hhcode)
tempfile parts
save `parts'

use "$RAW/stata/sec_6a_consum_exp.dta", clear
keep if inlist(itc, 61101, 61102, 62101, 62102, 62103, 62104)
egen double cons_health = rowtotal(v1 v2 v3 v4)
collapse (sum) cons_health, by(hhcode)
merge 1:1 hhcode using `parts', nogen
replace cons_health = 0 if missing(cons_health)
replace paid_ann = 0 if missing(paid_ann)
replace unpaid_ann = 0 if missing(unpaid_ann)

merge 1:1 hhcode using "$RAW/health_balance/balancesheet.dta", keepusing(z prcode)
assert _merge != 1
drop _merge
gen double z_rebuilt = paid_ann
gen double z_gap = z_rebuilt - z
count if abs(z_gap) > 1 & !missing(z)
display as text "Households whose rebuilt paid A-D differs from z by more than Rs 1: " r(N)
display as text "Gate not passed. Part D's stored total is not the balance-sheet part D for every household."

gen double cons_total = paid_ann + unpaid_ann
gen double cons_nonhealth = cons_total - cons_health

merge m:1 prcode using "$RAW/stata/weight.dta", keepusing(weight) nogen keep(master match)
merge 1:1 hhcode using "$WORK/hhsize.dta", nogen keep(master match)
merge 1:1 hhcode using "$WORK/hhsize_all.dta", nogen keep(master match)

gen double pc_month_total     = cons_total     / 12 / hhsize     if cons_total > 0 & hhsize > 0
gen double pc_month_total_all = cons_total     / 12 / hhsize_all if cons_total > 0 & hhsize_all > 0
gen double pc_month_nonhealth = cons_nonhealth / 12 / hhsize     if cons_nonhealth > 0 & hhsize > 0

save "$WORK/household_consumption.dta", replace
