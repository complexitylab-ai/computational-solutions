# Step 2 — confirmatory analysis (instances 111–125, 24 functions)

Score = fraction of the 51 targets; differences in percentage points (pp), 95 % function-cluster bootstrap CI in brackets. 'No statistically significant difference was detected' is never a claim of equivalence.

## F1 — natural-orbital basis (primary, α = 0.75)

- d = 5: V3 vs V2: +20.20 pp [+5.77, +35.58]; p = 0.0148 (Holm); significant; ΔAUC +0.0628
- d = 5: V4 vs V2: +23.47 pp [+10.88, +37.18]; p = 0.00291 (Holm); significant; ΔAUC +0.0520
- d = 20: V3 vs V2: +16.27 pp [+2.53, +30.41]; p = 0.0335 (Holm); significant; ΔAUC +0.0127
- d = 20: V4 vs V2: +16.35 pp [+6.01, +28.14]; p = 0.00348 (Holm); significant; ΔAUC +0.0082

## F2 — final architecture vs historical QPSO

- d = 5: final vs historical: +27.95 pp [+14.89, +41.69]; p = 3.05e-05 (Holm); significant; ΔAUC +0.0929
- d = 20: final vs historical: +19.31 pp [+7.18, +32.81]; p = 0.00397 (Holm); significant; ΔAUC +0.0391

## F4 — add-ons, leave-one-out

- d = 5: final vs final-without-E2: +0.76 pp [-1.41, +3.17]; p = 0.555 (Holm); not significant; ΔAUC +0.0065
- d = 20: final vs final-without-E2: +2.57 pp [-0.50, +7.61]; p = 0.281 (Holm); not significant; ΔAUC +0.0147

## F5 — add-ons vs classical controls

- d = 5: final (E2) vs final-E2-as-E2-control: +0.09 pp [-5.74, +6.37]; p = 0.984 (Holm); not significant; ΔAUC +0.0121
- d = 20: final (E2) vs final-E2-as-E2-control: -1.08 pp [-9.56, +7.17]; p = 0.623 (Holm); not significant; ΔAUC +0.0009

## F3 — V4 vs V2 by BBOB group (stratified sign-flip, Holm over 10)

- V4 vs V2, group 1, d = 5: -0.84 pp; p = 1 (Holm); not significant
- V4 vs V2, group 2, d = 5: +41.34 pp; p = 1e-05 (Holm); significant
- V4 vs V2, group 3, d = 5: +72.92 pp; p = 1e-05 (Holm); significant
- V4 vs V2, group 4, d = 5: +9.36 pp; p = 0.0145 (Holm); significant
- V4 vs V2, group 5, d = 5: -1.83 pp; p = 1 (Holm); not significant
- V4 vs V2, group 1, d = 20: +0.21 pp; p = 1 (Holm); not significant
- V4 vs V2, group 2, d = 20: +54.80 pp; p = 1e-05 (Holm); significant
- V4 vs V2, group 3, d = 20: +31.22 pp; p = 1e-05 (Holm); significant
- V4 vs V2, group 4, d = 20: +2.41 pp; p = 0.0487 (Holm); significant
- V4 vs V2, group 5, d = 20: +0.78 pp; p = 0.347 (Holm); not significant

## Secondary (descriptive, unadjusted)

- d = 5: V2 vs V1: +4.99 pp [+1.74, +8.48]; p = 0.00747
- d = 5: V4 vs V3: +3.28 pp [-0.22, +7.83]; p = 0.134
- d = 5: V4 vs V2-alpha-tuned: +23.48 pp [+10.78, +37.37]; p = 0.00145
- d = 5: final vs IPOP-CMA-ES: -14.75 pp [-25.33, -5.72]; p = 0.000977
- d = 5: V4 vs IPOP-CMA-ES: -15.51 pp [-25.68, -6.63]; p = 0.00104
- d = 20: V2 vs V1: -0.23 pp [-1.85, +1.12]; p = 0.783
- d = 20: V4 vs V3: +0.07 pp [-7.18, +8.52]; p = 0.982
- d = 20: final vs IPOP-CMA-ES: -23.15 pp [-35.98, -11.82]; p = 3.81e-06
- d = 20: V4 vs IPOP-CMA-ES: -25.71 pp [-39.05, -13.47]; p = 7.63e-06

## Mean scores

| configuration | d = 5 | d = 20 |
|---|---|---|
| IPOP-CMA-ES | 83.4 % | 69.5 % |
| V1 | 39.5 % | 27.7 % |
| V2 | 44.5 % | 27.4 % |
| V2-alpha-tuned | 44.5 % | — |
| V3 | 64.7 % | 43.7 % |
| V4 | 67.9 % | 43.8 % |
| final | 68.7 % | 46.4 % |
| final-E2-as-E2-control | 68.6 % | 47.4 % |
| final-without-E2 | 67.9 % | 43.8 % |
| historical | 40.7 % | 27.0 % |

Interpretation rule (protocol, F5): an add-on that improves V4 (F4) but does not beat its classical control (F5) is reported as an engineering improvement, not as evidence for the quantum construction.
