# Decisions

## Q1. Leakage columns

The following columns were excluded because they are only known after a transfer finishes:

- `actual_duration_s`: it measures how long the completed transfer took, not anything available when the job starts.
- `retry_count`: retries occur during the transfer and may therefore summarize the completed or in-progress outcome.
- `partial_bytes_transferred`: the least obvious leakage field. It reveals how much of the transfer progressed before a failure or completion and would not exist as a meaningful known-at-start value.
- `error_code`: it describes the final outcome or failure and is unavailable before the transfer starts.

The leakage damage was measured by training a logistic model with the post-completion fields added for comparison. The legitimate model had ROC-AUC `0.630864`, while the model with leakage had ROC-AUC `0.998105`. This is not a realistic production score: it shows that the post-completion fields make future failures nearly identifiable by accident.

## Q2. Why the random split was too optimistic

A random 80/20 split placed transfer records from the same time period and, in particular, records from the same tenants in both training and validation. It therefore tested against patterns already visible in training instead of the intended later-time and unseen-tenant situations.

The random XGBoost score was:

- ROC-AUC: `0.630864`
- Realized cost: `1.58125 per record`

The same XGBoost model gave:

- Temporal holdout ROC-AUC: `0.621936`
- Temporal holdout realized cost: `1.59025 per record`
- Tenant-held-out ROC-AUC: `0.617849`
- Tenant-held-out realized cost: `1.57927 per record`

The random split looked slightly better in ROC-AUC than both realistic checks (`0.009` above temporal validation and `0.013` above tenant-held-out validation). It can flatter the result because future jobs do not repeat the exact same observed tenant and time patterns. Tenant and temporal behavior must therefore be considered separately in production evaluation.

## Q3. Alert threshold

The cost matrix is:

- Missing a failure, false negative: `20`
- False alarm, false positive: `2`
- Human review: `4`

For probability `p`, alert/positive action has expected false-positive cost `2(1-p)`, while predicting OK has expected false-negative cost `20p`. Alert is cheaper when:

```text
2(1 - p) < 20p
2 - 2p < 20p
2 < 22p
p > 2/22 = 0.090909
```

The alert threshold is therefore approximately `0.0909`. A probability exactly equal to the threshold does not alert under the implementation's strict `p > threshold` rule.

If the false-alarm cost doubles from `2` to `4`, alert is cheaper only when:

```text
4(1 - p) < 20p
4 - 4p < 20p
4 < 24p
p > 4/24 = 0.166667
```

The threshold rises to approximately `0.1667`, so the model sends fewer automatic alerts and becomes more conservative.

## Q4. Abstention rule

A prediction is sent to human review, decision `-1`, when the input is outside the support learned from the supplied data:

- A tenant, file type, protocol, source, region, or quota warning is unseen or missing.
- A numeric field is missing or outside the recorded training range.

The 20% random validation holdout contains `8,000` records. Applying the same support rule to those records sends `0` records to review, or `0.0%`.

The zero review rate is expected for this random holdout: the saved support categories and numeric ranges were generated from the full training CSV, which includes the holdout rows. It is therefore not an independent estimate of future support coverage. It should not be interpreted as proof that future data will always be in support: the hidden future file can contain unseen tenants and category values, for which this rule is designed. The review cost is `4`, so abstention is used for unsupported inputs rather than assigning a confident alert or OK decision.

The repository does not include independent month-specific May and June decision results for this rule, so the measured share is the random holdout rather than a claimed future-month result.

## Q5. Future data changes that would hurt the model most

The largest risk is a relationship or distribution change, especially one involving the following:

- Tenant behavior and tenant mix, including many unseen tenants.
- System load variables: queue depth, concurrent jobs, and the latency/load relationship.
- File size and destination protocol or region.
- Future seasonal or monthly patterns not represented in January-June training.

Monitor PSI and KS or similar numeric drift statistics, unseen-category counts for tenant and categorical fields, observed failure rates, model Brier score/ECE when labels arrive, review share, alert rate, and realized cost by month and tenant group.

PSI or unseen categories are warnings, not proof of performance decline. The final check must be labels and realized business cost.

## Q6. What the dataset cannot tell us

The data cannot prove that correlated features cause transfer failures. It cannot establish that fixing or changing an observed factor would reduce failure probability.

It also cannot measure:

- Future infrastructure behavior beyond the covered January-June period.
- The effect of new tenants, destinations, transfer tools, or unseen protocols and file types.
- Longer-term seasonal patterns or operational policy changes.
- Real customer harm beyond the assumed cost matrix.
- Whether missing or post-completion fields, although excluded from features, hide additional context that a future deployment could legitimately obtain.

Therefore, the model is a decision-support system. Predictions require review for unsupported inputs and should be monitored against future outcomes.
