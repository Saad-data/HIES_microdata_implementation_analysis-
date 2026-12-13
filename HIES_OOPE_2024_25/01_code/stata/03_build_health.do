* Step 3. Section 3D recodes. Original provider code s3dq05 is kept.
* Change (C9): disease value labels in questionnaire wording.
use "$RAW/health_balance/sec_3d_outofpockethealthexp.dta", clear

rename s3dq19 oope_total

gen care_path = s3dq04
label define carelbl 1 "Inpatient" 2 "Outpatient" ///
    3 "Unrelated to illness" 4 "Self-medication", replace
label values care_path carelbl

* Manual p. 52-53. Provider is where care was accessed, not where money was paid.
gen provider_sector = .
replace provider_sector = 1 if inrange(s3dq05, 1, 6)
replace provider_sector = 0 if inrange(s3dq05, 7, 15)
label define sectorlbl 0 "Public" 1 "Private", replace
label values provider_sector sectorlbl

gen disease = s3dq06
label define diseaselbl ///
     1 "Road accident"            2 "Fracture" ///
     3 "Diarrhoeal disorder"      4 "Pneumonia" ///
     5 "Flu/fever"                6 "Malaria" ///
     7 "Typhoid"                  8 "Chest/throat infection" ///
     9 "Asthma"                  10 "Liver/kidney disease" ///
    11 "Immunisable disease"     12 "Stroke/paralysis" ///
    13 "Muscular pain"           14 "Depression/psychological" ///
    15 "Eye/ENT"                 16 "Ulcer" ///
    17 "Hepatitis"               18 "Tuberculosis" ///
    19 "Diabetes"                20 "Heart disease" ///
    21 "High blood pressure"     22 "Gynaecological issue" ///
    23 "Dog/snake bite"          24 "Dental care" ///
    25 "Burns"                   26 "Brain haemorrhage" ///
    27 "AIDS"                    28 "Cancer" ///
    29 "Other illness", replace
label values disease diseaselbl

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
