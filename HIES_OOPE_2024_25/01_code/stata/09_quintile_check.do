* Step 9. Test candidate consumption measures against PBS Table 1 and Table 2.
* PBS HIES 2024-25 report, Appendix A: population quintiles of monthly per-capita
* consumption, four provinces pooled. Table 1 cut-offs: 6711, 8885, 11718, 16839.
* Table 2 sample households: 5498, 5560, 5870, 6239, 6956 (total 30,123).
* Requires 09b_build_consumption.do to have passed its gate.
use "$WORK/household_consumption.dta", clear

capture program drop paidq
program define paidq
    args src dst
    gen byte `dst' = .
    replace `dst' = 1 if `src' <= 6711
    replace `dst' = 2 if `src' > 6711  & `src' <= 8885
    replace `dst' = 3 if `src' > 8885  & `src' <= 11718
    replace `dst' = 4 if `src' > 11718 & `src' <= 16839
    replace `dst' = 5 if `src' > 16839 & !missing(`src')
end

* Candidate 1: balance-sheet z, usual members (the previous test)
gen double pc_month_z = z / 12 / hhsize if z > 0
paidq pc_month_z q_z
* Candidate 2: total consumption incl. in-kind and imputed rent, usual members
paidq pc_month_total q_total
* Candidate 3: total consumption, all listed persons
paidq pc_month_total_all q_total_all

matrix pub = (5498, 5560, 5870, 6239, 6956)
foreach q in q_z q_total q_total_all {
    display as text _n "`q'  (published: 5498 5560 5870 6239 6956)"
    tab `q', missing
}

* Freeze rule (decision log): use a PBS-reproducing measure for Table 1 of the
* paper only if one candidate is within 1% of every published count.
* Regression adjustment always uses non-health consumption (review F1):
xtile cons_q_nonhealth = pc_month_nonhealth [pw = weight * hhsize], nq(5)
label variable cons_q_nonhealth "Population quintile of monthly per-capita non-health consumption"
keep hhcode q_* cons_q_nonhealth pc_month_*
save "$WORK/household_quintiles.dta", replace
