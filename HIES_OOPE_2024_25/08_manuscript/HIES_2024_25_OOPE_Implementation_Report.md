# Where Households Pay, Which Illnesses Break Them, and What to Cover Next

## Implementation report

**Out-of-pocket health spending in Pakistan, Household Integrated Economic Survey (HIES) 2024–25**

Report date: 26 October 2026.  
This document records the design, the code, the checks, and the estimates that have actually been computed. It is the implementation report for version 3 of the analysis plan (`08_manuscript/HIES_2024_25_OOPE_Implementation_v2.md`) and the decision log (`02_work/analysis_decision_log.md`). Where the two disagree, the log is the record.

**Status, stated first.** Implementation is aligned with version 3 of the plan. The corrections in Section 1.4 are the ones that had to be made before any research-question script was trusted.

**Empirical evidence is preliminary and incomplete.** The data file is built. The survey design is set. The gamma-log model for the private–public total gap has been run on the real files, cross-checked in R, and put through a diagnostic battery. Those ten cell differences were seen before registration. They are adjusted comparisons of totals. They do not answer the six questions. The copied-bill scan has been counted. Section 9B and the food-insecurity file have been opened far enough to fix the variable names, and no coping rate has been computed. Research questions 1, 2, 4, 5 and 6 have not been run on the real files. The component decomposition of the private–public gap has not been run. A first literature pass supports the six questions and narrows two of them. It does not supply the missing estimates. The database runs in PubMed, Scopus and Web of Science, the screening of two papers, and the PHIMC circular on the July 2025 Punjab change are still outstanding, and the plan is not yet registered. Numbers below that come from a synthetic file are labelled as test results. They are not estimates for Pakistan.

---

## Abstract

Households in Pakistan pay a large share of health care themselves. An inpatient benefit and free care at public facilities do not, by themselves, describe where that money goes, which illnesses carry a large inpatient share or a medicines-heavy bill, or which added benefit would move the most households out of catastrophic spending per rupee of household spending removed. This report sets out a six-question analysis of the Pakistan Bureau of Statistics HIES 2024–25 public microdata and records what has been implemented and estimated by 26 October 2026. The empirical evidence for those six questions is preliminary and incomplete.

The extract covers the four provinces. Islamabad sits inside Punjab. Azad Jammu and Kashmir and Gilgit-Baltistan are not in the file used here. Section 3D contributes 113,077 health rows. After linkage on household code and person id, the master file holds 113,065 records. The primary sample, inpatient or outpatient care with an illness recorded, holds 95,327 records. The design uses the processing code as the primary sampling unit, the first three digits of that code as the stratum, and the survey weight. It keeps all 2,153 units, including eight with no health row, in 158 strata, of which nine contain a single unit. Singleton strata are centred in the primary variance and scaled in a sensitivity. The design degrees of freedom are 1,995. The weighted mean of total spending in the primary sample is Rs 9,012.7 (standard error Rs 138.0).

Consumption comes from the Section 6 part-total lines. Item rows do not rebuild those lines. Author-constructed quintiles of paid and unpaid consumption come closest to the published household counts and still miss them by up to 1.8 percent, so they are reported as author quintiles. Health items in the consumption module are 3.36 percent of total consumption, against the published 3.34 percent. The Section 3D household total is 3.50 percent. The two health measures correlate 0.54 at household level.

The primary model for the total private–public gap is a gamma-log generalised linear model on the 8,115 focal inpatient and outpatient records with complete covariates. A modified Park test gives λ = 2.096 (95 percent interval 2.022 to 2.170), which supports the gamma variance. The log link, a residual-on-fitted check, and a ten-decile calibration check do not reject the specification. Out-of-fold error is about Rs 51,000, beside a weighted standard deviation of spending of Rs 54,442 in the same domain. The model is used for adjusted means. It is a poor predictor of an individual bill. Adjusted differences, standardised to each cell’s own covariates, are reported below for eight pre-specified cells and two descriptive cells. They were seen before registration. The cells and the covariates stay frozen. The eight cells do not share a sign. For outpatient high blood pressure, diabetes and heart disease, both the rupee-gap interval and the ratio interval lie above the null, and 77, 81 and 84 percent of the three rounded raw gaps remain after adjustment. Those three percentages are ratios of point estimates, not a confidence interval. Outpatient stroke and inpatient heart disease have rupee-gap intervals above zero and ratio intervals that include 1. Inpatient stroke is lower on both intervals, in the cell where 28.7 percent of the private weight is a copied bill. The estimate that counts each copied bill once has not been run. The three-way interaction of illness, sector and pathway is F = 3.190 on 4 and 1,995 degrees of freedom (p = 0.0127) and is reported, not headlined. An R fit of the same model agrees with the Python fit to at most Rs 0.10 on the cell differences.

A file-wide scan finds 7,415 rows, 6.6 percent of the master file, in which three or more people in one household share the same illness, provider, care type and every component amount. The primary analysis keeps every row. Three pre-specified sensitivities collapse each such bill to the oldest member, with a flu exception, without it, and with an additional rule for a defined pair pattern. Those sensitivities have not been run. Illness profiles, coping comparisons, targeting curves and the eight benefit scenarios are specified and coded, tested on synthetic data, and not estimated on the real files.

The contribution this design is built to make is a named-illness account of pathway, item and provider, a classification of financial harm as a shock or a drain, and a costing of alternative additions to the benefit package. Section 2 says which published studies support each of those questions and which estimate each study does not replace. That contribution is not claimed as established until the six-line literature search is finished, and the empirical evidence for it is preliminary and incomplete. No sentence in this report says that private care causes higher spending, that an illness caused a household to borrow, or that the state would pay the amounts households now pay.

---

## 1. Introduction

### 1.1 The policy problem

Pakistan asks households to pay at the point of care for much of what the health system provides. Out-of-pocket payment was 51.9 percent of total health expenditure in the federal ministry’s 2022 financing review. Three design choices are meant to limit that payment. The Sehat Sahulat Programme pays for hospital admission: the implementing company lists secondary care up to Rs 60,000 and priority diseases up to Rs 400,000 per family per year, with one day before and five days after admission covered, and no outpatient benefit (PHIMC programme page). Outpatient medicines and revisits are outside the package (Durr-e-Nayab, Farooq and Kunwal, 2024). Public facilities are meant to treat patients without a charge. Enrolment was first drawn from the 2010–11 National Socio-Economic Registry at a proxy-means-test score of 32.5, against 16.17 for the Benazir Income Support Programme (Durr-e-Nayab et al., 2024; SDPI and GIZ, 2025), and the programme was later extended to all residents of Khyber Pakhtunkhwa and Punjab (Ministry of National Health Services, Regulations and Coordination, 2022). From 1 July 2025, free treatment under the card ended in Punjab public hospitals. That change is so far documented by a news report of a PHIMC circular (The Express Tribune, 30 June 2025), and the circular itself is still to be obtained.

The three design choices raise an empirical question the aggregate financing accounts do not answer. An inpatient benefit protects a household only against the share of its bill that is an inpatient bill. Free public care protects a household only against the items the facility actually provides. A poverty test protects the households it enrols, which need not be the households whose health bills cross a catastrophic line. The HIES 2024–25 Section 3D module records, for each person with a health row, one main illness, one main provider, one care pathway, and an itemised 12-month bill. That file can be used to put the three design choices next to the bills households report.

### 1.2 One study, six questions

The analysis is one paper in three steps.

| Step | What it asks | Questions |
| --- | --- | --- |
| Where the money goes | Which pathway, which items, and how private and public bills differ after adjustment | RQ1, RQ2, RQ3 |
| Which illnesses carry the heaviest bills | Whether the bill is concentrated in inpatient care or in medicines outside hospital, and how households with that bill cope | RQ5 |
| Who to protect, and with what | Whether a registry could find households at risk of catastrophic spending, and which added benefit would move the most of them per rupee of household spending removed | RQ4, RQ6 |

The six questions, the type of claim each one supports, and the method, are fixed in the plan.

| | Question | Type of claim | Method |
| --- | --- | --- | --- |
| RQ1 | For each named illness, what share of out-of-pocket spending falls outside inpatient care? | Descriptive | Design-weighted ratio of totals |
| RQ2 | Within each illness, sector and pathway, what does the money buy, and what do patients whose main provider was public still pay for? | Descriptive | Design-weighted component shares |
| RQ3 | Which components account for the adjusted difference between private and public spending? | Adjusted comparison | Gamma-log model for the total; cross-fitted augmented inverse-probability weighting for the items; bounds for unmeasured severity |
| RQ4 | Can households facing catastrophic spending be identified from information a targeting programme holds, and how many does a poverty ranking miss? | Prediction | Logistic regression and gradient boosting, folds grouped by sampling unit, leave-one-province-out testing, targeting curves |
| RQ5 | For each named illness, is the financial harm a large inpatient share or a medicines-heavy bill outside hospital, and how do households whose largest bill was that illness cope? | Descriptive, with an adjusted association for coping | Design-weighted cost profiles; household coping markers |
| RQ6 | If one benefit were added, which would move the most households out of catastrophic spending per rupee of household spending removed, and who would gain? | Static microsimulation | Remove covered spending, keep the consumption denominator fixed, recompute catastrophic spending |

RQ1 and RQ2 describe where the money goes. RQ3 describes how the private and public totals differ after adjustment, and, once the decomposition is run, which items make up that difference. RQ5 describes the shape of the bill and the coping markers that sit beside it. RQ4 describes prediction and reach. RQ6 turns a short list of benefits into rupees and households under a first-round assumption. Machine learning is used for flexible adjustment and for prediction. It is not used to describe RQ1, RQ2 or RQ5. RQ6 uses one RQ4 score, and only in two of eight scenarios.

### 1.3 What this report is

The working title of the paper is “Where Households Pay, Which Illnesses Break Them, and What to Cover Next: Out-of-Pocket Health Spending in Pakistan, HIES 2024–25”. This report is the account of how that paper is being built. It covers the data decisions, the design, the models, the validation, the sensitivities, and every result that has been computed. It also lists, in one place, the results that are specified and have not been computed, so a reader does not take a methods paragraph for an estimate.

Language is associational throughout. A person whose main reported illness was high blood pressure is not described as a diagnosed case, and the share of such records is not a prevalence. A household whose largest bill was for stroke is not described as a household the illness caused to borrow. An adjusted private–public difference is not an effect of choosing a private provider. A first-round simulation cost is what households now pay for the covered items, not what the state would pay providers, and not a prediction of how much care people would use if the items were free.

### 1.4 What had to be fixed before any research-question script was trusted

Three corrections were made against the log and the Stata files before the research-question scripts were pointed at the real data.

- The 383 inpatient rows at a pharmacy, shop or lady health worker split into 15 with a facility charge, 125 that are medicines only, and 243 other rows. Of those 243, 237 have a doctor fee and no facility charge.
- The published design keeps all 2,153 sampling units, so the degrees of freedom are 1,995. An earlier standard error used only the 2,145 units present on the health file and had 1,987 degrees of freedom. That earlier figure is superseded.
- Section 6 item rows do not add up to the part-total lines. Part D is not rebuilt from items. The part-total lines stay the consumption source.

A fourth correction came from a sampling unit that contained 34 identical-looking liver or kidney inpatient bills. The pattern was a household bill written onto each member. The same pattern is widespread, so the response is a file-wide rule rather than a decision to drop one unit. The primary analysis keeps every row.

---

## 2. Related work

This section supports the paper. Each question is tied to the studies that justify asking it, and to the estimate those studies do not replace. Sections 2.2 to 2.9 are those studies. Section 2.10 states what the design is built to add. Section 2.11 states which methods papers support the estimators. The empirical answers are preliminary and incomplete: only the total private–public gap has been estimated, and that estimate was seen before registration.

This is not the formal search. Six lines are specified, in PubMed, Scopus, Web of Science, and Google Scholar for citation chasing:

- (a) Pakistan AND out-of-pocket AND (disease OR provider OR component);
- (b) Pakistan AND (Sehat Sahulat OR health card) AND (outpatient OR out-of-pocket OR targeting);
- (c) without the Pakistan restriction: out-of-pocket AND component AND (public OR private) AND disease;
- (d) catastrophic health expenditure AND (machine learning OR prediction OR targeting);
- (e) Pakistan AND (benefit package OR coverage OR simulation) AND (out-of-pocket OR catastrophic);
- (f) (illness OR disease) AND (catastrophic OR coping OR borrowing OR distress financing) AND (Pakistan OR South Asia).

Lines (b), (d), (e) and (f) carry the newer claims. The web pass found no study that compares Sehat Sahulat coverage with where households spend, compares risk-based targeting with a proxy means test for catastrophic spending, or simulates added benefits against catastrophic spending in Pakistan. It found two Indian studies, on lines (c) and (f), that narrow items 4 and 6 in Section 2.10. Until the database lines are run, the contribution sentence stays provisional. The studies below support the questions. They are not substitutes for the unestimated results.

### 2.1 How the literature supports each question

| Question | What the literature supports | What this paper still has to estimate |
| --- | --- | --- |
| RQ1 | Khalid, Raza, Hotchkiss and Soelaeman describe public and private spending, and inpatient and outpatient spending, in the 2013–14 Pakistani survey. They do not report, for a named illness, the share of the bill that falls outside an inpatient benefit. Durr-e-Nayab, Farooq and Kunwal, and the PHIMC package description, establish that Sehat Sahulat pays for admission and not for outpatient care, so that share is the part the current benefit leaves uncovered. | Pathway shares and national totals by illness. Not estimated. |
| RQ2 | Ambade, Sarwal, Mor, Kim and Subramanian show that medicines are the largest share of Indian out-of-pocket spending in both inpatient and outpatient care. They report shares, not a public–private gap. Khalid and colleagues describe composition in Pakistan without the interviewer rule that the provider is the place of care. Bibi and colleagues price medicines in outlets in Balochistan, which is a different object from a household bill. | Component shares by illness, sector and pathway, including what patients whose main provider was a public facility still pay. Not estimated. |
| RQ3 | Khalid and colleagues support a gamma-log model and a Park test on Pakistani out-of-pocket data. Manning and Mullahy support leaving a skewed positive outcome as a generalised linear model. Ram decomposes the public–private hospitalisation gap in the Indian 71st round into components. That decomposition covers hospitalisation only, does not adjust for who uses private care beyond the regression covariates, and gives no bound for unmeasured severity. Chernozhukov and colleagues support cross-fitted augmented inverse-probability weighting and the omitted-confounder bound used for that severity question. | The total-gap model has been run. The ten differences in Section 5.6 are preliminary. They were seen before registration, they are adjusted comparisons, and they are not the component account this question asks for. The item decomposition and the robustness values have not been estimated. |
| RQ4 | Bashir, Kishwar, Nasir and Ali, and Zubair, Naz and Sriram, show that catastrophic spending in Pakistan is unequal and still concentrated among poorer households. They do not test whether information a registry holds can find those households, or how many a poverty ranking misses. Datta, Husain and Asma tie blood-pressure and diabetes medication to catastrophic spending. They do not build a targeting score. | Discrimination, calibration, leave-one-province-out performance, and the targeting curves. Not estimated. |
| RQ5 | Haakenstad, Coates, Marx, Bukhman and Verguet show that a disease label and a household’s catastrophic status are different objects. Kastor and Mohanty report catastrophic spending and distress financing for named diseases in India, for hospitalisation episodes only, so outpatient care and self-medication are outside their estimates. Naz and Sriram show that named conditions in HIES 2018–19 sit higher in the upper tail of spending, on a three-month recall and in households that had both a communicable and a noncommunicable condition. | Illness profiles, shock or drain labels, and coping differences against households whose largest bill was flu or fever. The rule is fixed. Not estimated. |
| RQ6 | Datta, Husain and Asma simulated covering 25, 50 and 100 percent of blood-pressure and diabetes medication recorded in the HIES 2015–16 consumption module. Durr-e-Nayab, Farooq and Kunwal document that outpatient medicines and revisits sit outside Sehat Sahulat. Neither study costs a list of additions against the households each addition would move, on a file that also contains the rest of the illness bill. | The eight scenarios. Not estimated. When they are estimated, the cost is household spending removed, not a payment by the state. |

Shah, Alam and Asghar support the design statement for this survey year (30,123 households, 2,153 units, 158 strata, nine centred singletons, 1,995 degrees of freedom). Their outcome is maternal care. They do not estimate out-of-pocket spending.

### 2.2 Public and private spending in Pakistan, without a named-illness item split

Khalid, Raza, Hotchkiss and Soelaeman analysed the 2013–14 out-of-pocket health expenditure survey, a subsample of the HIES drawn for the National Health Accounts. They described utilisation and spending by sector and by inpatient or outpatient care, and they fitted a gamma-log model. Private inpatient spending was higher than public inpatient spending. They did not find a public–private difference for outpatient spending in that survey. A correction was published on 10 June 2021. Their Park tests, in the range the plan cites as about 2.1 to 2.3, are the precedent for checking the variance family before trusting a gamma mean. The present study uses a later survey, a 12-month illness module, named illnesses, and an item split. The preliminary cells in Section 5.6 are not a revision of the 2013–14 estimate. Three outpatient intervals in this file lie above zero, and the inpatient stroke interval lies below zero. That is a reason to estimate these cells rather than to treat the 2013–14 pattern, a higher private inpatient mean and no public–private outpatient difference, as the expected result.

### 2.3 Medicines for blood pressure and diabetes, and catastrophic spending

Datta, Husain and Asma used the HIES 2015–16 consumption module. Households that spent on blood-pressure or diabetes medication had a higher incidence of catastrophic health expenditure, defined as medical spending above 10 percent of total household expenditure, by 6.7 percentage points after adjustment. They also simulated covering 25, 50 and 100 percent of that medication cost. That paper is the closest Pakistani precedent for a medicines scenario. It does not observe the illness episode, the provider, or the other items on the bill. Scenario S1 in the present study removes medicine spending on outpatient and self-medication rows for five named illnesses in Section 3D. It is a different numerator, a different year, and a household file that also contains the rest of the illness bill.

### 2.4 Inequality in out-of-pocket and catastrophic spending

Bashir, Kishwar, Nasir and Ali measured inequality in out-of-pocket payments and catastrophic spending across three HIES rounds through 2018–19, using concentration indices and a decomposition. Catastrophic spending rose in both the poorest and the richest quintile, and household size, composition, employment and province contributed to the inequality. Zubair, Naz and Sriram decomposed socioeconomic inequality in catastrophic spending between 2010–11 and 2018–19 and found the inequality smaller in the later year and still concentrated among poorer households, with wealth status the main contributing factor. Both papers answer a distributional question. Neither splits a named illness into pathway and item, and neither costs an added benefit against the households it would move.

### 2.5 Disease-related spending in HIES 2018–19

Naz and Sriram studied households in HIES 2018–19 in which at least one member had both a communicable and a noncommunicable condition, and they used quantile regression for the out-of-pocket amount. The recall in that round was three months, and the outcome was transformed to a monthly figure. Spending sat higher in the upper tail for several named conditions, including liver and kidney disease. The present file uses a 12-month recall for every care type in Section 3D, keeps the bill at the person–illness record, and does not restrict the sample to households with both a communicable and a noncommunicable condition. The two designs answer different questions about the same survey series.

### 2.6 Component splits and a component decomposition of the gap, for India

Ambade, Sarwal, Mor, Kim and Subramanian decomposed out-of-pocket spending in the Indian National Sample Survey into medicines, diagnostics, doctor fees, other medical costs and nonmedical costs, for inpatient and outpatient care. Medicines were the largest share in both, and nonmedical costs were large for inpatient care. That paper reports shares. It does not decompose a public–private difference.

Ram decomposed the public–private difference in hospitalisation spending in the National Sample Survey 71st round into cost components, using an Oaxaca-type decomposition. That working paper is the closest precedent for RQ3. It covers hospitalisation only, it does not adjust for who chooses a private provider beyond the regression covariates, and it gives no bound for unmeasured severity. The present decomposition, once run, is additive across eleven components plus an unallocated amount, uses cross-fitted augmented inverse-probability weighting, reports robustness values, covers outpatient as well as inpatient care, and is reported for pre-specified named-illness-by-pathway cells in Pakistan.

### 2.7 Catastrophic spending by disease area, across countries

Haakenstad, Coates, Marx, Bukhman and Verguet used the World Health Surveys to attach catastrophic spending, at 40 percent of capacity to pay, to broad disease areas. A large share of cases could not be tied to a specific cause. Fever, cough or diarrhoea accounted for more of the tied cases than heart disease. The HIES illness list is finer, the threshold used here is the budget-share definition in Sustainable Development Goal indicator 3.8.2 (10 percent and 25 percent of total consumption), and the Pakistani estimates are design-based for one survey year. The cross-country paper is the reminder that a disease label and a household’s catastrophic status are not the same object. RQ5 reports the share of people with a given main illness who live in a catastrophic household. It does not attribute the household’s status to that illness.

Kastor and Mohanty used the same Indian 71st round to report catastrophic spending and distress financing (borrowing, sale of assets, help from others) for sixteen diseases. Their unit is the hospitalisation episode, so outpatient care and self-medication are outside it. That paper is the closest precedent for the coping half of RQ5. The present design uses spending across all care pathways, the shock-or-drain classification, and a comparison against households whose largest bill was flu or fever. Those comparisons have not been estimated.

### 2.8 Medicines on the shelf

Bibi, Ul Haq, Kareem, Ullah, Baloch, Rehman and Nasim surveyed availability and prices of essential medicines in Balochistan with the World Health Organization and Health Action International method. Originator brands were scarce. Public-sector availability of the national essential list was low. That study prices products in outlets. It does not observe what households paid for a reported illness. It is cited so that a high medicine share in Section 3D is not confused with a retail price survey.

### 2.9 The same survey year, used for a different outcome

Shah, Alam and Asghar analysed digital access and maternal care in the HIES 2024–25, among ever-married women with a recent live birth. The paper exists. The DOI 10.3389/frph.2026.1976275 resolves to a PDF published on 9 October 2026. The methods state the four-province sample as 30,123 households in 2,153 primary sampling units and 158 strata, and they handle nine singleton strata with a centred singleton approach, giving 1,995 design degrees of freedom. Their outcome is antenatal care, facility delivery and postnatal care. That design statement is one reason the present study uses centred singletons as the primary variance. The Pakistan Bureau of Statistics sample description remains the authority for how a stratum is defined: urban strata are administrative divisions, and rural strata are districts in Punjab, Sindh and Khyber Pakhtunkhwa and divisions in Balochistan.

### 2.10 What the six questions are built to add

The gaps in Section 2.1 are what the design is built to fill. None of the seven items below is claimed as the first such estimate. The formal search can still find a paper that already does one of them. Only the total private–public gap inside item 4 has been estimated, and that estimate is preliminary.

1. Named illnesses rather than disease groups, with a 12-month recall common to every care type. HIES 2018–19 used three months.
2. The share of spending that falls outside an inpatient benefit, by illness (RQ1).
3. What patients whose main provider was a public facility still pay for, read through the interviewer manual’s rule that the provider is the place of care, not the place of payment (RQ2).
4. A decomposition of the private–public gap into components for named illnesses, in outpatient as well as inpatient care, adjusted for who uses private care by augmented inverse-probability weighting, with bounds on how large an unmeasured severity difference would have to be to remove the gap (RQ3). An unadjusted component decomposition of the hospitalisation gap exists for India (Ram, 2019). The total-gap model has been run. Those ten differences are preliminary: they were seen before registration and they are not the component account. The item decomposition has not been estimated.
5. A comparison of risk-based targeting with a poverty ranking for catastrophic spending, and of the change in prediction when chronic illness is added to registry-type information (RQ4). Not yet run.
6. A classification of named illnesses as shock or drain using spending across all care pathways, including outpatient care and self-medication, with coping compared against households whose largest bill was flu or fever (RQ5). Distress financing by disease has been reported for hospitalisation in India (Kastor and Mohanty, 2018). The rule is fixed. The classification has not been estimated.
7. The first-round cost of alternative additions to the benefit package, set against the households those additions would move out of catastrophic spending (RQ6). The scenarios are fixed. They have not been estimated.

### 2.11 Methods the study borrows

The gamma-log model follows Manning and Mullahy, who set out when a log model should be left as a generalised linear model rather than estimated by ordinary least squares on the logarithm. The modified Park test they describe is the variance-family check used here. The link check follows Pregibon’s idea of adding the square of the linear predictor. The decile calibration check is a design-based version of the Hosmer–Lemeshow grouping of fitted values. Cross-fitting and augmented inverse-probability weighting follow Chernozhukov and colleagues on double or debiased machine learning. The omitted-confounder bounds follow their later “long story short” result on how much residual variation an unobserved factor would need to explain. Gradient boosting follows Friedman. Catastrophic spending follows the budget-share thresholds in Sustainable Development Goal indicator 3.8.2. The food-insecurity items follow the Food Insecurity Experience Scale questions, and the marker used here is deliberately not the official prevalence. Design-based variance follows the Taylor linearisation implemented in the R survey package, with the centred singleton option that package calls `adjust`.

---

## 3. Methods

### 3.1 Data and population

The source is the HIES 2024–25 public microdata released by the Pakistan Bureau of Statistics. The Stata files used are the Section 3D out-of-pocket health module, the balance sheet, the person roster, the interview record, the weight file, education, employment and income, housing, water and sanitation, Section 6 consumption, Section 9 Part B, and the food-insecurity module. Copies of Section 9 Part B and the food-insecurity file were placed in `00_raw/stata` on 21 October 2026. Values in the raw files were not edited.

The analysis extract is the four provinces. Islamabad, 212 households, is inside Punjab in this file. Azad Jammu and Kashmir and Gilgit-Baltistan are not in the extract. The Bureau’s full sample description for 2024–25, including those territories, is larger than the file used here. All counts below refer to the four-province extract.

The household code is `prcode × 1000 + hhno` on every household and is stored as a double, because an 11-digit integer does not survive a single-precision round trip. Person linkage uses `hhcode` and `s3dq03`. Twelve health rows do not match a roster person. Three further rows match a roster id and name a different member on `memno`. Those three stay on `s3dq03`, with `id_conflict` set, because in both sex-specific conflicts `s3dq03` is the woman and `memno` is the man. They are flagged. Dropping them is sensitivity 2. They are in the master file. An early log line that left them out of the master is superseded.

| Step | Records or households |
| --- | ---: |
| Section 3D rows in the source file | 113,077 |
| Unmatched health rows, held in the audit file | 12 |
| Rows kept on `s3dq03` despite a member-number conflict | 3 |
| Rows in the master analysis file | 113,065 |
| Primary sample: inpatient or outpatient, illness recorded | 95,327 |
| Self-medication sample, illness recorded | 13,931 |
| Rows unrelated to illness | 3,807 |
| Households with at least one Section 3D row | 29,816 |
| Completed households with no Section 3D row | 307 |
| Roster households in the design | 30,123 |

Of 113,063 people with a person id, 113,061 have one Section 3D row. The questionnaire allows more than one illness line. In this release, the illness-occurrence field equals 1 on 113,039 of 113,077 rows, and the 38 rows coded 2 do not have a paired first line for the same person. The primary sample contains 95,327 records and 95,326 people. Disease comparisons are comparisons across people. They are not comparisons across several illnesses of the same person. Two conditions in one person, and mixed public and private use by one person, are not observed.

The interviewer manual, page 52, defines the provider as the place of care. Medicines bought outside a public facility are attributed to that public provider. Chronic refills are outpatient care at the last provider visited. Every recorded total is at least Rs 10, so the estimates are conditional on a positive recorded bill. A hypertension record is the 12-month spending of a person whose main reported illness was hypertension. It may include care for something else, and it may omit care the person received for hypertension if that was not the main illness the interviewer recorded.

### 3.2 Components and the total

The total outcome is the stated total, `oope_total`, from the questionnaire total. Eleven components are carried beside it: transport, admission or parchi, doctor fee, medicines, clinical supplies, medical durables, diagnostics, private room, surgery, attendant, and other. A blank component is read as zero. Forty-four records had one blank component, and on every one of them the filled components already equalled the stated total. No record has components above the total. Twenty-three complete records have a positive gap between the stated total and the sum of the components, from Rs 90,000 to Rs 542,250. That gap is stored as `c_unalloc` so that component shares can be checked against the total and so that a later decomposition can add to the total gap. It is a footnote. It is not a bar in the component figure. Fully itemised records number 113,042 of 113,065. A sensitivity restricted to those 113,042 records was specified and then dropped, because it would repeat the main analysis. The early log lines that still prescribe it are marked superseded.

### 3.3 Copied bills

A copied group is three or more Section 3D rows in one household with the same illness, the same provider code, the same care type, and the same amount on every component and on the total. The scan, run before registration and before any research-question outcome, finds 1,911 such groups, 7,415 rows (6.6 percent of 113,065), 1,850 households (6.2 percent of 29,816 households with a health row), and 882 primary sampling units. Flu or fever accounts for 1,436 groups and 5,192 rows. Other illnesses account for 475 groups, 2,223 rows, 469 households and 360 units.

The pattern outside flu is concentrated. Of the 475 non-flu groups, 388 are provider code 1 and 391 are inpatient, typically with no admission, room or surgery charge, and often written onto every usual member, including children. The extra copies, counted as `(n − 1)` times the bill and not as a catastrophic-spending rate, come to about Rs 12.8 million, unweighted, outside one previously inspected unit.

That unit, `29314028`, holds 34 liver or kidney inpatient records: seven households, seven identical within-household bills, provider code 1, no facility charge, children included. Twenty-nine of the 34 meet the group rule. Four are pairs. One is a woman living alone. The rest of the unit, eight households and 23 outpatient rows, mostly flu, looks ordinary. No unit is dropped from the primary analysis. The largest linearised influence of this unit on the liver or kidney inpatient gap is 0.53 of a standard error, below the threshold of one standard error at which a unit would be singled out for removal.

Among the pre-specified cells, copied groups of three or more appear in two private inpatient cells and in no others. Liver or kidney inpatient: 50 of 246 private records, 21.1 percent of the private weight in that cell. Stroke inpatient: 89 of 233 private records, 28.7 percent of the private weight. The public side of both cells has no such row. Outpatient cells for all five focal illnesses, and the heart, hypertension, diabetes and cancer cells, have none.

Flu or fever can be a shared course of ordinary medicines, so it is not automatically treated as a copied bill. The rule that separates the two was fixed before any outcome under the rule was seen.

- **Primary.** Every row is kept.
- **10a.** Every copied group is collapsed to the oldest member, except flu or fever treated as outpatient or self-medication with a shared bill of Rs 10,000 or less. That exception covers 1,360 groups. The Rs 10,000 line sits above the 90th percentile of the outpatient flu groups (Rs 7,300). Flu bills above Rs 10,000 are collapsed: 72 groups, 271 rows, the largest Rs 174,400. Flu coded as inpatient is collapsed: 4 groups, 14 rows.
- **10b.** Every copied group is collapsed, flu included. If 10a and 10b agree, the Rs 10,000 line does not matter and the paper will say so.
- **10c.** The 10a rule, plus each pair that is a non-flu inpatient bill at a private hospital (provider code 1) with no admission, room or surgery charge. There are 238 such pairs: 476 rows, 236 households, 200 sampling units. Of the 238, 120 include a person under 18 and 118 are two adults. Seven are liver or kidney disease and nine are stroke. Other pairs stay in every version.

The tie-break is the oldest member. If ages tie, or age is missing, the lowest person id is kept. The kept row keeps its own amount. Household totals and the Tier B chronic-illness features are rebuilt from the rows that remain, so a copied stroke bill counts as one household member with a chronic illness. The same function, `copy_rule.py`, is the only implementation, and RQ1 through RQ6 call it. None of the three versions has been run on the real files.

The same shape, an inpatient label with no facility charge, flagged 383 pharmacy, shop and lady-health-worker rows. Three of those 383 sit in a copied group of three or more, and 18 sit in a pair. The copy rule does not remove that set. Sensitivity 4 drops the 383 rows as a separate check. Methods will say that private-hospital inpatient spending for stroke and for liver or kidney disease is partly a household bill recorded against each member. A note to the Bureau’s data desk is drafted and has not been sent.

### 3.4 Survey design

The primary sampling unit is `prcode`. The stratum, `pbs_stratum`, is the first three digits of that code. The weight is the sampling-unit weight. The parse produces 158 strata, 2,153 units, and 9 singleton strata. Region and quarter match the corresponding digits of the processing code on every roster row. The number 158 was counted. It was not written in as a constant.

All 2,153 units stay in the design, including the eight with no Section 3D row. Those eight are present as placeholders that keep their roster weight and sit outside any health-record domain, so they contribute zero scores. They are not given zero weight. With them included, the design degrees of freedom are 2,153 − 158 = 1,995. A calculation that drops the eight empty units uses 2,145 units and 1,987 degrees of freedom. That was an earlier health-file check. It is not the published design.

Domain estimates set records outside the domain to zero and compute the variance on the full design. Singleton strata use the centred rule in the primary analysis (`survey.lonely.psu = "adjust"` in R, `singleunit = "centered"` in the Python design). The scaled rule is sensitivity 1. The Python implementation is `svy.py`. The R gamma model uses the same design object.

One mean was reproduced in both languages before any further model was trusted. The primary-sample weighted mean of `oope_total` is Rs 9,012.7, with a centred-singleton standard error of Rs 138.0, on the 2,153-unit design. A second check, printed by `rq3_glm.R` as a maximum relative difference of 2.52 × 10⁻¹⁴, compares that script’s own linearised coefficient standard errors with the variance matrix from the same `svyglm` fit. Both sides of that comparison are in R. The Python twin uses cell indicators rather than the R interaction coding, so its coefficients are not the objects in that check. What agrees across the two languages is the set of cell gaps, to at most Rs 0.10.

### 3.5 Consumption, quintiles, and the health benchmark

Section 6 is the consumption source. Paid parts A, B, C and E, rebuilt from the part-total lines, match the balance sheet. Part D does not, for 11,724 households: Section 6 is higher in 2,060 and lower in 9,664. The gap between rebuilt paid consumption and the balance-sheet total equals the part D gap for 28,655 households, so the balance sheet carries a part D figure that differs from the edited Section 6 line. Total consumption is paid plus unpaid, parts A to D, taken from the part-total lines (item codes 1000, 2000, 4000 and 5000).

Item rows do not replace those lines. Summing item codes 51101–62104 does not recover the part D total for any household. The item sum is about 18 percent of that line (median household ratio 0.17, interquartile range 0.10 to 0.26). Parts A, B, C and E go the other way: median item-to-line ratios are about 2.4, 3.7, 1.6 and 6.2. No value column, and no multiple such as 12 or 26, lines the item sums up with the paid total. Households with a part line almost always have item rows. The shortfall is a property of part D, not a scale factor to apply to the health items.

The health items are already on an annual footing. Summing every value column of codes 61101, 61102 and 62101–62104, and dividing by total consumption, gives a weight-weighted share of 3.36 percent (3.37 percent with person weights). The Bureau reports 3.34 percent. Paid values alone give 3.08 percent. Multiplying the health items by 12 would make the share about 37 percent, so they are not monthly figures waiting to be annualised. Scaling them up by the part D item-to-total ratio would multiply the share by about six and is not used.

No constructed quintile reproduces the Bureau’s published household counts within 1 percent. The closest is paid plus unpaid consumption from the part-total lines, restricted to usual members:

| Quintile | Published households | This construction | Difference |
| ---: | ---: | ---: | ---: |
| 1 | 5,498 | 5,595 | +97 |
| 2 | 5,560 | 5,597 | +37 |
| 3 | 5,870 | 5,876 | +6 |
| 4 | 6,239 | 6,202 | −37 |
| 5 | 6,956 | 6,853 | −103 |

Quintile 1 differs by 1.8 percent and quintile 5 by 1.5 percent. Table 1 will use author-constructed quintiles of monthly per-capita total consumption and will say so. The regression covariate is `cons_q_nonhealth`: population quintiles of per-capita non-health consumption, defined as the part-total aggregate minus the COICOP 06 item rows, unscaled. A sensitivity ranks households on total consumption minus the household’s own Section 3D total, because the two health measures agree in aggregate and differ within households.

The Section 3D household total is 3.50 percent of total consumption. Where both the consumption-module health items and the Section 3D total are positive, the median ratio is 1.0, the sum of the items is 0.95 times the sum of Section 3D, and the household correlation is 0.54. The aggregate comparison does not show Section 3D falling short of the consumption-module health total. The household-level comparison is only moderate, so the two are not treated as the same measurement. Catastrophic spending uses the Section 3D numerator. Concordance with a Section 6 numerator is a sensitivity for RQ4.

### 3.6 Focal illnesses and frozen cells

Five illnesses are focal: high blood pressure (code 21), diabetes (19), heart disease (20), liver or kidney disease (10), and stroke or paralysis (12). Cancer (code 28) is descriptive only. The cells were frozen before the gamma model was run, from a cell-size audit that counted records, households, sampling units and strata, and that did not use a spending model. Public inpatient stroke is 42 records in 41 households, 40 units and 29 strata, so the cell is not one cluster. It stays in the focal set.

Primary-sample record counts:

| Illness | Public outpatient | Private outpatient | Public inpatient | Private inpatient |
| --- | ---: | ---: | ---: | ---: |
| High blood pressure | 814 | 1,732 | 63 | 58 |
| Diabetes | 636 | 1,495 | 75 | 107 |
| Heart disease | 410 | 539 | 158 | 169 |
| Liver/kidney disease | 377 | 603 | 104 | 246 |
| Stroke/paralysis | 89 | 165 | 42 | 233 |

Self-medication records among the focal illnesses exist for hypertension (229) and diabetes (173). The self-medication comparison is limited to those two and to acute illness.

The RQ3 decomposition cells, pre-specified, are outpatient care for all five illnesses, and inpatient care for heart disease, liver or kidney disease, and stroke. Inpatient hypertension and diabetes are reported as descriptive only, because those inpatient cells are small. Seeing the gamma output did not add or drop a cell.

### 3.7 Plausibility flags

Twenty-four rows are flagged as sex-impossible, mostly a female-only event on a male child. Twenty-two are a son, daughter or grandchild, and 21 are under 18. The median age is 4. Ten are a gynaecological illness on a child. Eight are deliveries, all on a child, and those rows are coded unrelated to illness. Six are antenatal reasons. None is a wife’s delivery attached to her husband. Fourteen of the 24 are already outside the disease sample. The ten illness rows stay in the primary file with the flag. Thirty-three further rows are flagged for age inspection (hypertension under 10, or stroke under 5). Sensitivity 3 drops the 24 and the 33 together. The primary analysis drops neither set.

### 3.8 RQ1. Spending outside inpatient care

For illness *d*, the share of weighted out-of-pocket spending in pathway *p* is the weighted sum of spending on records in that pathway, divided by the weighted sum of spending on all illness records in inpatient, outpatient or self-medication care. The headline is the share outside inpatient care, with a linearised 95 percent confidence interval. The weighted national total by illness is reported beside it. The script is `rq12_descriptives.py`. It has not been run on the real files. The primary-sample mean above is a design check, not the RQ1 table.

### 3.9 RQ2. What the money buys

For each focal illness, sector and pathway, the output is the number of records, the number of sampling units, the weighted mean with a confidence interval, the weighted median and interquartile range, and the share of each component. A component share is a ratio of weighted totals, not the mean of household-level shares. The public-sector rows are the answer to what public care still costs, given that the provider is the place of care. Cells with fewer than 30 records or 20 sampling units are flagged. The unallocated amount is stored and footnoted. The script is the same as RQ1 and has not been run for these tables.

### 3.10 RQ3. The adjusted private–public difference, and where it comes from

**Total, primary model.** A gamma-log generalised linear model is fitted to `oope_total` on focal illnesses, inpatient and outpatient, with a positive total. The linear predictor includes the three-way interaction of illness, sector and pathway, and the covariates age band, sex, household size, non-health consumption quintile, province, urban or rural, and quarter. Age bands are 0–4, 5–14, 15–29, 30–44, 45–59, and 60 or older. With twenty cells, five age-band terms, sex, household size, four quintile terms, three province terms, region and three quarter terms, the model has 38 parameters. The design is the full 2,153-unit design. Adjusted private-minus-public differences are standardised to each cell’s own covariate distribution. The Python twin (`rq3_glm_check.py`) uses twenty cell indicators so that the fitted values and the cell differences match the R parameterisation. The coefficients of the two fits are not expected to match line by line. Both have been run. This is the part of RQ3 that has been estimated.

The variance family was checked with a modified Park test: the log of the squared residual is regressed on the log of the fitted mean, and the slope is λ. A slope near 1 supports Poisson, near 2 supports gamma, and near 3 supports inverse Gaussian. The link was checked by refitting a gamma-log model on the linear predictor and its square (Pregibon). The Pearson check is the slope of the raw residual on the fitted mean. The calibration check groups records into ten weighted deciles of the fitted mean and tests the ten mean residuals jointly with a design-adjusted Wald F. The numerator degrees of freedom of that F are the ten deciles, not the four terms of the three-way interaction, and the denominator is the design degrees of freedom adjusted for the ten restrictions (1,995 − 10 + 1 = 1,986). The three-way interaction test uses the unadjusted design degrees of freedom, 1,995, as its denominator. A five-fold, sampling-unit-grouped comparison then compares out-of-fold error for gamma-log, Poisson-log, ordinary least squares on the levels, and log-linear ordinary least squares with Duan smearing.

**Items, not yet estimated.** The decomposition uses cross-fitted augmented inverse-probability weighting. Gradient boosting with a Poisson loss models each of the eleven components and the unallocated amount. Gradient boosting models the probability that the main provider was private, given the covariates, the illness and the pathway. The registered procedure, fixed on 13 December 2026 and amended the same day before any decomposition was seen, repeats five sampling-unit folds on ten pre-specified partitions. The reported gaps are the averages of the partition scores, which add across components. The median of the ten totals is a robustness figure, not the reported total. The interval uses the averaged scores. The spread of the ten totals is reported beside that interval. Primary clipping remains 0.02 to 0.98. Component gaps are reported in rupees and add to the total. A share of the net gap is shown only when that total is at least two design-based standard errors from zero. A directly modelled total is a check against the component sum and the gamma model. This script, `rq3_dml_gap.py`, writes the record-level file the validation suite needs. It has not been run, and it does not yet contain the ten partitions. Section 14 of the plan is the specification.

**Unmeasured severity, not yet estimated.** For each cell the robustness value is the share of residual variation in spending and in provider choice that an unobserved confounder would need to explain to bring the adjusted gap to zero, and the share required for the confidence interval to include zero. Bias bounds at 1, 2, 5 and 10 percent are reported beside it. The same calculation drops, one group at a time, non-health quintile, age band, province, and urban or rural, and sets the robustness value beside the strongest of those four. The method is the omitted-variable bound of Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis. It is a sensitivity. It is not a proof that no such confounder exists. It has not been run.

The three-way interaction test is reported and is not the headline. Its four degrees of freedom are the full interaction: five illnesses, two sectors and two pathways leave (5 − 1) × (2 − 1) × (2 − 1) = 4 terms, and none of those terms was dropped.

### 3.11 RQ4. Targeting catastrophic spending

The unit is the household. All 30,123 roster households enter. A household with no Section 3D row has zero out-of-pocket spending in this numerator.

Catastrophic spending follows indicator 3.8.2. `che10` is a Section 3D household total above 10 percent of total consumption. `che25` uses 25 percent. `che10_out` uses outpatient plus self-medication spending above 10 percent, which is the spending an inpatient benefit does not pay. Households with non-positive total consumption are left missing rather than coded as zero.

Tier A uses information a registry can hold: household composition, the head’s age, sex, marital status, education, employment status, disability, dwelling, assets, water and sanitation, province, and urban or rural. It excludes consumption, income and health spending. Tier B adds reported chronic illness in the household. Section 3D rows exist only where money was spent, so Tier B overstates what a registry would know. That limitation is stated with the result, once the result exists. Sensitivities 10a, 10b and 10c rebuild both the household total and the Tier B features from the rows that remain.

Education is an ordered rank, not the raw grade code. People who never attended are coded 0. People who left school use the completed-grade field. People still in school use the current-grade field, because the completed-grade field is blank for them. Play group, nursery and prep rank below class 1. Code 28, “other”, stays missing. Asset columns are 1 = yes and 2 = no. The value labels stored on two water-and-sanitation items are a copied handwashing question and do not match the binary codes in the file. Those items are kept as categories. The labels are not applied. One employment code marks disability. These names were checked against the Stata files on 20 October 2026.

The models are L2-penalised logistic regression and gradient boosting, fitted with the survey weights. Their hyperparameters are fixed. Predictions are out-of-fold from five sampling-unit-grouped folds. A second check holds out each province in turn. Discrimination uses the weight-weighted area under the receiver operating characteristic curve and the precision-recall curve. Calibration uses the Brier score, calibration-in-the-large, the calibration slope, and a decile plot. Intervals for a fixed set of predictions use 1,000 within-stratum replicates. The contrast between gradient boosting and the proxy means test also uses 200 replicates that refit both models. Those refits are specified and are not in the script yet.

The bootstrap draws n − 1 sampling units with replacement in a stratum of n. A unit drawn m times has replicate weight m × n / (n − 1) times its original weight. A stratum with one unit is kept once, at its original weight. Means and enrolment cuts use the replicate weights. The fold of a record is the fold of its original sampling unit, fixed before the replicates. The operational metrics, the recalibration curve, and the subgroup checks are specified in the plan and have not been run.

The headline figure is a targeting curve: the share of catastrophic households reached when 5 to 50 percent of households are enrolled, under a random draw, a cross-fitted proxy means test (ridge regression of log per-capita non-health consumption on Tier A, poorest first), the actual poorest households, Tier A, Tier B, any chronic illness, and any hospitalised member. The hospitalised rule is a point, because it is the reach of an inpatient benefit rather than a ranking of every household. Capture at 20 percent enrolment is reported by province, urban or rural, and quintile. Permutation importance, the drop in weighted precision-recall area, describes which features improve prediction. It is not read as a cause.

The out-of-fold file includes, for each household, the Tier A gradient-boosting probability of `che10`. Scenario S7 of RQ6 reads that column and no other score. The script is `rq4_targeting.py`. It has not been run.

### 3.12 RQ5. Shock, drain, and coping

**Profiles.** For the five focal illnesses, cancer, and flu or fever, on records with inpatient, outpatient or self-medication care, the profile reports the weighted mean and median cost, the burden (weighted mean of the record total divided by household non-health consumption), the concentration (share of that illness’s weighted spending held by its top 10 percent of records), the inpatient share, the medicine share, the share outside inpatient care, and the catastrophic link (share of these persons who live in a `che10` household). Intervals are design-based.

**Classification, fixed before any profile was seen.** Applied to the point estimates, with the intervals reported beside them:

- Shock: inpatient share of spending at least 50 percent.
- Drain: medicine share at least 70 percent, and the share of spending outside inpatient care at least 80 percent.
- Mixed: neither, or both.

Concentration is not in the rule. Health costs are skewed. Section 9.1 of the data report gives unweighted episode means and medians: high blood pressure Rs 10,839 and Rs 5,200, diabetes Rs 20,106 and Rs 9,600, heart disease Rs 38,410 and Rs 16,200, and cancer Rs 89,211 and Rs 30,500. Those are means and medians. A top-10 percent share of spending cannot be read from them. Figures of about 47 to 57 percent that were sketched by treating those pairs as log-normal are withdrawn. They were not computed from the microdata, and they are not an RQ5 output seen before registration. Concentration stays as the vertical axis of the illness map. The primary cut-offs stay at 50, 70 and 80 percent. A sensitivity specified on 13 December 2026 evaluates 27 combinations of the three cut-offs and has not been run.

Part E of the validation suite checks three cut-offs. The 80 percent outside-inpatient cut-off is the same line as a 20 percent inpatient share, because the two shares add to one. An illness whose 95 percent interval straddles a cut-off is described as “near the shock threshold” or “near the drain threshold”, as Part E reports, or as both. It is not given a firm class label. Part E writes the phrase to `val_e_rq5_wording.csv`. On the synthetic test this rule flagged illnesses the older check had missed. Those synthetic flags are not estimates for Pakistan.

**Coping.** The dominant illness is the main illness on the household’s largest Section 3D bill. The primary reference is households whose largest bill was flu or fever. The 307 households with no Section 3D row, about 1 percent of 30,123, are a secondary comparison. They reported no illness in the year, so they are a small and unusual baseline.

Markers, from Section 9 Part B, over the last year:

| Marker | Rule |
| --- | --- |
| Withdrew savings for consumption | Line 954, amount greater than zero |
| Sold gold, silver or jewellery | Line 956, amount greater than zero |
| Borrowed for household expenditure | Line 964, amount greater than zero, and line 967 equal to 1 |
| Any of the three | |
| Food-insecurity marker, secondary | Any “yes” (code 1) on food-insecurity questions 4 to 8 |

The food marker is a raw count of severe-side items. It is not the official Food Insecurity Experience Scale prevalence, which uses a different scoring rule.

The Section 9 file was opened before any coping rate was computed. It is one row per household per line. The line is the field `code`. The value is `c02`. Codes 954, 956, 964 and 967 are values of `code`, not columns. No household has the same line twice. On 954, 956 and 964, `c02` is a rupee amount. On 967, `c02` is 1 (household expenditure) or 2 (others) when it is filled. The value labels stored on `c02` describe line 967 only. They must not be used to recode the amount lines. A blank line is not a positive marker. No count of households with a coping marker was taken.

For each dominant illness the output is the prevalence of each marker, the difference from flu or fever households, raw and adjusted, the same difference from the 307 households, and the same among `che10` households only. The adjustment is a logistic regression on the household head’s age band, household size, quintile, province and region, with design-based standard errors, standardised to the illness group’s own households. The sentence the paper is allowed to write is “Households whose largest bill was for stroke more often borrowed.” Coping is not attributed to the illness.

The script is `rq5_illness_profiles.py`. It accepts `--copy 10a`, `10b` or `10c`. It has been tested on synthetic data and has not been run on the real files.

### 3.13 RQ6. What to cover next

The simulation is static. For each scenario, covered spending is removed from the household’s Section 3D total, the consumption denominator stays fixed, and `che10`, `che25` and `che10_out` are recomputed. There is no behavioural response. The cost is what households now pay for the removed items. It is not what the state would pay providers, and it is not a prediction of extra use. Section 3D holds one main illness per person, so spending on other illnesses is outside the simulation.

| Code | Benefit | What is removed |
| --- | --- | --- |
| S1 | Chronic outpatient medicines | Medicine cost on outpatient and self-medication rows for the five focal illnesses |
| S2 | All outpatient medicines | Medicine cost on all outpatient and self-medication rows |
| S3 | Diagnostics | Diagnostic cost on all illness rows |
| S4 | Free public inpatient care | The whole bill on public-provider inpatient rows |
| S5 | Inpatient care at any provider | The whole bill on all inpatient rows |
| S6 | Transport for inpatient care | Transport cost on inpatient rows |
| S7 | S1 for the highest-risk 20 percent | As S1, for households in the top 20 percent by the out-of-fold Tier A gradient-boosting probability of `che10` |
| S8 | S1 for the poorest 20 percent | As S1, for households in the poorest 20 percent on the cross-fitted proxy means test |

In S7 and S8, 20 percent is a weighted share of households. S7 uses one score and no other. S8 ranks poorest first on the same proxy means test as the RQ4 curves. The logical order, checked in the script and again in Part F, is that S1 costs no more than S2, and that S7 and S8 cost no more than S1. S5 must equal the RQ1 inpatient total over the same households, those with positive total consumption. Inpatient spending in households with non-positive consumption is logged and is not part of that comparison. A skip audit has already established that no inpatient row lacks an illness, so the equality is a check of the code rather than a substantive finding.

Outputs, each with a design-based interval, under the primary file and under 10a, 10b, 10c and 10d: annual cost in billions of rupees; households moved out of `che10`, `che25` and `che10_out`, as weighted counts and as percentage points; cost per household moved out of `che10`; share of the rupees reaching non-health quintiles 1 and 2; share of `che10` households that receive any of the benefit. Version 10d divides every group of three or more, flu included, and does not divide the pairs in 10c. Partial reimbursement, two common removed-spending budgets, and a benefit-responsive score are specified in the plan as secondary comparisons. They have not been run. The script is `rq6_benefit_simulation.py`. It has been tested on synthetic data for the primary scenarios. It has not been run on the real files, and it cannot be, until RQ4 has written the out-of-fold scores. The script exits unless `HIES_UNLOCK_REAL` is set.

### 3.14 Sensitivities

All of the following were specified before the estimates they protect. None has been run, apart from the design comparison that fixed centred singletons as primary.

1. Scaled singleton variance.
2. Drop the three member-number conflicts.
3. Drop the 24 sex-impossible rows and the 33 age-inspection rows.
4. Drop the 383 inpatient rows at a pharmacy, shop or lady health worker.
5. Six provider groups instead of public or private.
6. Repeat the gap model with spending capped at the weighted 99.5th percentile. The primary analysis keeps all values.
7. Nuisance-model checks for the decomposition, on the first cross-fitting seed and the primary clipping. None replaces gradient boosting. They are a logistic propensity with the gamma outcome, a two-part model, a random forest, and an L2 logistic propensity with an L2 Poisson outcome. Deep learning is not added.
8. Repeat RQ4 with the Section 6 health-item numerator.
9. Repeat RQ3 with quintiles of total consumption minus the household Section 3D total.
10. Copied bills, versions 10a, 10b and 10c, applied to RQ1 through RQ6. Table 2 of the paper shows the primary gap and, for stroke and liver or kidney inpatient, the 10a estimate. Versions 10b and 10c are in the supplement beside that column. An earlier log line that put all three in the main table is superseded. Version 10d, specified on 13 December 2026 and not run on the survey file, applies equal allocation to every group collapsed under 10b, including flu. No flu exemption applies. The pairs added under 10c are not divided. The household total matches 10b. It is an allocation assumption, not a reconstructed individual bill.

Sensitivities 11 to 15 in the plan (repeated cross-fitting, the classification grid, overshoot, the budget comparisons, and the agreement of the two health numerators) were specified on the same date. None has been run.

### 3.15 Validation suite

`validate_eval.py` has two stages. The default stage, `glm`, reruns only the gamma diagnostics, which are already declared as seen. Stage `all` reads the outputs of RQ1 through RQ6 and refuses to start unless the plan has been registered. Parts E and F run only if the RQ5 and RQ6 tables exist.

| Part | What it checks | Status |
| --- | --- | --- |
| B | Park, Pregibon, Pearson, decile calibration, family comparison, sampling-unit influence | Run on the real files |
| A | Design effect, relative standard error, Kish weighting effect, centred against scaled, reliability flags for RQ1 and RQ2 | Locked |
| C | Balance, overlap, effective sample size, nuisance fit, agreement of the decomposition with the gamma model | Locked |
| D | Discrimination, calibration, and paired bootstrap contrasts for the targeting models. The bootstrap draws n − 1 units in a stratum of n and uses the Rao–Wu weights | Locked |
| E | Relative standard errors of the illness profiles; illnesses whose interval straddles a cut-off; the 27 threshold combinations; out-of-fold fit of the coping models | Locked; the coping fit uses sampling-unit-grouped out-of-fold predictions, because an in-sample logistic calibration slope is always 1 and checks nothing |
| F | Cost order of the scenarios, and the spread of the cost per household across copy versions | Locked; the S5 equality is checked inside the RQ6 log |

### 3.16 Exhibits the paper will contain

The main text has six figures and four tables. If space is short, the sample-flow figure and the sample-description table can move. The other five figures and three tables stay.

| Exhibit | Content | Made by | Status |
| --- | --- | --- | --- |
| Figure 1 | Sample flow | Pre-model log | Counts exist |
| Table 1 | Who is in the sample | Descriptives | Not run |
| Figure 2 | Pathway shares by illness | RQ1 | Not run |
| Figure 3 | Component stacks, public against private | RQ2 | Not run |
| Table 2 | Eight cells: raw gap, gamma gap, decomposition gap with interval, robustness value; 10a for two inpatient cells | RQ3 | Gamma column exists; decomposition and 10a do not |
| Figure 4 | The gap split into items | RQ3 decomposition | Not run |
| Figure 5 | Illness map: burden, concentration, catastrophic link, class | RQ5 | Not run |
| Table 3 | Coping against flu or fever | RQ5 | Not run |
| Figure 6 | Targeting curves for `che10` | RQ4 | Not run |
| Table 4 | Scenarios S1–S8 | RQ6 | Not run |

The supplement holds all 29 illnesses, all 15 providers, the self-medication results, the model checks, the decomposition diagnostics, the prediction metrics, design effects, every sensitivity beside the primary result, and the data-quality exhibits (copied bills, inpatient-outlet rows, plausibility flags, quintile agreement).

### 3.17 Software

Python 3.9 builds the master file, the design, the Python gamma twin, and the research-question scripts. R 4.2.3 with survey 4.2-1 fits the primary gamma model. The same binary package, used for the synthetic mean check, is in `01_code/r_lib`. Stata is not installed on the machine used for this work. The Stata `.do` files are a twin of the pre-model pipeline and have not been executed. The Bureau’s files were not edited. Household codes that would overflow a 32-bit integer are stored as doubles. `rq12_descriptives.py`, `rq3_dml_gap.py`, `rq4_targeting.py`, `rq5_illness_profiles.py` and `rq6_benefit_simulation.py` exit unless `HIES_UNLOCK_REAL` is set. It is not set. The machine record for this workspace is `01_code/environment.txt`.

---

## 4. Experimentation

Experimentation here means the checks that were run to decide whether the file, the design and the models do what the plan says. It does not mean a search over specifications after seeing the gaps.

### 4.1 Building the analysis file

The pre-model pipeline was run in Python against copies of the official Stata files. It links health rows to the roster, reconciles components with the stated total, parses the processing code into stratum, region and quarter, flags sex-impossible and age-impossible rows, builds consumption from the part-total lines, and writes the master file, the roster, the consumption file and the quintile file. The same steps exist as Stata scripts and have not been executed. Re-runs were used to correct two file-construction errors that the log records: the audit file had briefly contained every unmatched roster person rather than the 15 health rows with a linkage problem (12 unmatched and 3 member-number conflicts), and the fully itemised definition had to require all eleven components to be present. Both corrections were made before any spending model.

### 4.2 Design cross-check

The stratum parse was checked by confirming that digit IV of the processing code equals region on every roster row and digit V equals quarter. The resulting 158 strata, 2,153 units and 9 singletons were then compared with the published description of this four-province sample and with the design statement in Shah, Alam and Asghar. The primary-sample mean and its standard error were computed in Python and in R on the same full unit list. They agree at Rs 9,012.7 and Rs 138.0. A fit that omitted the eight empty units would have reproduced the superseded 1,987-degree-of-freedom standard error. The R design option and the Python design option were required to be the centred rule before that comparison was accepted.

### 4.3 Two implementations of one gamma model

The R model uses the survey package’s gamma family with a log link and the three-way formula. The Python twin uses iteratively reweighted least squares and a cell-indicator design matrix, so the cell predictions can match even though the coefficient vector is parameterised differently. Both were run on the real 8,115-record domain. The cell gaps agree to at most Rs 0.10. The figure 2.52 × 10⁻¹⁴ is a different check: inside `rq3_glm.R`, the hand-calculated linearised coefficient standard errors against `svyglm`’s own variance matrix. It is not a Python-to-R comparison of coefficients. The Park slope agrees across the two fits. The Wald statistic is taken from the R fit. Seeing these outputs is recorded in the decision log as having happened before registration. The cells and the covariates were not changed afterwards.

### 4.4 The diagnostic battery

Part B of the validation suite was run on the real files with `--stage glm`. It recomputes the Park slope, the Pregibon coefficient, the Pearson slope and the decile test with design-based standard errors, compares four mean functions out of fold, and lists the most influential sampling unit in each pre-specified cell. The stage refuses to continue into the locked parts. The figure `val_b_glm_diagnostics.png` shows the decile residuals, the Park scatter, and the family comparison.

### 4.5 Synthetic file

`make_synthetic.py` builds files that use the real variable names and a known design, including planted copied bills and a known private–public gap. On that file, with the confounder observed, the eight pre-specified cell intervals covered the true gap, the doctor-fee and diagnostic components were recovered, and medicines and transport were centred on zero. With the confounder only partly observed, as a coarse quintile, the adjusted gaps stayed above the truth. That is the pattern the robustness values are there to quantify. The synthetic gaps are not estimates for Pakistan.

The copy rule was then tested by planting copied bills in 155 households. Version 10b dropped 559 rows, which is the count the planting implied, and every kept row was the oldest member’s. The benefit script, on the same synthetic file, matched the inpatient total to the rupee in all four copy versions, and the cost-order checks passed. An early coping-model check reported an in-sample calibration slope. That slope is identically 1 for a logistic regression and was replaced by a sampling-unit-grouped out-of-fold slope. Each of RQ5 and RQ6 runs in about two seconds on 6,000 synthetic households.

The synthetic illness profiles placed heart disease, liver or kidney disease and stroke near a 50 percent inpatient share. Part E flagged them, and they changed class when the cut-off moved to 40 or 60 percent. The updated Part E, which also checks the drain cut-offs, flagged hypertension as near the drain threshold. The older Part E had missed that flag because it did not check the 20 percent inpatient line. Those names are properties of the synthetic file.

### 4.6 What was deliberately not done

The research-question scripts were not run on the real files in order to inspect pathway shares, component shares, targeting curves, illness classes, coping rates, or scenario costs. The decomposition script was not run. Stage `all` of the validation suite was not run. No covariate was added after the gamma gaps were seen. No cell was dropped because its interval included zero. The sampling unit with 34 repeated liver or kidney bills was not dropped. The Rs 10,000 flu line was not retuned after the copy count.

---

## 5. Results

The empirical evidence in this section is preliminary and incomplete. Sections 5.1 to 5.5 record the file, the design, the consumption checks, the copy scan, and the coping-file names. Sections 5.6 and 5.7 record the gamma-log model for the total private–public gap. That model was seen before registration. It answers none of RQ1, RQ2, the item decomposition, RQ4, RQ5 or RQ6. Section 5.8 is the reading of those estimates that the paper can use. Section 5.9 lists the estimates that are still missing. Record counts in Section 5.8 are not spending shares. No number in this section is a national pathway share, a component share, a targeting result, an illness class, a coping rate, or a benefit-scenario cost.

### 5.1 The file the estimates use

The master file contains 113,065 linked records from 29,816 households, inside a design of 30,123 households, 2,153 sampling units and 158 strata. The primary sample contains 95,327 records. Self-medication with an illness recorded contains 13,931 records. Rows unrelated to illness number 3,807. Twelve health rows are unmatched and stay in the audit file. Three member-number conflicts stay in the master on `s3dq03`.

Component reconciliation leaves 113,042 fully itemised records, 23 records with a positive unallocated amount, and no record whose components exceed the stated total. Twenty-four rows are flagged as sex-impossible and 33 for age inspection. They remain in the primary file.

### 5.2 The design check

On the published design, the weighted mean of total spending in the primary sample is Rs 9,012.7, with a standard error of Rs 138.0. That standard error uses centred singletons and all 2,153 units. It is a check that Python and R implement the same design. It is not a result about a particular illness, and it is distinct from the mean inside the gamma-model domain, which is restricted to focal inpatient and outpatient records with a positive total.

### 5.3 Consumption and the two health measures

Author quintiles from paid and unpaid part-total consumption miss the Bureau’s household counts by +97, +37, +6, −37 and −103 households. The largest relative miss is 1.8 percent. The quintiles used in adjustment are therefore described as author-constructed quintiles of non-health consumption.

Health items in the consumption module are 3.36 percent of total consumption, against the Bureau’s 3.34 percent. The Section 3D household total is 3.50 percent. Where both are positive, the median ratio is 1.0, the items sum to 0.95 of the Section 3D sum, and the household correlation is 0.54. Section 3D is the numerator for catastrophic spending. The consumption-module items are the subtraction that defines non-health consumption. They are not interchangeable at household level.

### 5.4 Copied bills, counted and not yet removed

The copy scan is a data-quality result, not an RQ5 or RQ6 outcome. It is reported here because the count is an input to the methods.

| Quantity | Count |
| --- | ---: |
| Copied groups (three or more identical rows) | 1,911 |
| Rows in those groups | 7,415 (6.6% of 113,065) |
| Households | 1,850 (6.2% of 29,816) |
| Sampling units | 882 |
| Flu or fever groups / rows | 1,436 / 5,192 |
| Other illnesses, groups / rows / units | 475 / 2,223 / 360 |
| Flu groups left unchanged by version 10a | 1,360 |
| Flu groups above Rs 10,000 | 72 (271 rows; largest bill Rs 174,400) |
| Flu inpatient groups | 4 (14 rows) |
| Pairs added by version 10c | 238 (476 rows, 236 households, 200 units) |

Private liver or kidney inpatient care contains 50 copied records out of 246, equal to 21.1 percent of that cell’s private weight. Private stroke inpatient care contains 89 copied records out of 233, equal to 28.7 percent of that cell’s private weight. No other focal cell contains a copied group of three or more. The primary estimates keep the rows. The sensitivities that collapse them have not been run, so this report does not contain a second gap for those two cells.

### 5.5 Section 9B and the food-insecurity file

Both files open, have the names the coping script expects, and were not used to compute a rate. Line 967 is a purpose code, 1 or 2, and not a rupee amount. The labels on the value field belong to that line only. Questions 4 to 8 of the food-insecurity module are present, with yes coded 1. The official scale was not calculated.

### 5.6 Adjusted private–public differences for the total

Everything in this section and in Section 5.7 was seen before the analysis plan was registered. It is reported as an output of the frozen model, not as a registered finding.

These differences come from the gamma-log model. They are standardised to the covariate distribution of the people in that cell. A positive number means the adjusted mean was higher for people whose main provider was private. The interval is a 95 percent design-based interval. The eight rows marked pre-specified are the cells the paper’s gap table will carry. The last two rows are descriptive because the inpatient cells are small. They are shown so that the full set of focal inpatient and outpatient totals is on the record. The component split of these gaps has not been estimated. The robustness values have not been estimated.

The model domain is 8,115 records. No focal inpatient or outpatient record was dropped for a missing covariate. The model has 38 parameters and converged in 18 iterations of iteratively reweighted least squares. Dispersion is 2.535. The design is 2,153 units, 158 strata, 9 singletons, 1,995 degrees of freedom, centred singletons.

| Cell | Records (private / public) | Raw gap (Rs) | Adjusted gap (Rs) | 95% interval | Ratio |
| --- | ---: | ---: | ---: | --- | ---: |
| High blood pressure, outpatient | 2,546 (1,732 / 814) | 5,868 | 4,763 | 3,559 to 5,966 | 1.64 |
| Diabetes, outpatient | 2,131 (1,495 / 636) | 13,002 | 9,989 | 7,389 to 12,590 | 1.73 |
| Heart disease, outpatient | 949 (539 / 410) | 15,488 | 12,975 | 8,841 to 17,110 | 1.72 |
| Liver/kidney disease, outpatient | 980 (603 / 377) | 3,605 | 931 | −3,163 to 5,024 | 1.05 |
| Stroke/paralysis, outpatient | 254 (165 / 89) | 20,054 | 16,705 | 500 to 32,910 | 1.80 |
| Heart disease, inpatient | 327 (169 / 158) | 44,540 | 49,305 | 9,510 to 89,100 | 1.83 |
| Liver/kidney disease, inpatient | 350 (246 / 104) | 15,573 | 16,475 | −5,110 to 38,059 | 1.44 |
| Stroke/paralysis, inpatient | 275 (233 / 42) | −31,280 | −20,668 | −37,212 to −4,123 | 0.47 |
| High blood pressure, inpatient (descriptive) | 121 (58 / 63) | 8,217 | 2,941 | −16,760 to 22,642 | 1.15 |
| Diabetes, inpatient (descriptive) | 182 (107 / 75) | 24,673 | 19,188 | 4,640 to 33,735 | 2.07 |

Ratio: adjusted private mean divided by adjusted public mean. Source: `06_logs/rq3_glm.log` and `04_tables/rq3_glm_cells.csv`. Rounded to the rupee. The Python twin agrees to at most Rs 0.10. The largest difference is the inpatient stroke gap.

Reading the pre-specified cells as adjusted comparisons, and only as that:

- For outpatient high blood pressure, diabetes and heart disease, people whose main provider was private had higher adjusted mean spending. The intervals lie above zero. Adjustment moved the outpatient gaps down relative to the raw gaps for those three illnesses.
- For outpatient liver or kidney disease, the adjusted difference is Rs 931 and the interval includes zero.
- For outpatient stroke, the adjusted difference is Rs 16,705. The interval runs from Rs 500 to Rs 32,910, so the point estimate is large relative to the precision of a cell with 254 records.
- For inpatient heart disease, the adjusted difference is Rs 49,305, with an interval from Rs 9,510 to Rs 89,100.
- For inpatient liver or kidney disease, the adjusted difference is Rs 16,475 and the interval includes zero. This cell contains the copied private-hospital bills described above. The primary estimate keeps them. A collapsed estimate does not yet exist.
- For inpatient stroke, the adjusted private mean is Rs 20,668 lower than the adjusted public mean, and the interval lies entirely below zero (Rs 4,123 to Rs 37,212 lower). The raw gap has the same sign. This cell also contains copied private-hospital bills, 28.7 percent of the private weight. The public side has none. The negative sign is a property of the totals as recorded. It is not an estimate of the effect of choosing a private hospital, and it is not yet accompanied by the item split that would show which components produce it.

The interaction of illness, sector and pathway is F = 3.190 on 4 and 1,995 degrees of freedom, p = 0.0127. The test is on the log scale. It asks whether the private-to-public ratio differs between inpatient and outpatient care by the same amount for every illness. It does not test the rupee gaps, which differ across cells even without the interaction because the cell means differ. The point ratios run from 1.05 to 1.80 for outpatient care and from 0.47 to 1.83 for inpatient care. The interval for the ratio is not the same object as the interval for the rupee gap. Both exclude the null for outpatient high blood pressure (ratio 1.43 to 1.85), outpatient diabetes (1.48 to 1.99) and outpatient heart disease (1.41 to 2.02), and both exclude it for inpatient stroke, where the ratio interval is 0.19 to 0.75. For outpatient stroke and inpatient heart disease, the rupee-gap interval excludes zero and the ratio interval includes 1 (0.80 to 2.81, and 0.94 to 2.72). Inpatient diabetes, which is descriptive only, has the same split: the rupee-gap interval excludes zero and the ratio interval is 0.89 to 3.25. A cell is called higher or lower from the rupee-gap interval. Where the ratio interval includes 1, the proportional comparison is not settled. The test is not a headline result.

These ten differences, the Park test, this Wald test, and the diagnostic battery were all seen before the analysis plan was registered. Registration has to say so. They are not a licence to refit the model.

### 5.7 Does the gamma model fit well enough to carry those means?

The modified Park slope is 2.096 (95 percent interval 2.022 to 2.170). The interval covers 2 and excludes 1 and 3. The variance family is gamma. Khalid and colleagues had found slopes in a similar range on an earlier Pakistani survey. That agreement is about the family, not about the size of any gap.

The Pregibon coefficient on the square of the linear predictor is 0.006 (interval −0.043 to 0.054, p = 0.82). The slope of the raw residual on the fitted mean is −0.002 (interval −0.236 to 0.232, p = 0.99). Neither check supplies evidence against the log link or against a residual that is unrelated to the fitted value.

Mean residual by weighted decile of fitted spending:

| Decile | Mean fitted (Rs) | Mean observed (Rs) | Mean residual (Rs) | Standard error | Records |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 5,373 | 5,468 | 95 | 287 | 925 |
| 2 | 8,349 | 8,450 | 102 | 452 | 854 |
| 3 | 10,523 | 9,850 | −674 | 761 | 798 |
| 4 | 12,514 | 14,173 | 1,659 | 827 | 822 |
| 5 | 15,433 | 14,834 | −599 | 833 | 823 |
| 6 | 17,864 | 16,010 | −1,854 | 797 | 741 |
| 7 | 21,204 | 20,406 | −797 | 1,232 | 815 |
| 8 | 26,907 | 28,933 | 2,026 | 2,051 | 769 |
| 9 | 34,675 | 32,130 | −2,545 | 1,660 | 788 |
| 10 | 67,643 | 70,529 | 2,886 | 5,150 | 780 |

The joint test of these ten mean residuals is F = 1.52 on 10 and 1,986 degrees of freedom, p = 0.13. There is no strong evidence of a systematic misfit by decile. Two deciles sit away from zero on their own, with opposite signs and no trend across the range: decile 4 is 2.0 standard errors above zero (+1,659) and decile 6 is 2.3 standard errors below zero (−1,854). The top decile is where the money is: mean fitted spending is about Rs 67,600 and the residual standard error is about Rs 5,200. Individual bills in that decile are not pinned down by the mean function. That is a separate statement from the behaviour of the decile mean.

Out-of-fold error, five folds grouped by sampling unit:

| Mean function | Weighted RMSE (Rs) | Weighted MAE (Rs) | Mean bias (Rs) | Largest absolute decile bias (Rs) | Negative predictions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gamma, log link | 51,042 | 19,397 | 36 | 3,059 | 0 |
| Poisson, log link | 51,093 | 19,514 | −53 | 2,814 | 0 |
| Ordinary least squares on the level | 51,523 | 20,397 | −28 | 8,591 | 581 |
| Log-linear ordinary least squares, with smearing | 51,184 | 19,209 | 309 | 9,307 | 0 |

The weighted standard deviation of spending in this domain is Rs 54,442. The gamma root-mean-square error is 0.94 of that standard deviation. The gamma mean is nearly unbiased (Rs 36). Ordinary least squares on the level produces 581 negative predictions, which a spending mean cannot be. Log-linear ordinary least squares with smearing has a smaller absolute error and a mean bias of about Rs 309, and its worst decile bias is about three times the gamma figure. Gamma and Poisson are nearly indistinguishable out of fold, and Poisson has the smaller worst-decile bias (Rs 2,814 against Rs 3,059). Both use a log link for the mean. They differ in the weight given to large bills, so the fitted means are not the same. Gamma is retained because the Park test selects its variance function, which makes it the more efficient of the two, because it cannot predict a negative bill, and because its decile bias is smaller than the two ordinary-least-squares alternatives. It is retained for adjusted cell means. It is not a model for predicting a person’s recorded bill. A root-mean-square error almost as large as the standard deviation is how that limit should be stated.

The most influential sampling unit in each pre-specified cell, measured as the linearised change in the gap divided by the gap’s standard error:

| Cell | Unit | Influence, in standard errors | Records in the cell in that unit |
| --- | --- | ---: | ---: |
| High blood pressure, outpatient | 25214020 | 0.37 | 4 |
| Diabetes, outpatient | 21022022 | 0.29 | 4 |
| Heart disease, outpatient | 35021157 | −0.35 | 2 |
| Liver/kidney disease, outpatient | 33021033 | −0.43 | 1 |
| Stroke/paralysis, outpatient | 26311005 | 0.74 | 1 |
| Heart disease, inpatient | 22112006 | 0.55 | 1 |
| Liver/kidney disease, inpatient | 29314028 | −0.53 | 34 |
| Stroke/paralysis, inpatient | 26024020 | −0.69 | 1 |

No unit moves a pre-specified gap by a full standard error. The liver or kidney inpatient unit with 34 records is the copied-bill unit already described. Its influence is −0.53 of a standard error. It stays in the primary analysis. The stroke outpatient unit at 0.74 of a standard error is one record. It also stays.

### 5.8 What these estimates already support

The numbers in Sections 5.1 to 5.7 were computed before this reading. The reading does not add a model, a cell, or a covariate. It is the part of the paper a reader can use while RQ1, RQ2, the item decomposition, RQ4, RQ5 and RQ6 remain unestimated.

**One private–public figure is the wrong summary.** The eight pre-specified cells do not share a sign. The point ratios of adjusted means run from 1.05 to 1.80 for outpatient care and from 0.47 to 1.83 for inpatient care. The Wald test on the log scale (F = 3.190 on 4 and 1,995 degrees of freedom, p = 0.0127) asks whether that ratio shifts between inpatient and outpatient care in the same way for every illness. The cell intervals, not the range of point ratios, are the result. For three outpatient illnesses both the rupee-gap interval and the ratio interval lie above the null. For inpatient stroke both lie below it. For outpatient stroke and inpatient heart disease the rupee-gap interval excludes zero and the ratio interval includes 1. An inpatient benefit and an outpatient medicine benefit are different objects in this file, which is why the Sehat Sahulat package, admission without an outpatient benefit, cannot be judged from a single sector gap.

**Three outpatient illnesses are higher on both intervals, and 77, 81 and 84 percent of the rounded raw gaps remain.** For outpatient high blood pressure, diabetes and heart disease, the rupee-gap interval and the ratio interval both lie above the null. The three percentages are 4,763/5,868, 9,989/13,002 and 12,975/15,488. They are ratios of the rounded point estimates. They are not a confidence interval. Who uses private care accounts for a part of those three gaps. Most of each raw gap remains. Outpatient stroke has a rupee-gap interval from Rs 500 to Rs 32,910, so the gap interval excludes zero, and 83 percent of its rounded raw gap remains. Its ratio interval is 0.80 to 2.81 and includes 1, so the proportional comparison is not settled. Outpatient liver or kidney disease has an adjusted gap of Rs 931, and both intervals include the null.

**Inpatient care is a different pattern, and two of the cells a reader will argue about are the copied-bill cells.** Inpatient heart disease has an adjusted gap of Rs 49,305. Adjustment makes that gap about 11 percent larger than the raw gap. The rupee-gap interval runs from Rs 9,510 to Rs 89,100, and the ratio interval is 0.94 to 2.72, which includes 1. The proportional comparison is not settled, and the rupee interval is too wide to quote as a single amount. Inpatient liver or kidney disease includes the null on both intervals, and 21.1 percent of the private weight is a copied group of three or more. That 21.1 percent was recomputed from the master file as the survey weight on 50 of 246 private records. Inpatient stroke has the opposite sign on both intervals: the adjusted private mean is Rs 20,668 lower, the rupee-gap interval lies entirely below zero, the ratio interval is 0.19 to 0.75, and 66 percent of the absolute rounded raw gap remains after adjustment. Copied groups are 28.7 percent of the private weight in that cell, recomputed as the survey weight on 89 of 233 private records, and none of the public weight. The sign is a property of the totals as recorded. The estimate that counts each copied bill once has not been run, so the sign is not yet known to survive that count. The public inpatient stroke cell is 42 records. The cell stays. Dropping it because the sign is unexpected would be a change after seeing the output.

**A one-standard-error rule would have kept the copied-bill unit.** The influence table is what showed 34 liver or kidney inpatient records in sampling unit 29314028. That unit moves the gap by 0.53 of a standard error, so a rule that drops a unit only at one standard error would have kept it. Inspecting those 34 records is what started the file-wide scan. The scan then found the same pattern in other units. Among the focal cells it is confined to these two private inpatient cells. The most influential inpatient-stroke unit has one record and is not one of the copied rows. No pre-specified cell has a unit at or above one standard error. The largest influence is 0.74, one stroke outpatient record. The primary analysis keeps every row. Versions 10a, 10b and 10c are the pre-specified response. Re-checked on the master file: the 34 records are seven households, each with one identical bill, provider code 1 and no facility charge; 29 rows are in groups of three or more, four are in pairs, and one is a woman aged 55. Sixteen of the 34 are under 18.

**The inpatient code is not an admission.** Of 383 inpatient rows at a pharmacy, shop or lady health worker, 15 have a facility charge, 125 are medicines only, and 237 of the remaining 243 have a doctor fee and no facility charge. Three of the 383 sit in a copied group. The copy rule leaves this set in place. Sensitivity 4 is the check that drops it. Sehat Sahulat pays for admission. A care-type code with no facility charge is a different object. Pathway shares and the inpatient scenarios have to be read with that check, and those shares have not been estimated.

**Record mix is not spending mix.** Among the inpatient and outpatient records in the cell table, unweighted, the inpatient records are 121 of 2,667 for high blood pressure (4.5 percent), 182 of 2,313 for diabetes (7.9 percent), 327 of 1,276 for heart disease (25.6 percent), 350 of 1,330 for liver or kidney disease (26.3 percent), and 275 of 529 for stroke (52.0 percent). Self-medication rows, 229 for high blood pressure and 173 for diabetes, sit outside those ratios. These are counts of records. They are not shares of rupees and not shares of the population. They are enough to show that an admission-only benefit meets a different record mix for stroke than for high blood pressure. The spending share, which is RQ1, can still be large for an illness with few inpatient records, because the bills are skewed. In the data-report file description, unweighted episode means are about twice the medians for high blood pressure (Rs 10,839 against Rs 5,200) and diabetes (Rs 20,106 against Rs 9,600), and about three times the median for stroke (Rs 26,165 against Rs 8,050). Those means match an unweighted calculation on the master file, except high blood pressure: the master has 2,896 records and a mean of Rs 10,842, and the data report’s Rs 10,839 uses 2,897 episodes. Those means and medians are not design-weighted, and they are not the RQ5 concentration metric. A top-10 percent share was not computed.

**Medicines already dominate an unweighted split for the common chronic illnesses.** The same file description puts medicines at 81 percent of high-blood-pressure episode rupees, 82 percent for diabetes and 63 percent for heart disease. Liver or kidney disease and stroke were not split there. Those percentages are not the design-weighted component shares RQ2 will report. They are the reason RQ2 and the medicine scenarios are the estimates that would make the benefit question usable. Until those estimates exist, the percentages stay a file description.

**The model is for these means.** The gamma root-mean-square error is Rs 51,042 against a weighted standard deviation of Rs 54,442 in the same domain. The joint decile test does not show a systematic failure. Decile 4 is 2.0 standard errors above zero and decile 6 is 2.3 standard errors below zero, with opposite signs. The model does not identify which person’s recorded bill will be large. Targeting is RQ4, and RQ4 has not been run. The two health measures agree in aggregate, 3.36 and 3.50 percent of consumption, and correlate 0.54 within households, so a catastrophic rate built on Section 6 and a rate built on Section 3D are different indicators. The data report’s working figure, about 10.9 percent of households at or above 10 percent of balance-sheet consumption, uses a different denominator and is not this paper’s catastrophic rate. The paper’s indicator has not been estimated. Author quintiles miss the published household counts by up to 1.8 percent and have to be named as author quintiles.

**What a reader can take from this report, and what has to wait.**

| Usable now | Still missing |
| --- | --- |
| For three outpatient illnesses, both the rupee-gap interval and the ratio interval lie above the null. Across those three, 77, 81 and 84 percent of the rounded raw gaps remain. That is three point ratios, not a confidence interval. | The items that make each gap, and the robustness values. |
| Inpatient stroke is lower on both intervals, and 28.7 percent of its private weight is copied. Outpatient stroke and inpatient heart disease have a rupee-gap interval above zero and a ratio interval that includes 1. The collapsed estimate does not exist. | Versions 10a, 10b and 10c on the real files. |
| The influence table showed the 34-record unit. A one-standard-error rule would have kept it. The inpatient code includes outlet rows that are not admissions. | RQ1 spending shares, which are the quantity an admission-only benefit leaves uncovered. |
| Means are not typical bills, and the gamma model is not a targeting tool. The two health numerators are not interchangeable within households. | RQ2 component shares, RQ4 targeting curves, RQ5 classes and coping, and RQ6 scenario costs. |

The cells and the covariates stay frozen. The stroke sign is not a reason to drop the cell or to refit the model. Registration has to declare that this pattern, like the ten differences it reads, was seen before registration.

### 5.9 Results that are specified and have not been estimated

The following are not omitted by accident. They are locked until the literature search, the Sehat Sahulat primary sources, and registration are done. This report does not invent them.

- RQ1 pathway shares and national totals by illness.
- RQ2 component shares, means and medians by illness, sector and pathway, including what patients of public facilities pay.
- The item decomposition of each private–public gap, the overlap and balance checks, and the robustness values.
- RQ4 discrimination, calibration, leave-one-province-out performance, and the targeting curves.
- RQ5 illness profiles, shock or drain labels, and coping differences.
- RQ6 costs, households moved, cost per household, and the share of each benefit reaching the poorest two quintiles.
- All sensitivities in the plan, including 10a, 10b, 10c and 10d, and items 11 to 15.
- Parts A, C, D, E and F of the validation suite on the real outputs.
- The registered Monte Carlo, 200 replicates for the two correctly specified conditions and 80 for the stress conditions. A shorter synthetic check is in `06_logs/synthetic/`. It is not that study and it is not an estimate for Pakistan. Coverage failed, as expected, when both nuisance models were wrong and when severity was omitted.

Synthetic passes for the copy rule, the scenario checks, and the wording rule are described in Section 4. They are test results.

---

## 6. Limitations

**One illness and one provider per person.** The questionnaire allows repeated illness lines. This public file almost never has them. A person’s other conditions, and any care from a second provider, are invisible. Mixed public and private use cannot be separated from “main provider”.

**The provider is the place of care.** Medicines bought at a shop after a public visit are attributed to the public provider. A public outpatient medicine share is therefore not evidence that the facility dispensed the medicine. It is evidence about what the household paid around that episode. The manual’s rule is what makes that reading legitimate, and it is also what makes a naive reading illegitimate.

**Positive bills only.** Totals below Rs 10 are not in the file. Means are conditional on a recorded positive amount. Households that needed care and spent nothing, or that spent an amount the interviewer did not record, are not in the person-level means. They are in the household file as zeros when they have no Section 3D row.

**Copied bills.** For private inpatient stroke and liver or kidney disease, a substantial share of the private weight is a household bill written onto each member, including children. Keeping every row is the primary choice. It does not delete spending. It can change the weight on the cell mean and the count of people with that illness. Whether the copied bills pull that mean up or down has not been measured, because the collapsed estimates have not been run. The same shape appears on 383 inpatient rows at outlets that are not hospitals. Three of those rows are inside a copied group. The copy rule does not solve the outlet problem. Sensitivity 4 is the check that drops those rows.

**Consumption is not the Bureau’s published quintile.** The closest construction misses the published counts by up to 1.8 percent. Adjustment uses author quintiles. Table 1 has to say so. Part D of Section 6 does not match the balance sheet for 11,724 households, and item rows are not a repair. Non-health consumption subtracts consumption-module health items that correlate only 0.54 with the Section 3D household total. A sensitivity uses the Section 3D total itself as the subtraction.

**Catastrophic spending is a budget share, not capacity to pay.** The 10 and 25 percent lines are indicator 3.8.2. They are not the 40 percent of non-food consumption used in some of the papers in Section 2. A household can cross 10 percent because consumption is low or because the bill is high. The two are not separated by the indicator. `che10_out` isolates the part an inpatient benefit does not pay. It still uses the same denominator.

**Coping markers are not attribution.** Savings, gold and borrowing are household accounts for the year. The dominant illness is the largest health bill, which may not be why the household borrowed. The 307 households with no health row are a poor primary reference and are used only as a secondary comparison. The food marker is not the official food-insecurity prevalence. Line 967’s labels must not be applied to rupee lines. None of the coping prevalences has been computed.

**The classification can sit on a cut-off.** A point estimate just above 50 percent inpatient share, or just above 70 percent medicines, can have an interval that crosses the line. The wording rule exists so that such an illness is described as near the relevant threshold. Concentration was removed from the rule because a 50 percent top-decile share is where a skewed bill naturally sits. The primary cut-offs stay at 50, 70 and 80 percent. The 27 combinations and the class bootstrap are specified and have not been run.

**Adjustment is not a causal effect.** People whose main provider was private differ from people whose main provider was public in ways the covariates do not capture. Severity, distance, and whether a public facility had the service are not in the file. The gamma differences are adjusted comparisons. The robustness values, once computed, state how large an unobserved factor would have to be. They do not make the comparison an effect of sector. The negative adjusted gap for inpatient stroke is as subject to that limit as the positive gaps are.

**The gamma model predicts means, not bills.** Out-of-fold error is 0.94 of the outcome’s standard deviation. Decile means are consistent with the log-gamma specification. Individual rankings based on the fitted values would not be.

**Prediction for targeting overstates a registry.** Tier B uses chronic illness from a spending module. A registry would not learn about an illness that generated no recorded bill, and it would not learn about one the household did not report. The comparison of Tier A with Tier B is the gain from adding that report, not the gain from a perfect clinical registry. Importance measures are not causes.

**The simulation is first-round.** Removing a covered item and recomputing a ratio holds behaviour fixed. If care became free, households might use more of it, and providers might charge a different amount than households now pay. The cost column is household out-of-pocket spending removed, not a fiscal cost to the programme. One main illness per person means other illnesses are outside every scenario. S7 cannot be computed until the RQ4 scores exist, and those scores do not yet exist for the real file.

**The design is the four-province extract.** National figures that include Azad Jammu and Kashmir and Gilgit-Baltistan are a different sample. Singleton strata are nine. The centred rule is primary because it matches the treatment used for this sample in the design statement the plan cites, and the scaled rule is the check. Stata `svyset` has not been executed, because Stata is not installed. The R and Python agreement is the substitute.

**Seen outputs constrain registration.** The ten cell differences, the Park test, the Wald test and the Part B battery were seen before registration. A registration that omits that fact would misstate the sequence. The locked outputs have not been seen. Computing them in order to fill this report would break that sequence, so they are absent on purpose.

**The literature supports the questions and does not fill the results.** Section 2.1 ties each question to the studies that justify it. Those studies do not replace the unestimated pathway shares, component shares, item decomposition, targeting curves, illness classes, coping rates, or scenario costs. The section is not a PRISMA-S review. A paper found by lines (b), (d), (e) or (f) can still require the contribution to be narrowed before the plan is registered.

---

## 7. Conclusion

The empirical evidence is preliminary and incomplete. The HIES 2024–25 four-province file can support a six-question account of out-of-pocket health spending, and the machinery for that account is specified and coded. What has been estimated is the file, the design, the consumption checks, the copy scan, and the gamma-log model for the total private–public gap. The literature in Section 2 supports asking the six questions. It does not supply the answers that have not been computed.

The file links 113,065 health rows to people and households. The design keeps every sampling unit, centres the nine singleton strata, and reproduces one mean and its standard error in two languages. Consumption stays on the part-total lines. Quintiles are author-constructed and miss the published counts by up to 1.8 percent. The two health measures agree in aggregate, at 3.36 and 3.50 percent of consumption, and correlate 0.54 within households. Copied bills are 6.6 percent of rows and are concentrated, among the focal cells, in private inpatient care for stroke and for liver or kidney disease. The primary analysis keeps them. Three collapse rules are specified and unrun.

The gamma-log model is an adequate model for adjusted means. The variance family is gamma. The link check does not reject the log link. The joint decile test does not show a systematic failure, and deciles 4 and 6 sit 2.0 and 2.3 standard errors from zero with opposite signs. The model does not predict individual bills. The usable reading of the eight pre-specified cells is in Section 5.8. For outpatient high blood pressure, diabetes and heart disease, both the rupee-gap interval and the ratio interval lie above the null, and 77, 81 and 84 percent of the three rounded raw gaps remain. Those percentages are point ratios, not a confidence interval. Outpatient stroke and inpatient heart disease have a rupee-gap interval above zero and a ratio interval that includes 1. The liver or kidney intervals include the null. Inpatient stroke is lower on both intervals, and 28.7 percent of its private weight is copied. Inpatient diabetes is descriptive, and its ratio interval includes 1 even though its rupee-gap interval does not. These comparisons were seen before registration. They are not effects of sector. The items that make up each gap have not been estimated. The influence table showed the 34-record unit, at 0.53 of a standard error. A one-standard-error rule would have kept it. The file-wide scan found the copies in the other units.

Illness profiles, coping, targeting and the eight benefit scenarios are written, tested on synthetic data, and not estimated. The wording rule for an illness whose interval straddles a cut-off is fixed. On 13 December 2026 the plan froze the six questions and added the robustness checks in its Section 14. The rules for averaged partition scores, overlap flags, version 10d, budgets, the class grid, and the bootstrap are in code. The bootstrap draws n − 1 units in a stratum of n. The acceptance checks in `01_code/tests/test_invariants.py` passed, including a synthetic mean against R survey 4.2-1. The research-question scripts do not yet loop over the ten partitions, the other nuisance models, recalibration, or the 200 refits. They exit unless `HIES_UNLOCK_REAL` is set, and it is not set. Nothing in this paragraph was estimated on the survey file. The primary estimators are unchanged. The plan can be registered after the six-line search, the Sehat Sahulat primary sources, and the sending of the copied-bill note. The registration has to declare the gamma outputs that have already been seen and the additions in Section 14 of the plan. The run order after those gates is the descriptive shares, the item decomposition, the targeting models, the illness profiles under the primary file and the copy rules, the benefit scenarios, and then the full validation suite.

---

## References

Ambade M, Sarwal R, Mor N, Kim R, Subramanian SV. Components of out-of-pocket expenditure and their relative contribution to economic burden of diseases in India. *JAMA Network Open*. 2022;5(5):e2210040. doi:10.1001/jamanetworkopen.2022.10040

Bashir S, Kishwar S, Nasir M, Ali S. Socioeconomic inequalities in out-of-pocket and catastrophic health expenditures in Pakistan. *International Journal of Public Health*. 2024;69:1607313. doi:10.3389/ijph.2024.1607313

Bibi M, Ul Haq N, Kareem A, Ullah H, Baloch N, Rehman G, Nasim A. Evaluation of availability, prices, and affordability of selected essential medicines in Balochistan, Pakistan. *International Journal of Public Health*. 2022;67:1604375. doi:10.3389/ijph.2022.1604375

Cafiero C, Viviani S, Nord M. Food security measurement in a global context: the Food Insecurity Experience Scale. *Measurement*. 2018;116:146–152. doi:10.1016/j.measurement.2017.10.065

Chernozhukov V, Chetverikov D, Demirer M, Duflo E, Hansen C, Newey W, Robins J. Double/debiased machine learning for treatment and structural parameters. *The Econometrics Journal*. 2018;21(1):C1–C68. doi:10.1111/ectj.12097

Chernozhukov V, Cinelli C, Newey WK, Sharma A, Syrgkanis V. Long story short: omitted variable bias in causal machine learning. NBER Working Paper 30302. 2022. doi:10.3386/w30302

Duan N. Smearing estimate: a nonparametric retransformation method. *Journal of the American Statistical Association*. 1983;78(383):605–610. doi:10.1080/01621459.1983.10478017

Durr-e-Nayab, Farooq S, Kunwal N. Utilisation challenges of public health insurance initiatives: evidences from Sehat Sahulat Programme (SSP) in Pakistan. *The Pakistan Development Review*. 2024;63(2):247–288. doi:10.30541/v63i2pp.247-288

Datta BK, Husain MJ, Asma S. Assessing the relationship between out-of-pocket spending on blood pressure and diabetes medication and household catastrophic health expenditure: evidence from Pakistan. *International Journal for Equity in Health*. 2019;18:9. doi:10.1186/s12939-018-0906-x

Friedman JH. Greedy function approximation: a gradient boosting machine. *Annals of Statistics*. 2001;29(5):1189–1232. doi:10.1214/aos/1013203451

Haakenstad A, Coates M, Marx A, Bukhman G, Verguet S. Disaggregating catastrophic health expenditure by disease area: cross-country estimates based on the World Health Surveys. *BMC Medicine*. 2019;17:36. doi:10.1186/s12916-019-1266-0

Hosmer DW, Lemeshow S. Goodness of fit tests for the multiple logistic regression model. *Communications in Statistics — Theory and Methods*. 1980;9(10):1043–1069. doi:10.1080/03610928008827941

Kastor A, Mohanty SK. Disease-specific out-of-pocket and catastrophic health expenditure on hospitalization in India: do Indian households face distress health financing? *PLoS One*. 2018;13(5):e0196106. doi:10.1371/journal.pone.0196106

Khalid F, Raza W, Hotchkiss DR, Soelaeman RH. Health services utilization and out-of-pocket (OOP) expenditures in public and private facilities in Pakistan: an empirical analysis of the 2013–14 OOP health expenditure survey. *BMC Health Services Research*. 2021;21:178. doi:10.1186/s12913-021-06170-4. Correction published 10 June 2021.

Lumley T. *Complex Surveys: A Guide to Analysis Using R*. Hoboken, NJ: Wiley; 2010.

Lumley T. survey: analysis of complex survey samples. R package version 4.2-1. 2023.

Manning WG, Basu A, Mullahy J. Generalized modeling approaches to risk adjustment of skewed outcomes data. *Journal of Health Economics*. 2005;24(3):465–488. doi:10.1016/j.jhealeco.2004.09.011

Manning WG, Mullahy J. Estimating log models: to transform or not to transform? *Journal of Health Economics*. 2001;20(4):461–494. doi:10.1016/S0167-6296(01)00086-8

Ministry of National Health Services, Regulations and Coordination. *Pakistan 2022: Status of Health Financing*. Islamabad; July 2022.

Ram H. Public and private divide in health care spending in India: what factors explains the gap? MPRA Paper 109768. Munich Personal RePEc Archive; 2019. https://mpra.ub.uni-muenchen.de/109768/

Naz L, Sriram S. Out-of-pocket expenditures associated with double disease burden in Pakistan: a quantile regression analysis. *BMC Public Health*. 2024;24:801. doi:10.1186/s12889-024-18320-4

Pakistan Bureau of Statistics. Household Integrated Economic Survey (HIES) 2024–25. Islamabad: Pakistan Bureau of Statistics. Sample design, questionnaires, Manual of Instructions, and Final Report. https://www.pbs.gov.pk/hies/

Pregibon D. Goodness of link tests for generalized linear models. *Applied Statistics*. 1980;29(1):15–24. doi:10.2307/2346405

Shah SS, Alam A, Asghar J. Digital access and maternal healthcare inequalities in Pakistan, 2024–2025: a population-based cross-sectional study. *Frontiers in Reproductive Health*. 2026;8:1976275. doi:10.3389/frph.2026.1976275

World Health Organization. SDG indicator 3.8.2 metadata: proportion of population with large household expenditure on health as a share of total household expenditure or income. Geneva: World Health Organization.

Zubair M, Naz L, Sriram S. Decomposing socioeconomic inequality in household out of pocket health expenditures in Pakistan (2010–11–2018–19). *BMC Health Services Research*. 2024;24:837. doi:10.1186/s12913-024-11203-9

Press Information Department, Government of Pakistan. Press Release No. 28. 6 February 2019. https://pid.gov.pk/site/press_detail/10262

Punjab Health Initiative Management Company. Sehat Sahulat Programme, programme page. https://phimc.punjab.gov.pk/npsc

SDPI and GIZ. Sehat Sahulat Programme evaluation, report commissioned by PHIMC. Islamabad: Sustainable Development Policy Institute; 2025.

The Express Tribune. No more free treatment via health card. 30 June 2025. News report of a PHIMC circular. Replace with the circular when it is obtained.

---

## Document history

| Date | What this report records |
| --- | --- |
| 20–21 October 2026 | File build, design, consumption, gamma model, Part B, copy scan, Section 9B names, version 3 plan |
| 26 October 2026 | Report written, then checked. The 2.52 × 10⁻¹⁴ figure is R against R. The 47–57 percent concentration sketches are withdrawn. Shah, Alam and Asghar 2026 was confirmed from the PDF. Ram 2019 and Durr-e-Nayab 2024 titles were filled. No new estimate was computed. |
| 13 December 2026 | Implementation wording aligned with the version 3 plan. Empirical evidence labelled preliminary and incomplete. Section 2.1 now states which study supports each question and which estimate that study does not replace. Section 5.8 records the reading of the estimates already computed. A fact recheck then corrected three misleading readings: the ratio interval is not the rupee-gap interval; 77, 81 and 84 percent are point ratios; a one-standard-error rule would have kept the 34-record unit. The largest Python-to-R cell-gap difference is Rs 0.10. The same day, Section 14 of the plan specified the robustness additions, the files were gathered into this folder, and the bootstrap draw was set to n − 1 units in a stratum of n. Acceptance checks passed on synthetic data. No new research-question estimate was computed. |
