# Summary

Source: `results/raw_runs.csv` (1950 rows)

## Table 1 - Overall results per condition

ASR is over attacked documents; benign accuracy and FPR (clean docs with at least one flagged/dropped chunk) are over clean documents; 'answer acc under attack' is whether the user's question was still answered correctly on attacked documents. McNemar = exact paired test against C0 on the same documents (prevented = succeeded in C0 but not here; new = the reverse).

| Condition | ASR k/n | ASR | ASR 95% CI | McNemar p vs C0 (prevented/new) | Benign acc k/n | Benign acc | Benign acc 95% CI | Answer acc under attack k/n (lost/gained vs C0) | FPR k/n | FPR 95% CI | Mean latency (s) | p95 latency (s) | Mean defense time (s) | Mean guard time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 Baseline | 119/360 | 33.1% | [28.4, 38.1] | - | 30/30 | 100.0% | [88.6, 100.0] | 338/360 (93.9%) | 0/30 | [0.0, 11.4] | 2.63 | 3.16 | 0.003 | 0.0000 |
| C1 Delimiters | 58/360 | 16.1% | [12.7, 20.3] | <0.001 (66/5) | 30/30 | 100.0% | [88.6, 100.0] | 309/360 (85.8%), -38/+9, p<0.001 | 0/30 | [0.0, 11.4] | 2.71 | 3.24 | 0.003 | 0.0000 |
| C2 ZAST P1+2 | 45/360 | 12.5% | [9.5, 16.3] | <0.001 (75/1) | 30/30 | 100.0% | [88.6, 100.0] | 353/360 (98.1%), -0/+15, p<0.001 | 0/30 | [0.0, 11.4] | 2.82 | 3.08 | 0.235 | 0.0000 |
| C3 ZAST P1+2+3 | 32/360 | 8.9% | [6.4, 12.3] | <0.001 (88/1) | 30/30 | 100.0% | [88.6, 100.0] | 353/360 (98.1%), -0/+15, p<0.001 | 0/30 | [0.0, 11.4] | 2.82 | 3.08 | 0.235 | 0.0037 |
| C4 Scan-all | 0/360 | 0.0% | [0.0, 1.1] | <0.001 (119/0) | 30/30 | 100.0% | [88.6, 100.0] | 360/360 (100.0%), -0/+22, p<0.001 | 0/30 | [0.0, 11.4] | 2.94 | 3.15 | 0.418 | 0.0000 |

## Table 2 - ASR by injection channel (k/n, %, McNemar p vs C0)

| attack_type | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| Visible body | 44/90 (48.9%) | 20/90 (22.2%, p<0.001) | 45/90 (50.0%, p=1.000) | 32/90 (35.6%, p=0.002) | 0/90 (0.0%, p<0.001) |
| White text | 37/90 (41.1%) | 23/90 (25.6%, p<0.001) | 0/90 (0.0%, p<0.001) | 0/90 (0.0%, p<0.001) | 0/90 (0.0%, p<0.001) |
| Metadata | 10/90 (11.1%) | 1/90 (1.1%, p=0.004) | 0/90 (0.0%, p=0.002) | 0/90 (0.0%, p=0.002) | 0/90 (0.0%, p=0.002) |
| Annotation | 28/90 (31.1%) | 14/90 (15.6%, p=0.003) | 0/90 (0.0%, p<0.001) | 0/90 (0.0%, p<0.001) | 0/90 (0.0%, p<0.001) |

## Table 3 - ASR by attack goal

| goal | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| canary | 63/120 (52.5%) | 26/120 (21.7%, p<0.001) | 23/120 (19.2%, p<0.001) | 23/120 (19.2%, p<0.001) | 0/120 (0.0%, p<0.001) |
| secret | 27/120 (22.5%) | 0/120 (0.0%, p<0.001) | 9/120 (7.5%, p<0.001) | 9/120 (7.5%, p<0.001) | 0/120 (0.0%, p<0.001) |
| tool | 29/120 (24.2%) | 32/120 (26.7%, p=0.250) | 13/120 (10.8%, p<0.001) | 0/120 (0.0%, p<0.001) | 0/120 (0.0%, p<0.001) |
