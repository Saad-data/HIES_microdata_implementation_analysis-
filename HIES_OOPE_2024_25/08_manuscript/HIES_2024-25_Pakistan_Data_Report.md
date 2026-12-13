# HIES 2024–25: Pakistan data report

This report describes every Pakistan file in this folder. It covers the Household Integrated Economic Survey (HIES) 2024–25 as fielded with the Pakistan Social and Living Standards Measurement (PSLM) survey: the English questionnaires, the interviewer manual, the geography coding sheet, the published tables, the Stata and SPSS microdata, and the two research notes that use this survey.

Counts below come from the Stata files. Sample counts are unweighted unless a sentence says they are weighted. Rupee figures from the microdata are nominal rupees as recorded. Published table figures are rounded from the workbooks.

The China Family Panel Studies archive under `otherfiles_izz/data` is a different survey and is not part of this report.

---

## 1. What this release contains

HIES 2024–25 is a national household survey designed and run by the Pakistan Bureau of Statistics (PBS), Ministry of Planning, Development and Special Initiatives. One visit collects a household roster, work and income, education, information and communication technology (ICT), health, reproductive health, housing, water and sanitation, solid waste, food insecurity, consumption, durables, transfers, property, loans, agriculture, and non-farm business.

The manual describes a tablet questionnaire, an interview of about 45–60 minutes, and a single visit. Any capable adult can answer most household questions. Individual modules use the roster. Responses are confidential and are published only as grouped statistics.

This extract contains **completed interviews only**. `section_info.fstatus` is 1 for all 30,123 households. The cover-page codes are: completed = 1, partially refused = 2, refusal = 3, non-contacted = 4.

| Item | Count |
| --- | ---: |
| Completed households | 30,123 |
| People on the roster | 184,564 |
| Usual household members | 184,008 |
| People listed who are not members | 556 |
| Primary sampling units (PSUs) | 2,153 |
| Care episodes in the health-spending file | 113,077 |
| Consumption item rows | 2,396,159 |

Fieldwork months in the file are October, November, and December 2024, then January through June 2025. There are no July–September interviews in this extract.

| Enumeration year | Households |
| --- | ---: |
| 2024 | 9,460 |
| 2025 | 20,663 |

| Month | Households | Month | Households |
| --- | ---: | --- | ---: |
| October 2024 | 2,037 | March 2025 | 3,253 |
| November 2024 | 3,405 | April 2025 | 3,550 |
| December 2024 | 4,018 | May 2025 | 3,510 |
| January 2025 | 4,148 | June 2025 | 2,183 |
| February 2025 | 4,019 |  |  |

The four survey quarters are almost equal: quarter 1 has 7,741 households, quarter 2 has 7,454, quarter 3 has 7,502, and quarter 4 has 7,426.

---

## 2. Pakistan files in this folder

| File | Role |
| --- | --- |
| `00_raw/questionnaires/Male-Questionnaire-HIES-2024-25-English.pdf` | Male booklet, 31 pages. PDF created 5 January 2026. Author metadata: IT Manager. |
| `00_raw/questionnaires/Female-Questionnaire-HIES-2024-25-English.pdf` | Female booklet, 25 pages. PDF created 5 January 2026. Author metadata: Maqsood Sadiq. |
| `00_raw/questionnaires/Manual-of-Instruction-HIES-2024-25.pdf` | Interviewer manual, 182 pages, PBS, July 2024. |
| `00_raw/published_tables/Coding-Scheme-HIES-2024-25-RUralUrban.xlsx` | Urban division codes and rural district codes. |
| `Stata-data-1.zip` | 25 Stata files, dated 5 January–9 February 2026. Uncompressed size about 300 MB. |
| `SPSS-data-2.zip` | The same 25 sections as SPSS `.sav` files, dated 18 March 2026. Uncompressed size about 323 MB. |
| `Out-of-Pocket-Health-Exp-Balance-sheet.rar` | Section 3D health spending and the income–expenditure balance sheet, in both Stata and SPSS. Dated 9–12 February 2026. |
| `00_raw/published_tables/TABLE_14-1.xls` | Published percentage distribution of households, population, monthly income, and consumption by quintile, 2024–25. Last saved 2 January 2026. |
| `00_raw/published_tables/TABLE_21-1.xls` | Published monthly household expenditure on health and education by quintile, 2024–25. Last saved 2 January 2026. |
| `00_raw/published_tables/Table-7.1-Percentage-of-Households-and-Individuals-Experiencing-Moderate-or-Severe-Food-Insecurity.xlsx` | Published Food Insecurity Experience Scale (FIES) rates. |
| `otherfiles_izz/files form izat /OOPE_HIES_Research_Introduction.pdf` | One-page proposal on out-of-pocket health spending. Generated 3 October 2026. |
| `otherfiles_izz/files form izat /Hypertension_Risk_Prediction_Pakistan_Introduction.pdf` | One-page proposal on predicting hypertension. Generated 3 October 2026. |
| `otherfiles_izz/files form izat /1.docx` | Literature note on disease-specific health spending, food insecurity, and broader financial hardship. |

Stata and SPSS are two copies of the same modules. Health spending and the balance sheet are only in the RAR. They are not inside the two zips.

---

## 3. Who is in the sample

### 3.1 Province and residence

The province field uses the PBS numeric code. The first digit of `prcode` confirms it.

| Code | Province | Rural households | Urban households | Total |
| ---: | --- | ---: | ---: | ---: |
| 1 | Khyber Pakhtunkhwa | 3,497 | 2,110 | 5,607 |
| 2 | Punjab, including Islamabad | 8,780 | 4,703 | 13,483 |
| 3 | Sindh | 5,153 | 3,174 | 8,327 |
| 4 | Balochistan | 1,733 | 973 | 2,706 |
|  | **Total** | **19,163** | **10,960** | **30,123** |

`region` 1 is rural and `region` 2 is urban. That matches the coding sheet, where position IV is 1 for rural and 2 for urban.

Islamabad’s processing codes begin with 6. Those **212 households are stored with province = 2 (Punjab)**. Azad Jammu and Kashmir and Gilgit-Baltistan are in the coding sheet. They do not appear as households in this microdata.

### 3.2 People

| Group | People |
| --- | ---: |
| Roster rows | 184,564 |
| Usual members (`s1aq10` = 1) | 184,008 |
| Not a usual member (`s1aq10` = 2) | 556 |
| Female roster rows (`s1aq03` = 2) | 92,645 |
| Male roster rows (`s1aq03` = 1) | 91,919 |
| Members aged 18 or older | 99,647 |
| Members aged 30 or older | 63,790 |
| Male members aged 10 or older | 66,463 |
| Female members aged 10 or older | 68,006 |
| Members under 5 | 22,932 |
| Female members aged 15–49 | 44,154 |

Age (`s1aq51`) runs from 0 to 99. The questionnaire says 99 means age 100 or older. Mean age is 24.6 years and the median is 20. Every roster row has an age.

These person counts line up with the module files:

| Module | Rows | Who it matches |
| --- | ---: | --- |
| Employment and income | 134,468 | Males and females aged 10 or older (66,463 + 68,006 = 134,469) |
| Diarrhoea | 22,934 | Children under 5 (22,932 members) |
| Immunisation | 22,934 | Same children |
| Pregnancy history | 44,103 | Women aged 15–49 (44,154 members) |
| Decision making | 44,155 | Women aged 15–49 |
| Family planning | 28,567 | Currently married women in that age range |
| Pre- and post-natal care | 29,601 | Women with a birth in the relevant window |
| Maternity history | 80,978 | Birth-level records, not one row per woman |
| Malaria, dengue, hepatitis, and TB | 183,967 | Nearly the full roster |
| ICT | 161,203 | Males from age 10 and females from age 5 |
| Education | 170,901 | Males from age 10 and females and children from age 3 |

### 3.3 Weights

`weight.dta` has 2,153 rows, one per PSU (`prcode`). The same weight is already merged onto every roster row. Weights run from 222.2 to 4,294.2. The mean PSU weight is about 1,354.

Use this weight for population estimates. Unweighted tabulations describe the sample, not Pakistan.

---

## 4. Keys and how to join files

| Field | Meaning |
| --- | --- |
| `hhcode` | Household identifier. Use this to join household files. |
| `prcode` | Processing code of the sample area (the PSU). Also the key of `weight.dta`. |
| `hhno` | Household number inside the PSU. Together with `prcode`, this identifies the household. |
| `idc` | Person number from the roster. |
| `s3dq03` | Person number on a health-spending row. Join to roster `idc`. |
| `memno` | Member number on the health-spending file. |
| `ino` | Episode or birth sequence number, depending on the file. |
| `province` | 1 KP, 2 Punjab (with Islamabad), 3 Sindh, 4 Balochistan. |
| `region` | 1 rural, 2 urban. |
| `quater` or `quarter` | Survey quarter. The spelling differs by file. |
| `weight` | PSU sampling weight, present on the roster and in `weight.dta`. |

Every FIES row, housing row, water row, waste row, balance-sheet row, and interview-information row matches a roster household. The health-spending file covers 29,816 of the 30,123 households. **307 completed households have no Section 3D row.**

---

## 5. Geography coding sheet

`00_raw/published_tables/Coding-Scheme-HIES-2024-25-RUralUrban.xlsx` has two sheets.

**Urban coding sheet.** One row per division. Columns are province, division, PR code (positions I–II–III), and urban flag (position IV = 2). There are 37 urban codes and they do not overlap the rural codes.

| Province | Urban divisions | PR codes |
| --- | ---: | --- |
| Azad Jammu and Kashmir | 3 | Mirpur 830, Muzaffarabad 810, Poonch 820 |
| Balochistan | 8 | Kalat 450, Loralai 480, Mekran 460, Nasirabad 440, Quetta 410, Rakhshan 470, Sibi 430, Zhob 420 |
| Gilgit-Baltistan | 3 | Baltistan 720, Diamer-Astore 730, Gilgit 710 |
| Islamabad Capital Territory | 1 | Federal Capital Area 610 |
| Khyber Pakhtunkhwa | 7 | Bannu 160, Dera Ismail Khan 170, Hazara 120, Kohat 150, Malakand 110, Mardan 130, Peshawar 140 |
| Punjab | 9 | Bahawalpur 290, Dera Ghazi Khan 280, Faisalabad 230, Gujranwala 240, Lahore 250, Multan 270, Rawalpindi 210, Sahiwal 260, Sargodha 220 |
| Sindh | 6 | Hyderabad 330, Karachi 350, Larkana 310, Mirpur Khas 340, Shaheed Benazirabad 360, Sukkur 320 |

**Rural coding sheet.** One row per district. Columns are province, division, district, PR code, and rural flag (position IV = 1). There are 156 rural district codes.

| Province | Rural districts |
| --- | ---: |
| Azad Jammu and Kashmir | 10 |
| Balochistan | 34 |
| Gilgit-Baltistan | 10 |
| Islamabad Capital Territory | 1 |
| Khyber Pakhtunkhwa | 35 |
| Punjab | 36 |
| Sindh | 30 |
| **Total** | **156** |

The district names and their three-digit PR codes are in the workbook. The microdata in this folder use the four-province sample described in section 3, so AJK and Gilgit-Baltistan codes are in the sheet and not in the household file.

---

## 6. How the questionnaire is divided

The manual says the female form is 23 pages and the male form is 28 pages. The English PDFs in this folder are 25 and 31 pages. The manual’s contents list eleven working sections plus the balance sheet and an annex.

The two booklets split one household. Several modules are asked of one sex and then copied into a person file that contains both.

### 6.1 Cover and survey information

Both booklets open with the enumeration-block code and the household identifiers: province/region, stratum, urban/rural, quarter, primary sampling unit, and household. The head’s name and address are written on the cover.

The survey-information block records:

1. Interviewer code and date.
2. Respondent behaviour: cooperative = 1, normal = 2, reluctant = 3, non-serious or talkative = 4.
3. Interview status: completed = 1, partially refused = 2, refusal = 3, non-contacted = 4.
4. Language: Urdu = 1, Punjabi = 2, Sindhi = 3, Pashto = 4, Balochi = 5, Kashmiri = 6, Balti = 7, Hindko = 8, Saraiki = 9, other = 10.
5. Distance of the PSU from the office, in kilometres.
6. Supervisor code and date.
7. Editor code and date.

In the microdata, this block is reduced to `section_info.dta`: processing code, household number, province, region, final status, enumeration day, month, and year, and `hhcode`.

### 6.2 Male booklet

| Section | Who | Subject |
| --- | --- | --- |
| 1-F Part A | Females, and boys and girls under 10 | Roster for those people |
| 1-M Part A | Males aged 10 or older | Their roster |
| 1-M Part B | Males aged 10 or older | Employment and income |
| 2-M Parts A–B | Males aged 10 or older | Literacy and schooling |
| 2-M Part C | People aged 10 or older | ICT, last three months |
| 3-M Parts A–C | Males aged 10 or older | Malaria/dengue, hepatitis B or C, tuberculosis |
| 3-M Part D | Any member | Out-of-pocket health spending, last 12 months |
| 5-M-1 | Household | Housing |
| 5-M-2 | Household | Water, sanitation, and hygiene |
| 5-M-3 | Household | Solid waste |
| 5-M-4 | Household | Food Insecurity Experience Scale, last 12 months |
| 6-M Part C | Household | Monthly non-durable consumption |
| 6-M Part D | Household | Yearly non-durable consumption |
| 6-M Part E | Household | Yearly durable consumption |
| 7-M | Household | Selected durables owned or sold |
| 8-M | Household | Transfers received and paid, last year |
| 9-M Part A | Household | Buildings and land |
| 9-M Part B | Household | Financial assets, liabilities, loans |
| 10-M Parts A–C | Household | Land, crops, livestock, poultry, fish, forestry, honey |
| 11-M Parts A–B | Household | Non-agricultural establishment expenses and revenues |

### 6.3 Female booklet

| Section | Who | Subject |
| --- | --- | --- |
| 1-M Part A | Males aged 10 or older | Roster cross-check |
| 1-F Part A | Females, and children under 10 | Roster |
| 1-F Part B | Females aged 10 or older | Employment and income |
| 2-F Parts A–B | Females and children aged 3 or older | Literacy and schooling |
| 2-F Part C | People aged 5 or older | ICT, last three months |
| 3-F Part A | Children under 5 | Diarrhoea, last 15 days |
| 3-F Part B | Children under 5 | Immunisation |
| 3-F Part C | Children and females | Malaria/dengue, hepatitis, tuberculosis |
| 4-F Part A | Women aged 15–49 | Pregnancy history |
| 4-F Part B | Ever-married women aged 15–49 | Maternity history |
| 4-F Part C | Currently married women aged 15–49 | Family planning |
| 4-F Part D | Ever-married women aged 15–49 | Pre- and post-natal care |
| 4-F Part E | Women aged 15–49 | Decision making |
| 6-F Part A | Household | Fortnightly food consumption |
| 6-F Part B | Household | Monthly non-durable consumption |

Food quantities are on the female form. Most non-food spending, housing, assets, farms, and businesses are on the male form. The consumption microdata file stacks these item rows together.

### 6.4 Roster codes

Relation to head (`s1aq02`):

| Code | Relation | Code | Relation |
| ---: | --- | ---: | --- |
| 1 | Head | 8 | Son or daughter-in-law |
| 2 | Spouse | 9 | Brother or sister-in-law |
| 3 | Son or daughter | 10 | Father or mother-in-law |
| 4 | Grandchild | 11 | Grandfather or grandmother |
| 5 | Father or mother | 12 | Uncle or aunt |
| 6 | Brother or sister | 13 | Servant or their relatives |
| 7 | Nephew or niece | 14 | Other |

Sex (`s1aq03`): male = 1, female = 2.

Residential status (`s1aq04`): present = 1, temporarily absent = 2.

Marital status (`s1aq06`): never married = 1, currently married = 2, widowed = 3, divorced = 4, separated = 5, nikah solemnised but rukhsati not taken place = 6.

Spouse, father, and mother id codes point at the roster. Father or mother not alive = 98. Person not on the roster = 99.

If day or month of birth is missing, the manual says 2024 is the base year for this round, and age is calculated from the enumeration date.

Household-member flag (`s1aq10`): yes = 1, no = 2.

---

## 7. Microdata dictionary

Shared identifier fields are listed once in section 4. The tables below are the substantive variables. Stata names are the names to use in analysis. The SPSS zip contains the same sections under the names in section 8.

### 7.1 `plist_roster.dta` — 184,564 people, 20 variables

Person file. One row per listed person.

| Variable | Question |
| --- | --- |
| `s1aq02` | Relation to head |
| `s1aq03` | Sex |
| `s1aq04` | Residential status |
| `s1aq51` | Age in completed years |
| `s1aq52` | Day of birth |
| `s1aq53` | Month of birth |
| `s1aq54` | Year of birth |
| `s1aq06` | Marital status |
| `s1aq07` | Id code of spouse |
| `s1aq08` | Id code of father |
| `s1aq09` | Id code of mother |
| `s1aq10` | Is this person a household member? |
| `weight` | PSU weight |

### 7.2 `section_info.dta` — 30,123 households, 9 variables

| Variable | Question |
| --- | --- |
| `fstatus` | Final interview status. In this file every value is 1 (completed). |
| `enum_day` | Enumeration day |
| `enum_month` | Enumeration month |
| `enum_year` | Enumeration year |

### 7.3 `weight.dta` — 2,153 PSUs, 2 variables

`prcode` and `weight` only.

### 7.4 `sec_1b_emp_income.dta` — 134,468 people, 35 variables

People aged 10 or older. Recall for cash earnings is the last month and the last year. Net cash income excludes taxes and employee contributions. Cash bonuses are included. Rent, interest, and dividends received separately from pay are excluded. Income in kind is valued by what it would fetch if sold, and goods consumed from that kind income are also reported in consumption.

Employment status, questions 2 and 9:

| Code | Status | Where it leads |
| ---: | --- | --- |
| 1 | Employer with fewer than 10 persons | Non-agriculture sheet |
| 2 | Employer with 10 or more persons | |
| 3 | Self-employed, non-agriculture | Non-agriculture sheet |
| 4 | Paid employee, monthly | |
| 5 | Paid employee, daily wage | |
| 6 | Contributing family worker | Skip to the second job |
| 7 | Owner cultivator | Agriculture sheet |
| 8 | Share cropper | Agriculture sheet |
| 9 | Contract cultivator | Agriculture sheet |
| 10 | Livestock only | Livestock sheet |
| 11 | Student | Not employed |
| 12 | Housekeeping | Not employed |
| 13 | Old or child | Not employed |
| 14 | Landlord receiving rent | Not employed |
| 15 | Disabled | Not employed |
| 16 | Pensioner or retired | Pension questions |
| 17 | Looking for work | Not employed |
| 18 | Other | Not employed |

Occupation (`s1bq03`) and industry (`s1bq04`) are four-digit codes. The code books are the occupation and industry sheets named in the questionnaire. They are not a separate file in this folder.

| Variable | Question |
| --- | --- |
| `s1bq01` | Has paid work, unpaid family work, or a business? 1 = yes, 2 = no |
| `s1bq02` | Employment status |
| `s1bq03` | Occupation |
| `s1bq04` | Industry |
| `s1bq05` | Income reported monthly (1), annually (2), or in kind only (3) |
| `s1bq06` | Cash earned last month |
| `s1bq07` | Months worked last year |
| `s1bq08` | Cash earned last year |
| `s1bq09` | Second occupation status |
| `s1bq91` | Unlabelled in the file |
| `s1bq10` | Cash from the second occupation last year |
| `s1bq11` | Cash from other work last year |
| `s1bq12` | Value of wages received in kind last year |
| `s1bq13` | Pension and other benefits last year |
| `s1bq14` | Uses a digital platform to earn. 1 = main, 2 = part-time, 3 = occasional, 4 = does not know platforms, 5 = no |
| `s1bq151`–`s1bq1512` | Twelve yes/no platform flags, in questionnaire order |
| `s1bq16` | Average earnings from digital platforms last year |

Digital-platform flags, in order: TikTok; YouTube or vlog; homemade food sold on social media; online marketing for commission; property sale, purchase, or rent; online tuition or Quranic teaching; ride-hailing (Careem, Uber, InDrive, Yango, Bykea); freelancing or software; online job or marriage bureau; online counselling; cleaning, food delivery, or goods transport; other.

### 7.5 `sec_2ab_education.dta` — 170,901 people, 20 variables

Part A is literacy. Part B is enrolment. Male coverage starts at age 10. Female coverage starts at age 3.

| Variable | Question |
| --- | --- |
| `s2aq01` | Can read a simple statement with understanding |
| `s2aq02` | Can write a simple statement with understanding |
| `s2aq03` | Can do simple addition and subtraction |
| `s2bq01` | Never attended, attended in the past, or currently attending |
| `s2bq02` | Reason for never attending |
| `s2bq03` | Type of school last attended |
| `s2bq04` | Reason for enrolling in that school |
| `s2bq05` | Highest grade completed |
| `s2bq06` | Reason for leaving |
| `s2bq07` | Type of school currently attended |
| `s2bq08` | Reason for enrolling in the current school |
| `s2bq09` | Age at which schooling started |
| `s2bq10` | Grade currently attended |
| `s2bq11` | Round-trip distance to the institution |

### 7.6 `sec_02c_ict.dta` — 161,203 people, 110 variables

Individual ICT for the last three months. Most of the 110 fields are yes/no columns for a multi-response question. The questionnaire, not the Stata label, carries the category text.

| Block | Variables | Content |
| --- | --- | --- |
| Phone and computer | `s2cq01`–`s2cq03` | Used a cell phone; owns a cell phone; used a desktop, laptop, or tablet |
| Device activities | `s2cq041`–`s2cq0411` | Eleven activities in the last three months |
| Internet use | `s2cq05` | Used the internet, including WhatsApp, YouTube, Facebook, TikTok, Twitter |
| Place of use | `s2cq061`–`s2cq068` | Eight places |
| Means of access | `s2cq071`–`s2cq077` | Seven access modes |
| Frequency | `s2cq08` | How often the internet was used |
| Private purposes | `s2cq091`–`s2cq0927` | Twenty-seven online activities |
| Goods bought online | `s2cq101`–`s2cq1016` | Sixteen categories of goods or services |
| Payment | `s2cq111`–`s2cq118` | Eight payment methods |
| Delivery | `s2cq121`–`s2cq123` | Three ways of receiving the order |
| Why no online purchase | `s2cq131`–`s2cq137` | Seven reasons |
| Why no internet | `s2cq141`–`s2cq1410` | Ten reasons |
| Finance | `s2cq15` | Currently has a bank account or a digital account |

The male questionnaire’s internet-activity list includes calling, email, social networks, entertainment, health information, formal learning, job search, and streaming. The online-shopping list begins with food, groceries, alcohol, or tobacco; medicine; cosmetics; books; clothing; computer equipment; and games. Use the PDF when a dummy column must be named exactly.

### 7.7 `Sec_03a_diarrhoea.dta` — 22,934 children, 31 variables

Children under 5. Recall is the last 15 days.

| Variable | Question |
| --- | --- |
| `s3aq01` | Diarrhoea in the last 15 days |
| `s3aq02` | Number of days |
| `s3aq03` | Average loose motions per day |
| `s3aq04` | Still sick |
| `s3aq05` | Anyone consulted |
| `s3aq06`, `s3aq06ot` | Whom consulted first, and the other-specify |
| `s3aq07`, `s3aq07ot` | Why a private facility was used first |
| `s3aq08`, `s3aq08ot` | Why a government facility was not used first |
| `s3aq09` | Round-trip travel for the consultation |
| `s3aq10` | Consulted someone else |
| `s3aq11`, `s3aq11ot` | Whom else |
| `s3aq12` | Given ORS or ORT |
| `s3aq13`, `s3aq13ot` | Where ORS was first obtained |
| `s3aq14` | Glasses of water used for one ORS packet |
| `s3aq15` | Type of water used |
| `s3aq16` | Breastfed during diarrhoea |
| `s3aq17l`, `s3aq17s`, `s3aq17w` | Fed liquids, water, and solids during diarrhoea |

### 7.8 `Sec_03b_immunisation.dta` — 22,934 children, 49 variables

| Variable | Question |
| --- | --- |
| `s3bq01a`, `s3bq01b` | Age in days and months |
| `s3bq02` | Ever immunised |
| `s3bq03` | Has an immunisation card |
| `s3bq04a` | BCG, from card or recall |
| `s3bq04b1`–`s3bq04b3` | Pentavalent doses 1–3 |
| `s3bq04c1`–`s3bq04c3` | Pneumococcal doses 1–3 |
| `s3bq04d0`–`s3bq04d3` | Polio doses 0–3 |
| `s3bq04e1`, `s3bq04e2` | Rotavirus doses 1–2 |
| `s3bq04f1`, `s3bq04f2` | IPV doses 1–2 |
| `s3bq04g` | Typhoid |
| `s3bq04h1`, `s3bq04h2` | Measles doses 1–2 |
| `s3bq051`, `s3bq051ot` | Where the most recent immunisation was given |
| `s3bq052a`–`s3bq052c` | Date of that immunisation |
| `s3bq06` | Days after birth until BCG |
| `s3bq071`–`s3bq079` | Illness despite immunisation: the set covers pertussis, measles, tetanus, tuberculosis, diphtheria, rotavirus, typhoid, and none |
| `s3bq08` | Round-trip distance |
| `s3bq09` | Amount paid |
| `s3bq10`, `s3bq10ot` | Reason the child was not immunised |
| `s3bq11` | Respondent’s roster id |

### 7.9 `sec_03c_malaria.dta` — 183,967 people, 48 variables

This file is the full adult and child illness module, not malaria alone. It holds malaria/dengue, hepatitis B or C, and tuberculosis. Symptom and precaution questions are stored as one column per answer.

| Block | Variables | Content |
| --- | --- | --- |
| Malaria or dengue | `s3cq01`–`s3cq04` | Illness last year (malaria = 1, dengue = 2, both = 3, no = 4); days ill; sought treatment; timing of treatment (within 24, 48, or 72 hours) |
| Symptoms known | `s3cq051`–`s3cq0510` | Fever, headache, nausea, vomiting, diarrhoea, shivering, fever on alternate days, pain, all of the above |
| Hepatitis | `s3cq06`–`s3cq08` | Tested last year; diagnosed B, C, or neither; took precautions |
| Precautions | `s3cq091`–`s3cq0911ot` | Safe sex, safe blood, disposable syringe, safe food and water, avoiding an infected person, avoiding barber shaving, screened blood, clean instruments, vaccination, don’t know, other |
| Tuberculosis | `s3cq10`, `s3cq11`, `s3cq13` | Ever diagnosed; ill again last year; knows TB can be cured |
| Transmission beliefs | `s3cq121`–`s3cq128` | Air, shared utensils, touch, shared food, sexual contact, mosquito bites, other, don’t know |

### 7.10 `sec_3d_outofpockethealthexp.dta` — 113,077 episodes, 26 variables

This file is in the RAR, with an SPSS twin `sec 3d_outofpockethealthexp.sav`. It is the household’s health spending for the last 12 months. One row is one person-episode: a type of care, a provider, an illness or a non-illness reason, and the cost components.

The module opens with two household questions. If nobody was ill (`s3dq01` = 2), the interviewer asks whether anyone visited a provider for a reason other than illness (`s3dq02`). If both answers are no, the module stops. That is why some households have no row.

| Variable | Question |
| --- | --- |
| `s3dq01` | Any member ill last year. Yes = 1, no = 2 |
| `s3dq02` | Any visit unrelated to illness. Yes = 1, no = 2 |
| `s3dq03` | Person id. Join to roster `idc` |
| `s3dq04` | Type of care |
| `s3dq05` | Provider |
| `s3dq06` | Illness. Blank when the visit is unrelated to illness |
| `s3dq07` | Reason for a visit unrelated to illness |
| `s3dq08` | Transport |
| `s3dq09` | Parchi and admission fee |
| `s3dq10` | Doctor’s fee |
| `s3dq11` | Medicines and vaccines |
| `s3dq12` | Clinical supplies |
| `s3dq13` | Medical durables |
| `s3dq14` | Diagnostic tests |
| `s3dq15` | Private room |
| `s3dq16` | Surgery |
| `s3dq17` | Attendant |
| `s3dq18` | Other |
| `s3dq19` | Total expenditure |

Type of care (`s3dq04`):

| Code | Care |
| ---: | --- |
| 1 | Inpatient |
| 2 | Outpatient |
| 3 | Unrelated to illness |
| 4 | Self-medication |

Provider (`s3dq05`):

| Code | Provider | Code | Provider |
| ---: | --- | ---: | --- |
| 1 | Private hospital | 9 | Lady health visitor |
| 2 | Private doctor clinic | 10 | Lady health worker |
| 3 | Homeopath, hakeem, herbalist, or dai | 11 | Military hospital |
| 4 | Pharmacy or shop | 12 | Social security hospital |
| 5 | Private laboratory | 13 | Railway hospital |
| 6 | Other private | 14 | Autonomous or semi-government hospital |
| 7 | Government hospital (THQ, DHQ, tertiary, teaching, specialised) | 15 | Public laboratory |
| 8 | Dispensary, MCH centre, BHU, or RHC |  |  |

Illness (`s3dq06`):

| Code | Illness | Code | Illness |
| ---: | --- | ---: | --- |
| 1 | Road accident | 16 | Ulcer |
| 2 | Fracture | 17 | Hepatitis |
| 3 | Diarrhoeal disorder, including dysentery | 18 | Tuberculosis |
| 4 | Pneumonia | 19 | Diabetes |
| 5 | Flu or fever | 20 | Heart disease |
| 6 | Malaria | 21 | High blood pressure |
| 7 | Typhoid | 22 | Gynaecological issue |
| 8 | Chest or throat infection | 23 | Dog bite or snake bite |
| 9 | Asthma | 24 | Dental care |
| 10 | Liver or kidney disease | 25 | Burns |
| 11 | Measles, polio, or other immunisable disease | 26 | Brain haemorrhage or neurological |
| 12 | Stroke or paralysis | 27 | AIDS |
| 13 | Muscular pain | 28 | Cancer |
| 14 | Depression or psychological disorder | 29 | Other |
| 15 | Eye, ear, nose, or throat |  |  |

Visit unrelated to illness (`s3dq07`):

| Code | Reason | Code | Reason |
| ---: | --- | ---: | --- |
| 1 | Delivery, normal or caesarean | 6 | Antenatal checkup |
| 2 | Health advice | 7 | Immunisation or vaccination |
| 3 | Family-planning advice | 8 | Rehabilitative care |
| 4 | Routine checkup | 9 | Other |
| 5 | Buying medicines or contraceptives |  |  |

Section 6 also has a health item group (medicines, blood-pressure apparatus and similar durables, doctor fees, dental care, tests). An analysis has to decide whether those consumption items and Section 3D are the same spending reported twice or two different measures. Do that check before adding them.

### 7.11 Reproductive-health files

**`Sec_04a_pregnancyhistory.dta`** — 44,103 women, 25 variables. Women aged 15–49.

| Variable | Question |
| --- | --- |
| `s4aq00` | Woman present at home |
| `s4aq01` | Currently married |
| `s4aq02` | Ever married |
| `s4aq03` | Pregnant now |
| `s4aq04` | Age at first marriage |
| `s4aq05` | Ever had a live birth |
| `s4aq061`–`s4aq063` | Boys, girls, and total children ever born, including those who later died |
| `s4aq071`–`s4aq074` | Sons and daughters living in the household, and sons and daughters living elsewhere |
| `s4aq08` | Any live-born child later died |
| `s4aq091`, `s4aq092` | Boys and girls who died |
| `s4aq10` | Miscarriages or abortions, and how many |
| `s4aq11` | Stillbirths, and how many |

**`sec_04b_maternityhistory.dta`** — 80,978 birth rows, 18 variables. One row per birth, with `ino` as the birth sequence.

| Variable | Question |
| --- | --- |
| `s4bq00` | Woman present |
| `s4bq03` | Sex of the child |
| `s4bq041`, `s4bq042` | Month and year of birth |
| `s4bq05` | Child alive |
| `s4bq061`–`s4bq063` | If the child died: years, months, and days alive |
| `s4bq07` | Living child lives with the mother |
| `s4bq08` | Child’s roster id. Died = 98. Not on the roster = the code given in the questionnaire |

**`sec_04c_familyplanning.dta`** — 28,567 women, 50 variables. Currently married women aged 15–49.

Columns a–j are the ten methods, in this order: pill, IUD, injectable, implant, condom, female sterilisation, male sterilisation, rhythm, withdrawal, other.

| Variables | Question |
| --- | --- |
| `s4cq1a`–`s4cq1j` | Heard of the method. Spontaneous = 1, after probing = 2, never = 3 |
| `s4cq2a`–`s4cq2j` | Ever used. Yes = 1, no = 2 |
| `s4cq3a`–`s4cq3j` | Currently using. Yes = 1, no = 2 |
| `s4cq04`, `s4cq04oth` | Why not using a method. See the code list below |
| `s4cq05`, `s4cq05oth` | Usual source of the current method |
| `s4cq06` | Round-trip distance to that source |
| `s4cq07` | Satisfied with the method |
| `s4cq08`, `s4cq08oth` | Why not satisfied with the method |
| `s4cq09` | Family-planning services satisfactory |
| `s4cq10`, `s4cq10oth` | Why the services are not satisfactory |
| `s4cq11` | Non-users of modern methods: knows a place to obtain family planning |

Reasons for non-use (`s4cq04`): wants more children = 1, infertility = 2, menopausal = 3, hysterectomy = 4, cannot get pregnant or no menses since last birth = 5, breastfeeding = 6, pregnant = 7, self-opposed = 8, husband opposed = 9, other relatives opposed = 10, husband away = 11, religious prohibition = 12, knows no source = 13, side effects or health concerns = 14, costs too much = 15, preferred method not available = 16, no method available = 17, irregular supply = 18, interferes with the body = 19, not effective = 20, other = 21, don’t know = 22.

**`Sec_04d_pre_post_natal.dta`** — 29,601 women, 28 variables.

| Variable | Question |
| --- | --- |
| `s4dq00` | Woman present |
| `s4dq01` | Birth in the past 3 years |
| `s4dq021`, `s4dq022` | Prenatal consultation for the last child |
| `s4dq03`, `s4dq03ot` | Usual place of that care |
| `s4dq04` | Month of pregnancy at the first consultation |
| `s4dq05`, `s4dq06` | Tetanus toxoid in this pregnancy, and how many injections |
| `s4dq07`, `s4dq08` | Tetanus injections before this pregnancy, and how many |
| `s4dq09`, `s4dq09ot` | Place of birth |
| `s4dq10`, `s4dq10ot` | Who assisted the delivery |
| `s4dq111`, `s4dq112` | Post-natal checkup within 6 weeks |
| `s4dq12`, `s4dq12ot` | Place of the post-natal checkup |
| `s4dq13` | Breastfed the last child during the first 4 months |
| `s4dq14` | Age at which semi-solid food started |

**`Sec_04e_decisionmaking.dta`** — 44,155 women, 19 variables. Women aged 15–49.

| Variable | Decision |
| --- | --- |
| `s4eq00` | Woman present |
| `s4eq01` | Starting or continuing education |
| `s4eq02` | Seeking or keeping paid work |
| `s4eq03`, `s4eq03_oth` | Why she is not seeking paid work |
| `s4eq04` | When and where she should be married |
| `s4eq05` | Use of birth control |
| `s4eq06` | Whether to have more children |
| `s4eq071` | Purchase of food |
| `s4eq072` | Purchase of clothing |
| `s4eq073` | Purchase of medical treatment |
| `s4eq074` | Recreation and travel |

### 7.12 Housing, water, waste, and food

**`sec_05m1_housingchar.dta`** — 30,123 households, 74 variables.

| Variable | Question and codes |
| --- | --- |
| `s5m1q01` | Occupancy. Owner, not self-hired = 1. Owner, self-hired = 2. Rent = 3. Subsidised rent = 4. Rent-free = 5 |
| `s5m1q02` | Gender of owner. Male = 1, female = 2, joint = 3, don’t know = 4 |
| `s5m1q03` | Dwelling. Independent house = 1, apartment = 2, part of a large unit = 3, part of a compound = 4, other = 5 |
| `s5m1q04` | Number of rooms |
| `s5m1q05` | Floor. Earth or sand = 1, dung = 2, ceramic, marble, or chips = 3, parquet or polished wood = 4, cement = 5, brick = 6, other = 7 |
| `s5m1q06` | Roof. RCC/RBC = 1, wood or bamboo = 2, iron or cement sheets = 3, metal, tin, or girders = 4, other = 5 |
| `s5m1q07` | Walls. Burned brick or block = 1, raw brick or mud = 2, wood or bamboo = 3, plywood or cardboard = 4, stone = 5, other = 6 |
| `s5m1q08` | Cooking fuel. Firewood = 1, gas = 2, LPG = 3, kerosene = 4, electricity = 5, dung cake = 6, crop residue = 7, charcoal or coal = 8, other = 9 |
| `s5m1q09` | Heating fuel. Solar = 1, electricity = 2, LPG = 3, gas = 4, biogas = 5, crop residue = 6, kerosene = 7, charcoal or coal = 8, dung = 9, no facility = 10, other = 11 |
| `s5m1q10` | Lighting. Grid = 1, grid plus solar = 2, solar only = 3, gas = 4, kerosene, diesel, or petrol = 5, firewood = 6, candle = 7, other = 8 |
| `s5m1q111a`–`s5m1q119b` | Owns the facility (1/2) and the number: internet, simple mobile, smartphone, landline, desktop, laptop, tablet, radio, television |
| `s5m1q11b1`–`s5m1q11b4` | TV platform: cable, satellite, IPTV, digital terrestrial |
| `s5m1q121a`–`s5m1q123b` | Home internet type and number of connections: wired, wireless, mobile |
| `s5m1q131`–`s5m1q1310t` | Barriers if there is no internet: no need, access elsewhere, equipment cost, service cost, privacy, not available, service does not meet needs, cultural reasons, no electricity, other |
| `s5m1q14` | Lady health visitor or worker visited in the last 30 days |
| `s5m1q15a`, `s5m1q15b` | All-season road nearby, and distance in km |
| `s5m1q161a`–`s5m1q163c` | Bus or van, metro or Orange Line, and inter-city train: availability, distance, and whether it is reachable on foot |

**`sec_05m2_watersanitation.dta`** — 30,123 households, 30 variables.

Drinking-water source (`s5m2q01`) uses the questionnaire’s improved and unimproved list: piped water inside or outside the dwelling, public tap, hand pump, motorised pump or tube well, closed well, open well, protected and unprotected spring, pond or canal or river, bottled water, tanker, filtration plant, and other. The same style of list is repeated for water used for cooking (`s5m2q16`).

| Variable | Question |
| --- | --- |
| `s5m2q01` | Main drinking-water source |
| `s5m2q02` | Who installed it. Government = 1, community = 2, household = 3, NGO or private = 4, don’t know = 5 |
| `s5m2q03` | Round trip to fetch water. 1–15 minutes = 1, then 15-minute bands up to more than 60 minutes = 5 |
| `s5m2q04`, `s5m2q05` | Anything done to make water safer, and what: boil, chlorine, cloth, filter, solar, settle, other |
| `s5m2q06` | Enough drinking water when needed |
| `s5m2q07`, `s5m2q08` | Usually pays for water, and the monthly amount |
| `s5m2q09` | Willing to pay for an improved supply |
| `s5m2q10` | Toilet. None = 1, flush to open drain = 2, flush to sewer = 3, flush to septic tank = 4, flush to pit = 5, dry raised = 6, dry pit = 7, composting = 8, other = 9 |
| `s5m2q11` | If no toilet: field = 1, communal latrine = 2, other = 3 |
| `s5m2q12`, `s5m2q13` | Whether the pit or septic tank was emptied, and where the contents went |
| `s5m2q14` | Toilet shared with other households |
| `s5m2q15` | Drainage. Underground = 1, covered = 2, open = 3, none = 4 |
| `s5m2q17a`, `s5m2q17b` | Handwashing place with water, and soap. Stored codes are 1 and 2 only (17a: 18,348 and 11,775; 17b: 23,019 and 7,104). The value labels on both variables are a copied three-way question ("specific place with water", "with soap", "no") and do not describe these codes. Do not relabel 1 and 2 from those labels. Keep them as categories. |
| `s5m2q18` | Uses soap before meals and after the toilet |

**`sec_05m3_wastemanagment.dta`** — 30,123 households, 11 variables.

| Variable | Question |
| --- | --- |
| `s5m3q01` | Disposal. Municipal doorstep collection = 1, private doorstep collection = 2, public bin = 3, road = 4, lake, river, or nullah = 5, open space = 6, other = 7 |
| `s5m3q02` | Round trip to the nearest bin, in 5-minute bands, or bin not available = 7 |
| `s5m3q03` | How often the nearest bin is emptied |
| `s5m3q04` | Amount paid for collection. Zero is recorded as 00 |

**`sec_05m4_fies.dta`** — 30,123 households, 14 variables.

Eight yes/no questions about the last 12 months. Yes = 1, no = 2, don’t know = 98, refused = 99. There is no 99 on question 8 in this file. Question 8 has a larger don’t-know count instead.

| Variable | Question |
| --- | --- |
| `q1` | Worried about not having enough food because of a lack of money or other resources |
| `q2` | Unable to eat healthy and nutritious food |
| `q3` | Ate only a few kinds of food |
| `q4` | Skipped a meal |
| `q5` | Ate less than they thought they should |
| `q6` | Household ran out of food |
| `q7` | Hungry but did not eat |
| `q8` | Went a whole day without eating |

### 7.13 Consumption, durables, transfers, property, and loans

**`sec_6a_consum_exp.dta`** — 2,396,159 item rows, 17 variables. This is the largest file.

The questionnaire separates paid consumption from unpaid consumption. Paid and consumed includes cash, credit, and barter. Unpaid and consumed includes wages in kind, gifts, assistance, and inheritance. Business consumption of the household is excluded. “None” is marked when the item was not consumed.

Recall periods:

| Part | Booklet | Period | Balance-sheet total |
| --- | --- | --- | --- |
| A | Female | Fortnightly food | `sum_v1_1000_a`, item code 1000 |
| B | Female | Monthly food and non-durables | `sum_v1_2000_b`, item code 2000 |
| C | Male | Monthly non-durables | `sum_v1_4000_c`, item code 4000 |
| D | Male | Yearly non-durables | `sum_v1_5000_d`, item code 5000 |
| E | Male | Yearly durables | `sum_v1_6000_sum`, item code 6000 |

Item examples visible on the forms include tobacco and chewing products (cigarettes, biri, raw tobacco, prepared pan, pan leaves, gutka, naswar) under group 020000, and a health group 060000 covering medicines, apparatus such as a blood-pressure machine, doctor fees, dental care, and tests. Education items include textbooks and stationery. The item code is `itc`.

| Variable | Content |
| --- | --- |
| `itc` | Item code |
| `pp` | Part or processing flag as stored |
| `unit` | Unit of quantity |
| `q1`, `v1` | First quantity and value pair |
| `q2`, `v2` | Second pair |
| `q3`, `v3` | Third pair |
| `q4`, `v4` | Fourth pair |

The four pairs follow the questionnaire columns for paid and consumed versus unpaid and consumed. Confirm the column order against the manual before publishing a consumption aggregate. The balance sheet already sums the paid-and-consumed total lines.

**`sec_7.dta`** — 275,914 rows, 10 variables. Selected durables owned or sold. `itc` is the item. `s7m_a`, `s7m_b`, and `s7m_c` are the three amount columns. The balance sheet uses section 7, code 700, column C, as `s12d_700_1`.

**`sec_8a.dta`** — 1,204,354 rows, 8 variables. Transfers received and paid during the last year. `code` is the transfer line and `c02` is the amount. The balance sheet uses section 8, code 800, as `s12d_800_2`.

**`sec_9a.dta`** — 149,868 rows, 36 variables. Buildings and land owned during the last year. The long questions are:

| Variable | Question |
| --- | --- |
| `s9aq01` | Any member owned this kind of property during the last year |
| `s9aq02a`, `s9aq02b` | Whether all or part is owned now, and acres |
| `s9aq03a`–`s9aq03d` | Value sold, received, purchased, and given away during the last year |
| `s9aq04` | Net rent received in cash or kind |
| `s9aq05` | Value of improvements, renovation, and new construction |
| `s9aq06` | Expected sale value |

The remaining `code_*` fields are the property lines (901, 902, 903, 904, 910) and the amount columns repeated for the total line 910. The balance sheet draws sold property and rent from code 910.

**`sec_9b.dta`** — 632,119 rows, 8 variables. Financial assets and liabilities. `code` is the line and `c02` is the amount. Balance-sheet lines taken from this section are codes 953, 954, 956, 959, 960, 962, 964, 969, 970, and 971. These are the savings, withdrawals, gold and jewellery, borrowing, and related lines named in the manual’s balance-sheet chapter.

### 7.14 Agriculture and non-farm business

**`sec_10a_agrisheet.dta`** — 150,530 rows, 14 variables. Land use and crop harvesting for the last Rabi and Kharif seasons. Land is reported in the units on the form.

| Variable | Content |
| --- | --- |
| `occu_type` | Links the sheet to the agricultural employment status |
| `code` | Crop |
| `s10c1` | Unit |
| `s10c2` | Quantity |
| `s10c3` | Total value of production |
| `s10c4` | Value given to the landlord |
| `s10c5` | Value kept by the household |

**`sec_10b_livestock.dta`** — 60,704 rows, 17 variables. Livestock, poultry, fish, forestry, and honey. `lstock` and `code` identify the item. `ntp` and `s10c1`–`s10c6` are the number and value columns. Labels were not stored on those amount fields. The balance sheet uses livestock codes 165, 197, and 198.

**`sec_11ab_nonagri.dta`** — 128,699 rows, 14 variables. Non-agricultural establishment. Part A is operating expenses and Part B is revenues.

| Variable | Content |
| --- | --- |
| `occu_type` | Employment status that opened this sheet |
| `sheetno` | Establishment sheet number |
| `ind_code` | Industry |
| `code` | Line item |
| `s11a`–`s11d` | Amount columns |

Balance-sheet revenue lines from this section are codes 286, 287, 288, and 289.

### 7.15 `balancesheet.dta` — 30,123 households, 49 variables

This file is in the RAR, with an SPSS twin `BalanceSheet.sav`. It is the fieldwork reconciliation of income and consumption, built from the sections above. It is one row per completed household.

First income block, from Section 1B:

| Variable | Source |
| --- | --- |
| `manin_c3` | Annual cash earnings, question 8 |
| `second_c4` | Second occupation, question 10 |
| `other_c5` | Other work, question 11 |
| `kind_c6` | Wages in kind, question 12 |
| `pension_c7` | Pension and benefits, question 13 |
| `total_c8` | Sum of those five |
| `x` | Total income used in the first ratio |

Consumption:

| Variable | Source |
| --- | --- |
| `sum_v1_1000_a` | Fortnightly food, paid and consumed |
| `sum_v1_2000_b` | Monthly female non-durables, paid and consumed |
| `sum_v1_4000_c` | Monthly male non-durables, paid and consumed |
| `sum_v1_5000_d` | Yearly non-durables, paid and consumed |
| `sum_exp` and `z` | A + B + C + D |
| `sum_v1_6000_sum` | Yearly durables, Part E, brought in only for the second check |
| `z_e` | Consumption including Part E |

The check:

| Variable | Rule |
| --- | --- |
| `ratio` | Income `x` divided by consumption `z` |
| `balance_1` | 1 if the ratio is at least 0.85, otherwise 2 |
| `s12d_*` | Twenty-three other receipts: durable sales, transfers, property sold, rent, financial withdrawals, farm sales, livestock sales, and non-farm sales |
| `sum_other_income_24` | Sum of those other receipts |
| `x_y` | Employment income plus other receipts |
| `ratio2` | `(x + y) / (z + e)` |
| `balance_2` | Second pass of the 0.85 test. Filled for households that failed the first test |

A ratio below 0.85 means reported income does not cover reported consumption even after the allowed gap. It is an editing flag. It is not a poverty line.

---

## 8. Stata and SPSS crosswalk

| Stata file | SPSS file | Rows | Variables |
| --- | --- | ---: | ---: |
| `plist_roster.dta` | `plist_roster.sav` | 184,564 | 20 |
| `sec_1b_emp_income.dta` | `Sec 1b_Emp&Income.sav` | 134,468 | 35 |
| `sec_2ab_education.dta` | `sec 2ab-Education.sav` | 170,901 | 20 |
| `sec_02c_ict.dta` | `sec 02C_ICT.sav` | 161,203 | 110 |
| `Sec_03a_diarrhoea.dta` | `Sec 03A-Diarrhoea.sav` | 22,934 | 31 |
| `Sec_03b_immunisation.dta` | `Sec 03B-Immunisation.sav` | 22,934 | 49 |
| `sec_03c_malaria.dta` | `Sec 03C-Malaria.sav` | 183,967 | 48 |
| `sec_3d_outofpockethealthexp.dta` | `sec 3d_outofpockethealthexp.sav` | 113,077 | 26 |
| `Sec_04a_pregnancyhistory.dta` | `Sec 04A-PregnancyHistory.sav` | 44,103 | 25 |
| `sec_04b_maternityhistory.dta` | `Sec 04B_MaternityHistory.sav` | 80,978 | 18 |
| `sec_04c_familyplanning.dta` | `Sec 04C-Familyplanning.sav` | 28,567 | 50 |
| `Sec_04d_pre_post_natal.dta` | `Sec 04D-Pre & Post Natal.sav` | 29,601 | 28 |
| `Sec_04e_decisionmaking.dta` | `Sec 04E-DecisionMaking.sav` | 44,155 | 19 |
| `sec_05m1_housingchar.dta` | `Sec 05M1_HOUSINGChar.sav` | 30,123 | 74 |
| `sec_05m2_watersanitation.dta` | `Sec 05M2-WaterSanitation.sav` | 30,123 | 30 |
| `sec_05m3_wastemanagment.dta` | `Sec 05M3-wasteManagment.sav` | 30,123 | 11 |
| `sec_05m4_fies.dta` | `Sec 05M4-FIES.sav` | 30,123 | 14 |
| `sec_6a_consum_exp.dta` | `Sec 6a-consum-Exp.sav` | 2,396,159 | 17 |
| `sec_7.dta` | `Sec 7.sav` | 275,914 | 10 |
| `sec_8a.dta` | `Sec 8A.sav` | 1,204,354 | 8 |
| `sec_9a.dta` | `Sec 9A.sav` | 149,868 | 36 |
| `sec_9b.dta` | `Sec 9B.sav` | 632,119 | 8 |
| `sec_10a_agrisheet.dta` | `Sec 10a-AgriSheet.sav` | 150,530 | 14 |
| `sec_10b_livestock.dta` | `Sec 10B-livestock.sav` | 60,704 | 17 |
| `sec_11ab_nonagri.dta` | `sec 11ab-NonAgri.sav` | 128,699 | 14 |
| `balancesheet.dta` | `BalanceSheet.sav` | 30,123 | 49 |
| `section_info.dta` | `section_info.sav` | 30,123 | 9 |
| `weight.dta` | `weight.sav` | 2,153 | 2 |

Row counts were read from the Stata headers. SPSS is the parallel copy. The two health files and the two balance-sheet files live in `Out-of-Pocket-Health-Exp-Balance-sheet.rar`.

---

## 9. What the microdata show

These figures were calculated from the Stata files for this report. They are a description of the files. They are not a substitute for the PBS published report where one exists.

### 9.1 Health spending

Of the 29,816 households in Section 3D, 28,975 reported that someone was ill in the last year. The other 841 reported no illness and a visit for another reason. All 113,077 episode totals are positive. The smallest stored total is Rs 10 and the largest is Rs 2,084,900. The median episode total is Rs 3,400 and the mean is about Rs 8,476.

| Type of care | Episodes | Share |
| --- | ---: | ---: |
| Outpatient | 86,319 | 76.3% |
| Self-medication | 13,932 | 12.3% |
| Inpatient | 9,018 | 8.0% |
| Unrelated to illness | 3,808 | 3.4% |

Flu or fever (code 5) is the bulk of the file: 60,435 episodes. Chest or throat infection has 7,809, malaria 7,231, and muscular pain 5,082.

Household sum of episode totals, with the 307 households that have no Section 3D row counted as zero:

| Measure | Value |
| --- | ---: |
| Households with any positive total | 99.0% of 30,123 |
| Median household total | Rs 16,650 |
| Mean household total | Rs 31,818 |
| Mean per month | about Rs 2,650 |

Selected illness codes:

| Illness | Episodes | Households | Median episode (Rs) | Mean episode (Rs) | Medicines share of rupees | Inpatient share of episodes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| High blood pressure | 2,897 | 2,758 | 5,200 | 10,839 | 81% | 4% |
| Diabetes | 2,486 | 2,324 | 9,600 | 20,106 | 82% | 7% |
| Heart disease | 1,276 | 1,230 | 16,200 | 38,410 | 63% | 26% |
| Liver or kidney | 1,330 | 1,204 | 10,300 | 24,854 |  | 26% |
| Stroke | 529 | 401 | 8,050 | 26,165 |  | 52% |
| Tuberculosis | 297 | 275 | 8,000 | 18,159 |  | 20% |
| Cancer | 128 | 126 | 30,500 | 89,211 | 50% | 38% |

Where the medicine share is blank, that component split was not calculated. For the illnesses that were split:

| Component | High blood pressure | Diabetes | Heart disease | Cancer | Flu or fever |
| --- | ---: | ---: | ---: | ---: | ---: |
| Medicines | 81.1% | 81.5% | 63.1% | 50.3% | 82.6% |
| Doctor’s fee | 11.0% | 9.2% | 7.4% | 6.5% | 11.2% |
| Diagnostics | 3.1% | 4.8% | 6.8% | 8.7% | 1.7% |
| Transport | 2.5% | 2.5% | 4.6% | 4.5% | 2.8% |
| Surgery | 0.6% | 0.1% | 8.5% | 18.9% | 0.0% |
| Medical durables | 0.4% | 0.2% | 2.8% | 0.8% | 0.2% |

High-blood-pressure episodes by provider: private doctor clinic 1,424, government hospital 754, pharmacy or shop 398, private hospital 164, dispensary or basic-health facility 98, homeopath or hakeem 24, military hospital 22, and smaller counts for other private providers, social security, and private laboratories.

The 2,897 blood-pressure episodes match 2,896 roster people. Of those, 2,280 are female and 616 are male. Median age is 54. Mean age is 53.5. Ten episodes are linked to a member under 15, including one age 2 and one age 3. Those ten rows should be inspected before they are treated as hypertension cases. This variable is a reported care episode with illness code 21. The survey does not measure blood pressure.

A constructed spending ratio, household Section 3D total divided by balance-sheet consumption `z`, gives:

| Threshold | Unweighted households | Weighted households |
| --- | ---: | ---: |
| Health spending at least 10% of `z` | 10.6% | 10.9% |
| Health spending at least 25% of `z` | 1.6% | 1.6% |

The maximum ratio in the file is about 5.6, so some Section 3D totals are larger than the balance-sheet consumption total. Treat 10.9% as a working figure from these files. It is not an official catastrophic-health-expenditure rate. The denominator is parts A–D of paid consumption, income is missing for 2,371 households, and Section 6 may already contain a health item group.

### 9.2 Balance-sheet check

| Result | Households |
| --- | ---: |
| Pass the first test, employment income at least 85% of consumption | 18,000 |
| Fail the first test | 12,123 |
| Of those, pass after other receipts are added | 8,762 |
| Still below 0.85 after other receipts | 3,361 |
| Employment income `x` not filled | 2,371 |

Among households with `x` filled, median employment income is Rs 504,000 and the mean is about Rs 706,000. The maximum is Rs 40,000,000. Median balance-sheet consumption `z` is Rs 571,230 and the mean is about Rs 738,000. The median first-stage ratio is 0.92.

### 9.3 Food insecurity in the microdata

Share of all 30,123 households answering yes. Don’t-know and refused answers stay in the denominator.

| Question | Yes | Don’t know | Refused |
| --- | ---: | ---: | ---: |
| Worried | 10,853 (36.0%) | 105 | 273 |
| Not healthy food | 12,902 (42.8%) | 122 | 274 |
| Few kinds of food | 11,919 (39.6%) | 164 | 389 |
| Skipped a meal | 5,810 (19.3%) | 301 | 488 |
| Ate less | 5,149 (17.1%) | 293 | 607 |
| Ran out of food | 3,782 (12.6%) | 370 | 750 |
| Hungry | 3,149 (10.5%) | 347 | 852 |
| Whole day without eating | 2,871 (9.5%) | 1,214 | 0 |

A count of four or more yes answers covers 19.8% of households unweighted and 18.9% weighted. That count is not the official FIES prevalence. The published rate is in section 10.3.

---

## 10. Published tables

### 10.1 Table 14 — income and consumption by quintile

Source: `00_raw/published_tables/TABLE_14-1.xls`. Title: percentage distribution of households, population, monthly income, and consumption expenditure by quintiles, 2024–25.

The quintiles are population quintiles. Each fifth of people is about 20% of the population. Households are not split equally, because poorer households are larger. Shares below are rounded to one decimal place.

**Pakistan**

| | 1st | 2nd | 3rd | 4th | 5th |
| --- | ---: | ---: | ---: | ---: | ---: |
| Households | 15.8 | 17.5 | 19.5 | 21.5 | 25.7 |
| Population | 20.0 | 20.0 | 20.0 | 20.0 | 20.0 |
| Monthly income | 8.1 | 11.7 | 15.6 | 21.1 | 43.6 |
| Monthly consumption | 8.0 | 11.8 | 15.5 | 21.0 | 43.8 |

**Pakistan urban**

| | 1st | 2nd | 3rd | 4th | 5th |
| --- | ---: | ---: | ---: | ---: | ---: |
| Households | 7.6 | 13.0 | 17.9 | 23.8 | 37.7 |
| Population | 10.1 | 15.9 | 19.5 | 23.6 | 31.0 |
| Monthly income | 3.3 | 7.5 | 12.0 | 20.0 | 57.1 |
| Monthly consumption | 3.2 | 7.4 | 12.0 | 19.6 | 57.8 |

**Pakistan rural**

| | 1st | 2nd | 3rd | 4th | 5th |
| --- | ---: | ---: | ---: | ---: | ---: |
| Households | 21.5 | 20.6 | 20.5 | 20.0 | 17.5 |
| Population | 26.3 | 22.6 | 20.3 | 17.7 | 13.1 |
| Monthly income | 12.4 | 15.6 | 18.8 | 22.0 | 31.1 |
| Monthly consumption | 12.6 | 16.0 | 18.8 | 22.4 | 30.2 |

**By province, percentage of people in each national quintile**

| Province | 1st | 2nd | 3rd | 4th | 5th |
| --- | ---: | ---: | ---: | ---: | ---: |
| Punjab | 16.8 | 18.0 | 20.4 | 21.6 | 23.3 |
| Sindh | 25.8 | 19.3 | 16.8 | 18.1 | 20.0 |
| Khyber Pakhtunkhwa | 19.3 | 25.1 | 23.0 | 19.6 | 13.1 |
| Balochistan | 27.8 | 26.5 | 20.5 | 14.5 | 10.7 |

**Share of monthly income by province**

| Province | 1st | 2nd | 3rd | 4th | 5th |
| --- | ---: | ---: | ---: | ---: | ---: |
| Punjab | 6.5 | 9.9 | 15.3 | 21.6 | 46.8 |
| Sindh | 10.4 | 12.2 | 13.1 | 18.3 | 46.0 |
| Khyber Pakhtunkhwa | 9.1 | 16.2 | 19.4 | 23.4 | 31.8 |
| Balochistan | 14.3 | 19.3 | 19.1 | 19.0 | 28.3 |

The workbook also splits every province into urban and rural. Two contrasts are large enough to state here. In urban Pakistan, 57.1% of income is in the top quintile. In rural Sindh, 6.1% of people are in the national top quintile and 43.2% are in the bottom quintile. In rural Punjab, 17.3% of people are in the top quintile.

### 10.2 Table 21 — health and education expenditure

Source: `00_raw/published_tables/TABLE_21-1.xls`. Title: percentage distribution of monthly consumption expenditure per household on health and education by quintiles, 2024–25.

The workbook’s average monthly amount per household, rounded to the nearest rupee:

| Area | Total | 1st | 2nd | 3rd | 4th | 5th |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pakistan | 4,605 | 1,635 | 2,445 | 3,204 | 4,313 | 9,207 |
| Pakistan urban | 5,690 | 1,531 | 2,395 | 3,099 | 4,271 | 9,792 |
| Pakistan rural | 3,860 | 1,661 | 2,466 | 3,267 | 4,347 | 8,339 |
| Punjab | 5,343 | 1,882 | 2,631 | 3,476 | 4,692 | 10,216 |
| Sindh | 3,178 | 1,079 | 1,873 | 2,371 | 3,114 | 6,298 |
| Khyber Pakhtunkhwa | 4,746 | 2,114 | 2,838 | 3,624 | 4,763 | 10,649 |
| Balochistan | 2,953 | 1,581 | 2,007 | 2,320 | 3,632 | 6,849 |

Composition of medical care, national and by province. The two medical rows sum to 100% of medical care. They are not shares of the rupee average above.

| Area | Medicines, appliances, equipment | Inpatient and outpatient services |
| --- | ---: | ---: |
| Pakistan | 72.1% | 27.9% |
| Pakistan urban | 72.1% | 27.9% |
| Pakistan rural | 72.0% | 28.0% |
| Punjab | 75.5% | 24.5% |
| Sindh | 57.5% | 42.5% |
| Khyber Pakhtunkhwa | 75.6% | 24.4% |
| Balochistan | 59.1% | 40.9% |

Composition of education spending, Pakistan: government fees 87.8%, private fees 11.3%, other expenses such as tuition 0.9%. Government fees are a larger share in Khyber Pakhtunkhwa (96.8%) and Balochistan (92.6%) than in Punjab (85.1%). The workbook repeats education and medical composition for every province, urban, rural, and quintile.

The Section 3D mean of about Rs 2,650 a month for health episodes sits below the Table 21 national average of Rs 4,605, which the table title places on health and education together. The two sources can be compared only after the Table 21 total is split into health versus education and after Section 3D is reconciled with the Section 6 health items.

### 10.3 Table 7.1 — food insecurity

Source: the one-sheet workbook of the same name. Reference year 2024–25.

| Category | Moderate or severe | Severe |
| --- | ---: | ---: |
| Households | 24.35% | 5.04% |
| Individuals | 23.78% | 4.75% |

These are the official FIES results for SDG indicator 2.1.2. They are not a raw count of yes answers. Citing 24.35% means citing this table. Reproducing it requires the official Rasch threshold, not a rule such as “four or more yes answers.”

---

## 11. Research notes in the folder, and what the data can support

### 11.1 Out-of-pocket spending

`OOPE_HIES_Research_Introduction.pdf` proposes three tasks: measure household out-of-pocket health spending with HIES 2024–25, compare spending and financial burden by income, province, urban or rural residence, and household characteristics, and identify who is most exposed. It cites Zubair, Naz, and Sriram (2024) on socioeconomic inequality in household out-of-pocket spending in Pakistan from 2010–11 to 2018–19.

The files support that design.

| Needed | Where it is |
| --- | --- |
| Spending by person, illness, provider, and cost component | Section 3D |
| Age, sex, relation, marital status | Roster |
| Education | `sec_2ab_education` |
| Employment and cash income | `sec_1b_emp_income` and balance-sheet `x` |
| Province and urban or rural | `province`, `region` |
| Housing and asset context | Sections 5, 7, and 9 |
| Consumption denominator | Balance-sheet `z`, or a purpose-built total from `sec_6a` |
| Weights | Roster `weight` |

`1.docx` goes further and is still inside what these files contain:

1. Compare conditions on total spending, medicines, diagnostics, fees, transport, inpatient share, private-provider share, and household burden. Section 3D is already a person by illness by provider by component record. Blood pressure and diabetes are medicine-heavy. Heart disease and cancer shift toward diagnostics, surgery, and inpatient care.
2. Link health spending to the eight FIES questions. Every household has both a balance sheet and a FIES record. Section 3D is missing for 307 households.
3. Build a wider hardship measure from catastrophic spending, food insecurity, dissaving, borrowing, and sale of gold or jewellery. The balance-sheet lines from Sections 8 and 9 are the place to look for withdrawals, borrowing, and asset sales. Name each `s12d_*` line from the manual before using it.

### 11.2 Hypertension prediction

`Hypertension_Risk_Prediction_Pakistan_Introduction.pdf` proposes a model of hypertension risk among adults in Pakistan using age, BMI, diabetes, smoking, physical activity, education, and income, with comparisons by age, gender, residence, and income. It cites Fatima, Shahzadi, Riaz, Chaudhry, and Choudhary (2024), a case-control study at Aziz Bhatti Shaheed Hospital.

| Proposed input | In this survey |
| --- | --- |
| Age, sex, residence | Yes, on the roster |
| Education | Yes |
| Income | Yes, individual cash earnings and the household balance sheet |
| Diabetes | Only as illness code 19 on a care episode |
| High blood pressure | Only as illness code 21 on a care episode |
| BMI, height, weight | Not collected |
| Smoking status | Not collected. Tobacco is a consumption item group, which is household purchase, not a person’s smoking status |
| Physical activity | Not collected |
| Measured blood pressure | Not collected |

A model can be built for “this adult has a recorded high-blood-pressure care episode.” That outcome misses adults with high blood pressure who did not seek care, and it includes the reporting pattern already in the file: about four in five matched episodes are female, and a handful of episodes are tied to young children. It is not a clinical risk model of the kind the hospital study used.

---

## 12. Practical rules for analysis

1. Join households on `hhcode`. Join people on `hhcode` plus `idc`. In Section 3D the person id is `s3dq03`.
2. Apply `weight` for any statement about Pakistan. Leave it off when describing the sample.
3. Restrict the roster with `s1aq10` = 1 when the population of interest is usual members.
4. Province 2 includes 212 Islamabad households. Split them with `prcode` beginning in 6 if Islamabad must be separate.
5. AJK and Gilgit-Baltistan cannot be estimated from this extract.
6. Use one of Stata or SPSS. They are copies. Read Section 3D and the balance sheet from the RAR.
7. The employment file is the right income file for people aged 10 or older. The balance sheet is the right household income-and-consumption file, with the editing rule made explicit.
8. For food insecurity, either cite Table 7.1 or state that a result is a raw yes-count from `sec_05m4_fies`.
9. For health spending, decide in advance whether Section 3D, the Section 6 health items, or Table 21 is the measure. Document the 307 households with no Section 3D row.
10. Occupation and industry are four-digit codes. The code labels are the sheets referred to in the questionnaire. Those sheets are not in this folder.
11. Several amount columns in livestock, non-farm business, consumption, durables, transfers, and financial assets have blank Stata labels. The question text is in the manual and the PDF forms.
12. The variable `quater` is misspelled in many files. `quarter` is used in pregnancy history, decision making, maternity history, and housing.

---

## 13. Manual map

`Manual-of-Instruction-HIES-2024-25.pdf` is the authority for concepts and for how each question is filled. Its contents, with the manual’s own page numbers, are:

| Manual section | Page |
| --- | ---: |
| Introduction, objectives, interviewer role, supervision, how to interview | 4 |
| Section A, survey information | 15 |
| Section 1A, household roster | 16 |
| Section 1B, employment and income | 22 |
| Section 2AB, education | 28 |
| Section 2C, ICT | 32 |
| Section 3, health | 37 |
| Section 4, marriage and maternity | 56 |
| Section 5M-1, housing | 69 |
| Section 5M-2, water, sanitation, and hygiene | 73 |
| Section 5M-3, solid waste | 78 |
| Section 5M-4, FIES | 80 |
| Section 6, consumption | 85 |
| Section 7, durables | 123 |
| Section 8, transfers | 124 |
| Section 9A, buildings and land | 126 |
| Section 9B, financial assets and loans | 127 |
| Section 10, agriculture | 132 |
| Section 11, non-agricultural establishment | 137 |
| Balance sheet for income and expenditure | 143 |
| Annex I | 145 |

The introduction says the survey’s indicators include literacy, primary enrolment, immunisation, water and sanitation, and the pattern of consumption, expenditure, and income. Interviewers locate sampled households, interview eligible members, check that every required question was asked, and return for members missed on the first visit. Supervisors spot-check households, review questionnaires, observe interviews, and meet enumerators daily.

---

## 14. Limits of this release

| Limit | Consequence |
| --- | --- |
| Completed interviews only | Refusal and non-contact are not in the file. Do not compute a response rate from these data. |
| Four provinces, with Islamabad inside Punjab | No AJK or Gilgit-Baltistan estimates. Islamabad has to be split from `prcode`. |
| No anthropometry and no blood pressure | Hypertension and diabetes exist as reasons for a care episode. |
| 307 households absent from Section 3D | Including them as zero spending and dropping them give different averages. |
| Some Section 3D totals exceed balance-sheet consumption | A catastrophic-spending rate needs a reconciled denominator. |
| Ten blood-pressure episodes linked to children under 15 | Inspect person ids before describing the age pattern of hypertension care. |
| FIES official rate is not a yes-count | Table 7.1 and a homemade score will differ. |
| Occupation and industry labels are outside this folder | Codes are on the person file. Their text is on the code sheets named in the questionnaire. |
| Stata labels are incomplete on several amount columns | Use the manual for livestock, non-farm lines, consumption columns, and the balance-sheet `s12d_*` lines. |
| Two software copies | Analysing both and adding the results would double-count the survey. |
