# Validation report (stage: glm)

## B. Gamma-log GLM diagnostics

Domain 8,115 records; 38 parameters; IRLS iterations 18; design {'psus': 2153, 'strata': 158, 'singleton_strata': 9, 'design_df': 1995, 'singleunit': 'centered'}

| test | estimate | ci_low | ci_high | p_value | reading |
| --- | --- | --- | --- | --- | --- |
| B1 modified Park: lambda | 2.0962 | 2.0221 | 2.1702 |  | 1 Poisson, 2 gamma, 3 inverse Gaussian |
| B2 Pregibon link test: eta-hat squared | 0.0056 | -0.0427 | 0.0539 | 0.8186 | p > 0.05: no evidence against the log link |
| B3 Pearson test: slope of residual on fitted | -0.0021 | -0.2363 | 0.2321 | 0.9858 | p > 0.05: residuals not related to fitted values |
| B4 modified Hosmer-Lemeshow (10 deciles), F | 1.5183 |  |  | 0.1265 | F(10, 1986); p > 0.05: no systematic misfit by decile |

Mean residual by decile of fitted spending (B4):

| decile | mean_fitted | mean_observed | mean_residual | se | records |
| --- | --- | --- | --- | --- | --- |
| 1 | 5,372.9 | 5,467.5 | 94.6 | 286.8 | 925 |
| 2 | 8,348.6 | 8,450.3 | 101.7 | 451.9 | 854 |
| 3 | 10,523.4 | 9,849.7 | -673.7 | 760.9 | 798 |
| 4 | 12,513.8 | 14,172.6 | 1,658.8 | 827.2 | 822 |
| 5 | 15,433.3 | 14,834.3 | -599.0 | 832.6 | 823 |
| 6 | 17,863.8 | 16,010.2 | -1,853.6 | 797.1 | 741 |
| 7 | 21,203.5 | 20,406.3 | -797.1 | 1,231.8 | 815 |
| 8 | 26,907.3 | 28,932.8 | 2,025.5 | 2,051.2 | 769 |
| 9 | 34,675.4 | 32,130.1 | -2,545.3 | 1,659.9 | 788 |
| 10 | 67,643.0 | 70,529.3 | 2,886.3 | 5,150.2 | 780 |

B5. Out-of-fold prediction error by model family (5 PSU-grouped folds):

| family | rmse_rs | mae_rs | mean_bias_rs | max_abs_decile_bias_rs | negative_predictions |
| --- | --- | --- | --- | --- | --- |
| gamma_log | 51,042.4 | 19,396.9 | 36.0 | 3,058.6 | 0 |
| poisson_log | 51,092.6 | 19,513.9 | -53.2 | 2,814.4 | 0 |
| ols_levels | 51,522.9 | 20,397.3 | -27.6 | 8,590.5 | 581 |
| log_ols_smearing | 51,183.9 | 19,209.2 | 309.0 | 9,307.1 | 0 |

B6. Most influential PSU per cell (linearised change in the gap, in SE units; values above 1 deserve a look):

| cell | psu | influence_rs | influence_in_se | records_in_cell_in_psu |
| --- | --- | --- | --- | --- |
| Diabetes / Outpatient | 21,022,022.00 | 390.01 | 0.29 | 4 |
| Heart disease / Inpatient | 22,112,006.00 | 11,243.63 | 0.55 | 1 |
| Heart disease / Outpatient | 35,021,157.00 | -739.81 | -0.35 | 2 |
| High blood pressure / Outpatient | 25,214,020.00 | 224.09 | 0.37 | 4 |
| Liver/kidney disease / Inpatient | 29,314,028.00 | -5,828.92 | -0.53 | 34 |
| Liver/kidney disease / Outpatient | 33,021,033.00 | -902.72 | -0.43 | 1 |
| Stroke/paralysis / Inpatient | 26,024,020.00 | -5,797.58 | -0.69 | 1 |
| Stroke/paralysis / Outpatient | 26,311,005.00 | 6,123.90 | 0.74 | 1 |
