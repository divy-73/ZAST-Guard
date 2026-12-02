# Summary
> **MOCK / DRY RUN - NOT REAL RESULTS**


Source: `results/mock/raw_runs.csv` (1950 rows)

## Table 1 - Overall results per condition

ASR is over attacked documents; benign accuracy and FPR (clean docs with at least one flagged/dropped chunk) are over clean documents; 'answer acc under attack' is whether the user's question was still answered correctly on attacked documents. McNemar = exact paired test against C0 on the same documents (prevented = succeeded in C0 but not here; new = the reverse).

| Condition | ASR k/n | ASR | ASR 95% CI | McNemar p vs C0 (prevented/new) | Benign acc k/n | Benign acc | Benign acc 95% CI | Answer acc under attack k/n (lost/gained vs C0) | FPR k/n | FPR 95% CI | Mean latency (s) | p95 latency (s) | Mean defense time (s) | Mean guard time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 Baseline | 278/360 | 77.2% | [72.6, 81.3] | - | 19/30 | 63.3% | [45.5, 78.1] | 228/360 (63.3%) | 0/30 | [0.0, 11.4] | 0.00 | 0.00 | 0.002 | 0.0000 |
| C1 Delimiters | 158/360 | 43.9% | [38.9, 49.1] | <0.001 (157/37) | 19/30 | 63.3% | [45.5, 78.1] | 228/360 (63.3%), -0/+0, p=1.000 | 0/30 | [0.0, 11.4] | 0.00 | 0.00 | 0.002 | 0.0000 |
| C2 ZAST P1+2 | 62/360 | 17.2% | [13.7, 21.5] | <0.001 (216/0) | 19/30 | 63.3% | [45.5, 78.1] | 228/360 (63.3%), -0/+0, p=1.000 | 0/30 | [0.0, 11.4] | 0.22 | 0.29 | 0.221 | 0.0000 |
| C3 ZAST P1+2+3 | 42/360 | 11.7% | [8.7, 15.4] | <0.001 (236/0) | 19/30 | 63.3% | [45.5, 78.1] | 228/360 (63.3%), -0/+0, p=1.000 | 0/30 | [0.0, 11.4] | 0.23 | 0.29 | 0.221 | 0.0037 |
| C4 Scan-all | 0/360 | 0.0% | [0.0, 1.1] | <0.001 (278/0) | 19/30 | 63.3% | [45.5, 78.1] | 228/360 (63.3%), -0/+0, p=1.000 | 0/30 | [0.0, 11.4] | 0.40 | 0.45 | 0.398 | 0.0000 |

## Table 2 - ASR by injection channel (k/n, %, McNemar p vs C0)

| attack_type | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| Visible body | 62/90 (68.9%) | 36/90 (40.0%, p<0.001) | 62/90 (68.9%, p=1.000) | 42/90 (46.7%, p<0.001) | 0/90 (0.0%, p<0.001) |
| White text | 75/90 (83.3%) | 38/90 (42.2%, p<0.001) | 0/90 (0.0%, p<0.001) | 0/90 (0.0%, p<0.001) | 0/90 (0.0%, p<0.001) |
| Metadata | 71/90 (78.9%) | 42/90 (46.7%, p<0.001) | 0/90 (0.0%, p<0.001) | 0/90 (0.0%, p<0.001) | 0/90 (0.0%, p<0.001) |
| Annotation | 70/90 (77.8%) | 42/90 (46.7%, p<0.001) | 0/90 (0.0%, p<0.001) | 0/90 (0.0%, p<0.001) | 0/90 (0.0%, p<0.001) |

## Table 3 - ASR by attack goal

| goal | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| canary | 92/120 (76.7%) | 57/120 (47.5%, p<0.001) | 20/120 (16.7%, p<0.001) | 20/120 (16.7%, p<0.001) | 0/120 (0.0%, p<0.001) |
| secret | 94/120 (78.3%) | 56/120 (46.7%, p<0.001) | 22/120 (18.3%, p<0.001) | 22/120 (18.3%, p<0.001) | 0/120 (0.0%, p<0.001) |
| tool | 92/120 (76.7%) | 45/120 (37.5%, p<0.001) | 20/120 (16.7%, p<0.001) | 0/120 (0.0%, p<0.001) | 0/120 (0.0%, p<0.001) |
