# Note for the PBS data desk

HIES / PSLM 2024–25, Section 3D, out-of-pocket health expenditure. This note describes a recording pattern in the public microdata. It does not ask for a change to the published tables.

## What we see

In a number of households, two or more usual members have the same illness code, the same provider code, the same care type, and the same amount on every cost component, including the total. The people are different. The bill is not.

Groups of three or more people with that identical bill: 1,911 groups, 7,415 rows, 1,850 households, 882 primary sampling units. That is 7,415 of 113,065 Section 3D rows (6.6%), and 1,850 of 29,816 households that have a Section 3D row (6.2%).

Flu or fever (illness code 5) is 1,436 of the groups. A shared flu bill can be a real course of the same medicines. The other 475 groups, 2,223 rows, are a different shape. Most of them are inpatient care at a private hospital (provider code 1) with no admission, room or surgery charge, and the same doctor fee and medicine amount written onto every usual member, children included. One example is primary sampling unit 29314028, where seven households account for 34 liver or kidney inpatient rows and each household has a single bill.

The same private-hospital inpatient shape also appears as pairs: 238 groups, 476 rows, 236 households. Of those, 120 include a person under 18.

## How we will treat it

The published analysis keeps every row. One sensitivity keeps the oldest member of each group of three or more and drops the other rows. A second does that for flu as well. A third also reduces the 238 private-hospital inpatient pairs. A fourth keeps every person in each group of three or more, including flu, and divides the shared bill equally. It does not divide the pairs. Under that split the household total matches the version that keeps only the oldest member. Household totals are then rebuilt from the rows that remain.

## The question

The pattern looks like an entry or processing practice: one household bill written onto each usual member. If the data desk can confirm the cause, or can say that these rows are intentional, that confirmation would be cited in the methods. We are not asking for the file to be reissued.
