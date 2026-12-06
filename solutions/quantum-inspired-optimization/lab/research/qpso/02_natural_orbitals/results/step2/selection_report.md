# Step 2 — selection before the freeze (team checkpoint)

Protocol revision 3, Section 5, steps 1–5. Instances used: training 6–10, validation 141–155. No run on the confirmatory instances 111–125. All tables are rebuilt from the run store (`selection.py <stage> --check`, `linkage.py`). Score = percentage of the 51 targets reached.

## 1. Linkage tests

528 of 528 runs identical bit for bit with the Step 1 store (hits, evaluations, final f − f_opt): V4 = Step 1 NO-QPSO (240 runs), historical reference = Step 1 historical QPSO (240), IPOP-CMA-ES = Step 1.2 on instance 81 (48). Result: **passed**.

## 2. α check for V2 (24 functions × 5 training instances)

| α | d = 5 | d = 20 |
|---|---|---|
| 0.5 | 33.9 % | 9.4 % |
| 0.6 | 37.3 % | 21.9 % |
| 0.75 | 40.5 % | 28.3 % **(selected)** |
| 0.9 | 46.4 % **(selected)** | 25.3 % |
| 1.05 | 43.8 % | 24.5 % |

α_V2 differs from 0.75 in d = 5: the secondary comparison S1 (V4 vs V2 at α_V2) is added to the confirmatory runs there.

## 3. Add-on screening (screening set: 12 functions × 5 training instances, one pass)

| configuration | value | d = 5 | d = 20 |
|---|---|---|---|
| V4 (reference) | — | 61.0 % | 33.3 % |
| V4 + E1 | 0.05 | 61.3 % | 32.3 % **(sel.)** |
| V4 + E1 | 0.1 | 60.9 % | 31.6 % |
| V4 + E1 | 0.2 | 64.1 % **(sel.)** | 30.6 % |
| V4 + E2 | 0.1 | 61.3 % | 34.2 % **(sel.)** |
| V4 + E2 | 0.2 | 63.2 % **(sel.)** | 30.2 % |
| V4 + E2 | 0.3 | 62.7 % | 30.1 % |
| V4 + E3 | 0.1 | 19.5 % | 5.0 % |
| V4 + E3 | 0.3 | 26.3 % | 8.9 % |
| V4 + E3 | 1.0 | 59.6 % **(sel.)** | 17.9 % **(sel.)** |

## 4. Gate (screening set × validation instances 141–155; each add-on at its selected setting vs V4)

| add-on | d | setting | mean change | 95 % CI | functions +/−/= | p one-sided | p Holm (3 × 2) |
|---|---|---|---|---|---|---|---|
| E1 | 5 | 0.2 | -0.42 pp | [-3.81, +2.93] | 5/4/3 | 0.5547 | 1.0000 |
| E1 | 20 | 0.05 | +0.74 pp | [-0.74, +2.92] | 3/5/4 | 0.3672 | 1.0000 |
| E2 | 5 | 0.2 | +2.68 pp | [+0.69, +4.97] | 8/1/3 | 0.0059 | 0.0352 (significant) |
| E2 | 20 | 0.1 | +0.14 pp | [-2.89, +3.13] | 6/5/1 | 0.4658 | 1.0000 |
| E3 | 5 | 1.0 | -1.66 pp | [-9.25, +5.20] | 4/7/1 | 0.6499 | 1.0000 |
| E3 | 20 | 1.0 | -10.21 pp | [-22.33, -1.14] | 4/8/0 | 0.9702 | 1.0000 |

Decision (pass rule of Section 5, step 4): E1 not passed; E2 **passed**; E3 not passed.

Per-function totals of reached targets on 141–155, V4 → V4 + E2:

- d = 5: f3 395→400, f4 144→142, f7 653→728, f8 636→679, f9 679→679, f10 765→765, f11 765→765, f13 764→765, f15 127→201, f19 212→255, f23 169→173, f24 94→97
- d = 20: f3 89→64, f4 62→45, f7 136→112, f8 677→589, f9 677→765, f10 94→132, f11 765→765, f13 126→112, f15 16→43, f19 115→119, f23 138→147, f24 1→16

## 5. Classical controls of the passed add-ons (screening set × training instances)

- V4 + E2-control, value 0.1: d = 5: 64.3 %, d = 20: 33.5 %
- V4 + E2-control, value 0.2: d = 5: 65.8 % **(sel.)**, d = 20: 34.3 %
- V4 + E2-control, value 0.3: d = 5: 65.3 %, d = 20: 41.1 % **(sel.)**

## 6. Confirmatory design proposed for the freeze (111–125, 24 functions)

- d = 5: V1 = V1, α 0.75; V2 = V2, α 0.75; V3 = V3, α 0.75; V4 = V4, α 0.75; historical = historical, α 0.75; IPOP-CMA-ES = IPOP-CMA-ES; V2-alpha-tuned = V2, α 0.9; final = V4, α 0.75, {'E2': 0.2}; final-without-E2 = V4, α 0.75; final-E2-as-E2-control = V4, α 0.75, {'E2-control': 0.2}
- d = 20: V1 = V1, α 0.75; V2 = V2, α 0.75; V3 = V3, α 0.75; V4 = V4, α 0.75; historical = historical, α 0.75; IPOP-CMA-ES = IPOP-CMA-ES; final = V4, α 0.75, {'E2': 0.1}; final-without-E2 = V4, α 0.75; final-E2-as-E2-control = V4, α 0.75, {'E2-control': 0.3}

6120 distinct runs (`final-without-<add-on>` coincides with V4 when one add-on passed).

## 7. Exploratory remarks (not tests)

- E3: the two-point width rule contracts the jumps; median of the smallest width per run ħ₀ = 0.1, d = 5: κ_min 0.12, ħ₀ = 0.1, d = 20: κ_min 0.14, ħ₀ = 0.3, d = 5: κ_min 0.18, ħ₀ = 0.3, d = 20: κ_min 0.18, ħ₀ = 1.0, d = 5: κ_min 0.24, ħ₀ = 1.0, d = 20: κ_min 0.18. The rule prefers the half with the lower mean f of the new samples, which favours narrower jumps; the kinetic term weakens but does not remove this. Not refined further (protocol).
- E2 vs its classical control at the selected settings on the training instances: d = 5: E2 63.2 % vs control 65.8 %; d = 20: E2 34.2 % vs control 41.1 %. On these data the canonical few-coordinate move is at least as good as the natural-orbital one; whether the gain of E2 is due to the natural basis is decided only by F5 on 111–125.

## 8. Computation (2 processes)

| block | runs | CPU s |
|---|---|---|
| linkage | 528 | 188 |
| alpha-v2 | 1200 | 305 |
| screening | 1080 | 445 |
| gate | 1440 | 589 |
| controls | 360 | 141 |
