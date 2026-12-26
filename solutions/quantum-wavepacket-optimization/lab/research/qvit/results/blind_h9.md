# Held-out comparison: QVIT-H9 vs IPOP-CMA-ES

Rebuilt by `experiments/reproduce.py` from `blind9.sqlite`. 24 BBOB functions, instances 171–185, two seeds per instance for both algorithms, budget 10⁴·d evaluations, 51 targets per run. Scores are percentages of targets reached; differences are in percentage points with paired 95% bootstrap intervals over the 15 instances (10,000 resamples). Protocol: Amendment 16.

## d = 5

| | QVIT-H9 | IPOP-CMA-ES | Difference [95% CI] | Pre-set criterion | Met |
|---|---:|---:|---|---|---|
| **Mean, 24 functions** | 88.06% | 83.44% | **+4.62** [+3.44, +5.82] | > 0 | yes |
| Separable (f1–f5) | 97.22% | 71.70% | +25.52 [+23.14, +27.93] | ≥ −2 | yes |
| Low or moderate conditioning (f6–f9) | 100.00% | 100.00% | +0.00 [+0.00, +0.00] | ≥ −2 | yes |
| High conditioning, unimodal (f10–f14) | 100.00% | 100.00% | +0.00 [+0.00, +0.00] | ≥ −2 | yes |
| Multimodal, adequate global structure (f15–f19) | 85.73% | 88.16% | -2.43 [-4.73, -0.29] | ≥ −2 | **no** |
| Multimodal, weak global structure (f20–f24) | 59.73% | 60.64% | -0.92 [-4.77, +3.67] | ≥ −2 | yes |

Per function (QVIT-H9 / IPOP-CMA-ES, % of targets):

| f1 | f2 | f3 | f4 | f5 | f6 | f7 | f8 | f9 | f10 | f11 | f12 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 / 100 | 100 / 100 | 99 / 43 | 87 / 16 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |

| f13 | f14 | f15 | f16 | f17 | f18 | f19 | f20 | f21 | f22 | f23 | f24 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 / 100 | 100 / 100 | 94 / 97 | 100 / 100 | 100 / 100 | 98 / 100 | 37 / 43 | 50 / 68 | 97 / 87 | 85 / 52 | 50 / 82 | 16 / 15 |

Cost (d = 5): QVIT-H9 overtakes IPOP-CMA-ES at 9,998 evaluations (20% of the budget) and stays ahead to the end. At 20,000 evaluations: QVIT-H9 81.6%, IPOP-CMA-ES 77.5%.

- f1: median evaluations to 10⁻⁸ — QVIT-H9 880, IPOP-CMA-ES 694 (ratio 1.27)
- f10: median evaluations to 10⁻⁸ — QVIT-H9 2,335, IPOP-CMA-ES 1,500 (ratio 1.56)
- f12: median evaluations to 10⁻⁸ — QVIT-H9 8,116, IPOP-CMA-ES 5,050 (ratio 1.61)
- Mean AUC over 24 functions (log budget scale): QVIT-H9 0.341, IPOP-CMA-ES 0.356

## d = 20

| | QVIT-H9 | IPOP-CMA-ES | Difference [95% CI] | Pre-set criterion | Met |
|---|---:|---:|---|---|---|
| **Mean, 24 functions** | 75.40% | 68.99% | **+6.41** [+5.56, +7.22] | ≥ +2 | yes |
| Separable (f1–f5) | 94.14% | 64.20% | +29.95 [+28.20, +31.74] | ≥ −2 | yes |
| Low or moderate conditioning (f6–f9) | 100.00% | 100.00% | +0.00 [+0.00, +0.00] | ≥ −2 | yes |
| High conditioning, unimodal (f10–f14) | 100.00% | 100.00% | +0.00 [+0.00, +0.00] | ≥ −2 | yes |
| Multimodal, adequate global structure (f15–f19) | 59.65% | 62.68% | -3.03 [-7.36, +1.23] | ≥ −2 | **no** |
| Multimodal, weak global structure (f20–f24) | 28.13% | 24.26% | +3.87 [+0.23, +8.09] | ≥ −2 | yes |

Per function (QVIT-H9 / IPOP-CMA-ES, % of targets):

| f1 | f2 | f3 | f4 | f5 | f6 | f7 | f8 | f9 | f10 | f11 | f12 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 / 100 | 100 / 100 | 97 / 12 | 74 / 9 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |

| f13 | f14 | f15 | f16 | f17 | f18 | f19 | f20 | f21 | f22 | f23 | f24 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 / 100 | 100 / 100 | 20 / 32 | 61 / 57 | 100 / 99 | 88 / 99 | 29 / 26 | 22 / 21 | 70 / 48 | 23 / 19 | 20 / 25 | 5 / 7 |

Cost (d = 20): QVIT-H9 overtakes IPOP-CMA-ES at 89,504 evaluations (45% of the budget) and stays ahead to the end. At 20,000 evaluations: QVIT-H9 36.6%, IPOP-CMA-ES 56.1%.

- f1: median evaluations to 10⁻⁸ — QVIT-H9 4,470, IPOP-CMA-ES 2,782 (ratio 1.61)
- f10: median evaluations to 10⁻⁸ — QVIT-H9 23,906, IPOP-CMA-ES 13,441 (ratio 1.78)
- f12: median evaluations to 10⁻⁸ — QVIT-H9 62,948, IPOP-CMA-ES 21,579 (ratio 2.92)
- Mean AUC over 24 functions (log budget scale): QVIT-H9 0.236, IPOP-CMA-ES 0.268

## Post hoc diagnostic: the 22 functions other than f3 and f4

Not specified in the protocol; added after review. Mean difference over the 22 functions other than Rastrigin (f3) and Büche–Rastrigin (f4), same bootstrap:

- d = 5: −0.76 [−1.94, +0.53]
- d = 20: +0.19 [−0.93, +1.18]

Both intervals include zero. This comparison does not establish equivalence.

## Verdict on the pre-set criteria (Amendment 16)

- Mean gain: met in both dimensions.
- Every group ≥ −2 points: not met — group f15–f19 in both dimensions.
- Second instance seed: the seed of instance i with offset +1 equals the seed of instance i+1 with offset 0. The problems differ, but the bootstrap does not model this possible dependence.

