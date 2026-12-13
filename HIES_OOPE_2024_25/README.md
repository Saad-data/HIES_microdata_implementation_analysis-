# HIES 2024–25 out-of-pocket health spending

This folder is the project. The numbers on the directories follow the work, from the survey files through to the write-up.

| Folder | What is in it |
| --- | --- |
| `00_raw/stata` | The survey modules, as released. These files are not edited. |
| `00_raw/health_balance` | The balance sheet that came with the health module. |
| `00_raw/questionnaires` | The male and female questionnaires and the interviewer manual. |
| `00_raw/published_tables` | The coding scheme and the published tables used to check quintiles, health spending, and food insecurity. |
| `01_code/python` | The analysis scripts. Names, seeds and thresholds live in `oope_config.py`. |
| `01_code/stata` | The same early steps written for Stata. They have not been run. Stata is not installed on this machine. |
| `01_code/r_lib` | The R survey package, version 4.2-1, used to check a synthetic mean against Python. |
| `01_code/tests` | Synthetic checks. `test_invariants.py` is the acceptance file. `monte_carlo.py` is a repeated-sample check. Those results are not estimates for Pakistan. |
| `02_work` | Intermediate files, the decision log, and the note drafted for the Bureau. |
| `03_derived` | The linked analysis file. |
| `04_tables` | Tables already produced. |
| `05_figures` | Figures already produced. |
| `06_logs` | Logs from the runs that have been done. `06_logs/synthetic` holds the short Monte Carlo check. |
| `07_literature` | Reserved for the search log. It is empty. |
| `08_manuscript` | The analysis plan, the implementation report, and the data report. |

Run a Python script from `01_code/python`. The scripts look for this folder two levels above the script. Set `HIES_ROOT` if the folder is somewhere else.

The current plan, the implementation report, and the data report are in `08_manuscript`. The decision log is `02_work/analysis_decision_log.md`. Where the plan and the log disagree, the log is the record.

The gamma model for the total private–public gap has been run. Research questions 1, 2, 4, 5 and 6, and the item decomposition, have not been run on the survey file. `rq12_descriptives.py`, `rq3_dml_gap.py`, `rq4_targeting.py`, `rq5_illness_profiles.py` and `rq6_benefit_simulation.py` exit unless `HIES_UNLOCK_REAL` is set. It is not set. The gates and the run order are in Section 14 of the plan.
