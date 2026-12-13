# Synthetic Monte Carlo

This file is a short check, not the supplement. It is not an estimate for Pakistan.
M1 and M9 are the conditions the estimator is built for.
M10 compares a contaminated file with the clean file's potential outcomes,
and records that comparison as contamination, not as estimator recovery.
The 10d household-total gap on the contaminated file is a reconciliation check.
mcse is the standard error of the observed coverage. mcse_at_95 is the
standard error that a true 95 percent rate would have at this replicate count.
M4 and M6 are expected to miss. That is the estimator, not a software defect.
When every replicate lands on the same side, the observed standard error is zero.
Read mcse_at_95 for the precision of a check this size.

condition                                        label                              target  reps_ok  failures      bias     rmse  empirical_sd  mean_se  coverage  seconds  max_10d_gap     mcse  mcse_at_95
       M1                          correctly specified            clean_potential_outcomes       80         0  0.008004 0.101831      0.102156 0.114922  0.962500     1.04          NaN 0.021241    0.024367
       M2                      misspecified propensity            clean_potential_outcomes       30         0 -0.054714 0.144811      0.136368 0.118748  0.933333     0.32          NaN 0.045542    0.039791
       M3                         misspecified outcome            clean_potential_outcomes       30         0 -0.047066 0.297591      0.298869 0.302490  1.000000     0.31          NaN 0.000000    0.039791
       M4            both nuisance models misspecified            clean_potential_outcomes       30         0  1.317980 1.338636      0.238257 0.224003  0.000000     0.35          NaN 0.000000    0.039791
       M5                                 poor overlap            clean_potential_outcomes       30         0 -0.001978 0.236879      0.240920 0.188870  0.900000     0.32          NaN 0.054772    0.039791
       M6                          unmeasured severity            clean_potential_outcomes       30         0  1.911843 1.919279      0.171670 0.215865  0.000000     0.31          NaN 0.000000    0.039791
       M7                  many zeros and a heavy tail            clean_potential_outcomes       30         0  0.044100 0.185064      0.226457 0.271057  0.966667     0.31          NaN 0.032773    0.039791
       M8                          small treated group            clean_potential_outcomes       30         0 -0.011944 0.252318      0.256343 0.286719  0.933333     0.31          NaN 0.045542    0.039791
       M9 unequal weights and sampling-unit dependence            clean_potential_outcomes       80         0 -0.013762 0.149385      0.149688 0.167018  0.950000     1.08          NaN 0.024367    0.024367
      M10                       copied household bills clean_file_not_the_contaminated_one       30         0  0.171856 0.244698      0.177169 0.211701  0.866667     1.76 1.776357e-15 0.062063    0.039791
