# Model results

These are the generated comparison results. `random` is a stratified random
80/20 split; `temporal` is an 80/20 chronological comparison; `tenant_grouped`
holds out tenant groups. See `stand_ins_and_assumptions.md` for the limitations
of selection and calibration in the current training path.

| Model | Split | ROC-AUC | PR-AUC | Brier | ECE | Realized cost / row | Review rate |
|---|---|---:|---:|---:|---:|---:|---:|
| Dummy prior | Random | 0.500000 | 0.204500 | 0.162680 | 0.000031 | 1.591000 | 0.0% |
| Logistic regression | Random | 0.621027 | 0.299770 | 0.157393 | 0.006470 | 1.586250 | 0.0% |
| XGBoost | Random | 0.630864 | 0.297340 | 0.157108 | 0.009183 | 1.581250 | 0.0% |
| Extra Trees | Random | 0.601469 | 0.279847 | 0.159195 | 0.005313 | 1.603000 | 0.0% |
| XGBoost | Temporal | 0.621936 | 0.280636 | 0.154151 | 0.012622 | 1.590250 | 0.0% |
| XGBoost | Tenant grouped | 0.617849 | 0.298262 | 0.162395 | 0.018566 | 1.579267 | 0.0% |

Realized cost uses the configured alert threshold and assignment cost matrix.
The evaluation helper calls the decision function with its default `supported`
value, so the displayed review rates are zero by construction; these table rows
do not apply the API's unsupported-input review rule and are not estimates of
API review volume.

The current training script selects the champion using random-split realized
cost. Temporal and tenant-grouped rows are additional comparisons, not a fully
implemented Jan-Apr training / May validation / June final-test evaluation.
Calibration metrics and the reliability diagram are reported separately in
`reports/calibration_metrics.csv` and `reports/reliability_diagram.png`.
