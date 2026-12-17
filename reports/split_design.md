# Descriptive split design

The table below describes useful chronological and tenant-held-out partitions in
the supplied dataset. It reports row counts and target rates only; it is **not**
evidence that the production training command fit and evaluated a model using the
Jan-Apr/May/June split.

| Split | Date range | Rows | Failures | Failure rate |
|---|---|---:|---:|---:|
| train Jan-Apr | 2026-01-01 00:01:00 to 2026-04-30 23:56:00 | 26577 | 5463 | 0.205554 |
| validation May | 2026-05-01 00:06:00 to 2026-05-31 23:43:00 | 6680 | 1379 | 0.206437 |
| final test June | 2026-06-01 00:00:00 to 2026-06-30 23:54:00 | 6743 | 1337 | 0.198280 |
| held-out tenants | 2026-01-01 00:06:00 to 2026-06-30 23:17:00 | 6508 | 1378 | 0.211739 |

Held-out tenants: tenant_005, tenant_006, tenant_012, tenant_024, tenant_035, tenant_041, tenant_049, tenant_055, tenant_057, tenant_058

Seed: 42. June is a proposed final test period and should not be used for model selection. The current production training command does not yet implement this strict split.