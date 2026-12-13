* HIES 2024-25 out-of-pocket spending.
* These do-files repeat the pre-model steps in 01_code/python/run_premodel.py.
* The Python script is the one that has been run. Stata is not installed here.
* Stop before the gamma model. The decisions are in 02_work/analysis_decision_log.md.

version 18
clear all
set more off
capture log close

global ROOT "/Users/saad/Desktop/desktop /HIES_microdata_implementation/HIES_OOPE_2024_25"
global RAW "$ROOT/00_raw"
global CODE "$ROOT/01_code/stata"
global WORK "$ROOT/02_work"
global DERIVED "$ROOT/03_derived"
global TABLES "$ROOT/04_tables"
global FIGURES "$ROOT/05_figures"
global LOGS "$ROOT/06_logs"

* 20 October 2026: all 44 partly blank Section 3D rows reconcile with HE19
* when the blank component is read as zero (05). No row is blank in every component.
global BLANK_AS_ZERO "1"

capture mkdir "$WORK"
capture mkdir "$DERIVED"
capture mkdir "$TABLES"
capture mkdir "$FIGURES"
capture mkdir "$LOGS"

log using "$LOGS/master.log", replace text

do "$CODE/01_inventory.do"
do "$CODE/02_build_roster.do"
do "$CODE/03_build_health.do"
do "$CODE/04_merge_master.do"
do "$CODE/05_quality_control.do"
do "$CODE/06_sample_and_recodes.do"
do "$CODE/07_survey_design.do"
do "$CODE/08_cell_size.do"
do "$CODE/09b_build_consumption.do"
do "$CODE/09_quintile_check.do"

display as error "Stopped before the GLM. See 02_work/analysis_decision_log.md."

log close
