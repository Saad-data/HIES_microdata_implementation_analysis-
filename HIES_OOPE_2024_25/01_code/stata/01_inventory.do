* Step 1. Inventory. Stop if a code falls outside the questionnaire.
use "$RAW/health_balance/sec_3d_outofpockethealthexp.dta", clear
describe
count
codebook hhcode s3dq03 s3dq04 s3dq05 s3dq06 s3dq19, compact
tab s3dq04, missing
tab s3dq05, missing
tab s3dq06, missing
summarize s3dq08-s3dq19, detail

assert inlist(s3dq04, 1, 2, 3, 4) if !missing(s3dq04)
assert inrange(s3dq05, 1, 15) if !missing(s3dq05)
assert inrange(s3dq06, 1, 29) if !missing(s3dq06)

* A blank person id is not a second record for one person.
count if missing(s3dq03)
count if memno != s3dq03 & !missing(s3dq03)
duplicates report hhcode s3dq03 if !missing(s3dq03)
duplicates report hhcode memno ino
duplicates report hhcode s3dq03 s3dq06 s3dq05 s3dq04 if !missing(s3dq03)

* Same person, disease and provider recorded under more than one care type.
* The manual allows one HE04 code on a row, so a second care type is a real split.
duplicates tag hhcode s3dq03 s3dq06 s3dq05 if !missing(s3dq03, s3dq06, s3dq05), gen(two_care)
count if two_care > 0
drop two_care

foreach f in plist_roster section_info weight sec_2ab_education {
    use "$RAW/stata/`f'.dta", clear
    describe
    count
}
use "$RAW/health_balance/balancesheet.dta", clear
describe
count
