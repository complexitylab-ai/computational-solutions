# Step 1.2e — Scientific analysis of Step 1.2

Complexity Lab, QPSO research program, Step 1 (Quantum-Inspired Optimization). 2026-12-05; corrected the same day
after the independent review (see Corrections at the end).

The question of Step 1: which computational value do mathematical objects of quantum mechanics give to a classical
optimizer, when the QPSO architecture is kept and only the jump distribution is replaced by kernels derived from
ground states |ψ₀|² of several potentials and from the momentum representation of the δ-well state
(protocol §1–2)?

This report has two strictly separated parts:

- **Part I — confirmatory.** The frozen analysis (`experiments/step1_2/analyze.py`, freeze SHA-256 `41e5a865…da6a`),
  run once on the holdout instances 81–95 as pre-registered, plus the outputs that the protocol declares
  *descriptive* (IPOP-CMA-ES, function groups, AUC, CPU time, historical instances).
- **Part II — exploratory.** Analyses written after Part I had been seen (`experiments/step1_2_exploratory/`,
  outside the frozen scope). They generate hypotheses; their p-values and intervals carry no study-wise error
  control.

Data: 78 480 runs, scientific digest of the store `ec109a0c…f5b1`; the holdout analysis used 37 440 runs (digest
`0480f92b…e791`). Full tables: `holdout/report.md`, `historical/report.md`, `exploratory/report.md`.

Notation: score = fraction of the 51 targets reached within 10⁴·d evaluations; Δ = mean paired score difference
(kernel − reference) over 24 functions × 15 instances, with a 95% bootstrap CI over functions; primary test = exact
sign-flip over the 24 functions, Holm within each family of 6 comparisons with Laplace.

---

# Part I — Confirmatory results

## I.1 Series B: each kernel with its own tuned α (practical potential of a shape)

Mean holdout score (tuned α in parentheses):

| base | d | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|---|
| historical | 5 | 0.400 (0.6) | 0.396 (0.75) | 0.403 (0.75) | 0.414 (0.9) | 0.401 (0.9) | 0.420 (0.75) | 0.415 (0.3) | 0.838 |
| historical | 20 | 0.266 (0.75) | 0.259 (1.05) | 0.260 (1.05) | 0.264 (0.75) | 0.237 (1.2) | 0.269 (0.75) | 0.272 (0.3) | 0.699 |
| NO-QPSO | 5 | 0.650 (0.75) | 0.653 (0.9) | 0.677 (1.05) | 0.656 (1.05) | 0.678 (1.05) | 0.649 (0.75) | 0.675 (0.6) | 0.838 |
| NO-QPSO | 20 | 0.438 (0.75) | 0.435 (0.9) | 0.430 (0.9) | 0.446 (0.75) | 0.446 (0.9) | 0.448 (0.6) | 0.430 (0.3) | 0.699 |

**Result.** In none of the 24 pre-registered comparisons (4 families × 6) does a tuned kernel differ significantly
from the tuned Laplace kernel (Holm, α_FWER = 0.05 within each family). The largest effect is square, historical
d = 20: Δ = −0.029 [−0.052, −0.008], sign-flip p = 0.014, Holm p = 0.082. All other |Δ| ≤ 0.028. All 24 confidence
intervals lie within [−0.058, +0.096] (per configuration: historical d = 5 [−0.021, +0.054]; historical d = 20
[−0.052, +0.022]; NO-QPSO d = 5 [−0.058, +0.096]; NO-QPSO d = 20 [−0.041, +0.059]).

Wording (Amendment 1, item 8): *no statistically significant difference was detected*. This is not an equivalence
statement; the intervals bound the plausible effects. Figures: `holdout/effects_series_B.png`,
`holdout/ecdf_series_B.png`.

**Secondary statistic.** The Wilcoxon test over 360 instances gives p < 0.05 in 6 of these 24 comparisons (5 of them
in historical d = 20: gauss, airy, logistic, square, cauchy; and t3 in historical d = 5) where the primary
function-level test does not. The Wilcoxon test treats the 15 instances of a function as independent and responds
to small, consistent per-instance shifts; the primary test asks whether the effect is consistent across functions.
The difference is reported, not resolved in favour of the secondary test.

## I.2 Series A: all kernels at a common α (contribution of the shape itself)

33 of the 72 pre-registered comparisons (12 families × 6) are Holm-significant. Effects range from −0.293 (cauchy,
NO-QPSO d = 20, α = 0.75) to +0.201 (square, NO-QPSO d = 20, α = 1.0). The direction depends on α:

| α | significant | light-tailed kernels (gauss, airy, logistic, square; 16 per α) | cauchy (4 per α) | t3 (4 per α) |
|---|---|---|---|---|
| 0.5 | 18 / 24 | 15 worse than Laplace, 0 better | 2 better (d = 20) | 1 better |
| 0.75 | 5 / 24 | 3 worse (historical d = 20) | 2 worse (d = 20) | 0 |
| 1.0 | 10 / 24 | 6 better, 0 worse | 4 worse | 0 |

At a common median jump, the kernels with lighter tails than Laplace lose at small α and win at large α; Cauchy, the
heaviest tail, does the opposite. The shape therefore has a large effect at fixed α, but its sign is not a property
of the shape alone: it reverses with α. All 72 rows with CIs and p-values: `holdout/report.md`.

## I.3 Position vs momentum representation of the δ-well (laplace vs t3)

The comparison t3 vs Laplace is part of every family (16 comparisons). It is significant once: NO-QPSO, d = 20,
α = 0.5, Δ = +0.048 [+0.011, +0.092], Holm p = 0.006. In series B: historical d = 5 +0.020 [−0.004, +0.051];
historical d = 20 +0.003 [−0.003, +0.010]; NO-QPSO d = 5 −0.001 [−0.028, +0.022]; NO-QPSO d = 20 +0.010
[−0.022, +0.053]; none significant. Over all 16 comparisons |Δ| ≤ 0.048. t3 has the smallest |Δ| of the six kernels
in 11 of the 16 families (exceptions: logistic in three families, square and gauss in one each). **The change of
representation did not produce a search mechanism with a detected practical advantage.** (Closeness of the two
jump laws: Part II, X4.)

## I.4 Cauchy control vs Laplace

Series B: no significant difference (Δ from −0.008 to +0.024). Series A: 8 of 12 significant, with a reversal:
better than Laplace at α = 0.5 in d = 20 (historical +0.098, NO-QPSO +0.050), worse at α = 0.75 in d = 20 (−0.073,
−0.293) and at α = 1.0 in all four configurations (−0.047 to −0.251). Cauchy is the most α-sensitive kernel.
Limitation (Amendment 2, item 4): its tuned α lies on the edge of the grid (0.3) in 3 of 4 configurations, so series
B may under-tune it; this limitation can only work against Cauchy.

## I.5 Descriptive outputs pre-registered as descriptive

- **IPOP-CMA-ES** (no tuning, no bounds): mean score 0.838 (d = 5) and 0.699 (d = 20), against 0.678 and 0.448 for
  the best tuned configuration of the QPSO family. The ECDFs of IPOP-CMA-ES lie above all QPSO curves over the whole
  budget except its very start (`holdout/ecdf_series_B.png`).
- **Function groups** (series B): IPOP-CMA-ES leads in every group except the separable functions f1–5, where
  several kernels match or exceed it (e.g. historical d = 5: cauchy 0.782, t3 0.753 vs 0.716). Among the kernels, group
  means differ by at most a few hundredths in most cells; the largest spreads are in NO-QPSO d = 5
  (multimodal with adequate structure: 0.352–0.504; ill-conditioned: 0.832–0.973).
- **AUC** (series B): differences from Laplace ≤ 0.041 (largest: logistic −0.041 in NO-QPSO d = 5; square −0.032
  in historical d = 20).
- **CPU time per run** (series B): the historical Laplace expression is the cheapest; tabulated kernels cost up to
  about 1.5× in d = 20 (historical d = 20: laplace 0.43 s, t3 0.65 s).
- **Base architectures** (not attributable to the basis alone: population and sign semantics also differ): with
  tuned Laplace, NO-QPSO 0.650 vs historical 0.400 (d = 5) and 0.438 vs 0.266 (d = 20) — an order of magnitude
  larger than any kernel effect after tuning.
- **Historical instances 1–5, 71–80** (series B, descriptive): the same picture; every kernel within ±0.025 of
  Laplace (largest: historical d = 5 logistic +0.020, historical d = 20 cauchy +0.019 and square −0.025); IPOP-CMA-ES
  0.828 / 0.693. Erratum of the frozen report text (not changed, it is frozen): its header prints "Instances: 1–80"
  for the list 1–5, 71–80, and repeats the test description although no tests are run in that mode.

## I.6 Confirmatory conclusion

1. **At an equal median jump, the shape of the kernel strongly changes performance at a fixed α (series A), but the
   direction of the effect reverses with α.**
2. **Once α is tuned for each kernel, no kernel derived from a quantum ground state (harmonic, linear, Pöschl–Teller,
   finite square well, momentum representation of the δ-well) and not the Cauchy control differs detectably from the
   historical δ-well (Laplace) kernel** — in both bases and both dimensions, within the stated intervals.
3. All kernels remain far below IPOP-CMA-ES except on separable functions.

Scope: 24 BBOB functions, d = 5 and 20, budget 10⁴·d, the two QPSO bases studied; error control within families.

---

# Part II — Exploratory observations (hypotheses, not results)

Script `experiments/step1_2_exploratory/explore.py`; full output `exploratory/report.md`, `exploratory/tables.json`.

**X1–X3. The shape acts mainly through the jump scale.** With equal medians, kernels differ in their upper quantiles:
J(0.1)/J_laplace(0.1) is 0.73 (gauss), 0.77 (airy), 0.81 (logistic), 0.71 (square), 0.93 (t3), 1.90 (cauchy). On the
training tuning curves (9 values of α), the optimal α of a kernel is well predicted by equalising one quantile of the
jump with tuned Laplace, α_K ≈ α_L · J_L(u*) / J_K(u*). The best-fitting quantile is u* ≈ 0.16 (the 84th percentile
of the jump). Mean |log α_opt − log α_pred| is 0.068 at u*, against 0.231 if shape did not change the optimal α;
21 configurations, `exploratory/x3_scale_matching.png`. Caveats: u* is fitted on the same data (one parameter);
training data; α_opt interpolated on a coarse grid. Cauchy breaks the rule: where its optimum is interior
(NO-QPSO d = 5) the prediction holds (0.549 vs 0.513); in the 3 configurations with the optimum at the grid edge it
needs α ≤ 0.3, against a prediction of 0.44–0.47. A heavy power-law tail adds an effect beyond the 84th-percentile
scale. Together with I.1–I.2 this suggests that, *on average over BBOB*, a quantum-derived shape mainly fixes the
effective search scale; once the scale is matched, little average difference remains (`exploratory/x2_shape_by_alpha.png`).

**X4. How close are the position and momentum δ-well kernels?** (corrected) After median normalisation, over the
whole range of u: J_t3(u) is within ±10 % of J_laplace(u) for u ∈ [0.0138719, 0.7499092], i.e. for 73.6 % of the
jumps (ratio 0.919–1.100 there). The two laws differ at both ends:
- short jumps (u > 0.75, 25 % of the jumps): t3 jumps are relatively longer, the ratio tends to 1.233 as u → 1; in
  absolute terms the difference stays below 0.042 median jumps;
- long jumps (u < 0.0139, 1.4 % of the jumps): the ratio grows without bound (1.15 at u = 0.01, 1.70 at 10⁻³, 2.75
  at 10⁻⁴). These jumps are not negligible: a run in d = 20 draws about 4·10⁶ coordinate jumps, of which about
  56 000 fall in this range.

As a global measure, the Kolmogorov–Smirnov distance between the law of each jump and that of Laplace is t3 0.027,
logistic 0.056, airy 0.070, gauss 0.085, cauchy 0.095, square 0.096: t3 is the closest law to Laplace. The KS
distance is insensitive to differences far in the tails, so both characteristics are kept. The Fourier pair
|ψ₀|² ∝ e^{−2|y|} and |φ₀|² ∝ (1 + k²)⁻² gives globally close jump laws that differ in the short jumps and, without
bound, in the longest ones; this closeness is consistent with the small observed effects but does not by itself
explain them.

**X5. Quantum-inspired kernels vs the Cauchy control** (not a pre-registered family). Each of the 6 QI kernels vs tuned
Cauchy, series B: 23 of 24 intervals contain 0. The exception is square in historical d = 20: Δ = −0.036
[−0.070, −0.008], unadjusted p = 0.024; Holm within the configuration p = 0.144. No QI kernel showed a detected
advantage over the classical heavy-tailed control, which may itself be under-tuned.

**X6. Kernel × problem: large per-function effects, reproduced on a second instance set.** (corrected) For each
configuration, Δ_f (kernel − Laplace, series B) per function was computed separately on the holdout and on the
historical instances. Spearman ρ over 6 kernels × 24 functions, with 95% bootstrap intervals over functions (the six
cells of a function resampled together; no p-values, because the cells are dependent). The centred version subtracts,
within each function, the mean over the six kernels; this removes the common Laplace baseline and asks whether the
differences *between* the alternative kernels are reproduced:

| configuration | ρ raw [95% CI] | ρ centred [95% CI] |
|---|---|---|
| historical, d = 5 | 0.31 [0.10, 0.51] | 0.47 [0.23, 0.67] |
| historical, d = 20 | 0.66 [0.42, 0.86] | 0.67 [0.41, 0.88] |
| NO-QPSO, d = 5 | 0.58 [0.32, 0.77] | 0.38 [0.04, 0.66] |
| NO-QPSO, d = 20 | 0.47 [0.25, 0.67] | 0.51 [0.20, 0.80] |

The centred correlation remains positive in all four configurations, so the reproducibility is not only a property of
the Laplace baseline. Limitations: the historical instances were used to develop NO-QPSO, so they are not a fully
independent replication; same functions and same tuned α in both sets
(`exploratory/x6_per_function_reproducibility.png`). Examples (holdout, historical):
- NO-QPSO d = 5: airy on f18 +0.52 (+0.32); logistic on f12 −0.44 (−0.38).
- NO-QPSO d = 20: logistic on f12 +0.45 (+0.39); t3 on f12 +0.41 (+0.43).
- Historical d = 20: square on f6 −0.19 (−0.17).

The sign of the effect on f12 (bent cigar) flips between d = 5 and d = 20. **The average effect of a shape is near
zero, but which shape is best depends on the problem, and this dependence was reproduced on a second instance set.**

**X9. What a per-function choice of the shape is worth.** Choosing, for each function, the kernel (with its tuned α)
that is best on one instance set and evaluating the choice on the other set gives the following mean gain over tuned
Laplace:

| configuration | choose on historical, evaluate on holdout | choose on holdout, evaluate on historical |
|---|---|---|
| historical, d = 5 | +0.032 [+0.008, +0.067] | +0.032 [+0.000, +0.069] |
| historical, d = 20 | +0.015 [+0.001, +0.030] | +0.019 [+0.005, +0.036] |
| NO-QPSO, d = 5 | +0.050 [+0.015, +0.093] | +0.031 [−0.005, +0.072] |
| NO-QPSO, d = 20 | +0.016 [−0.017, +0.059] | +0.027 [+0.001, +0.066] |

In-sample oracles: +0.028 to +0.090. This is larger than the effect of any single tuned kernel (I.1). Two
qualifications: the choice is of a pair (kernel, its tuned α), so X9 does not separate shape from scale (X9b does);
and it requires knowing the function, so it is not a test of online adaptation, whose costs (diagnosing the
landscape, deciding) are not included.

**X9b. Scale vs shape: decomposition of the per-function gain.** Rules and split fixed before the analysis in
`experiments/step1_2_exploratory/x9b_plan.json` (SHA-256 `cbe1a207…3fb7a`, 02:06 UTC): holdout halves 81–87 and
88–95; per function, a configuration is selected on one half (total targets, then AUC, then smaller α, then Laplace
first), and every instance is scored with the configuration selected on the *other* half. A = Laplace with its
globally tuned α; B = Laplace with α chosen per function from {0.5, 0.75, 1.0}; C = kernel and α chosen per function
from 7 kernels × {0.5, 0.75, 1.0}. S_C − S_A = (S_B − S_A) [scale] + (S_C − S_B) [additional value of choosing the
shape]. 95% bootstrap intervals over functions.

| configuration | S_A | S_B | S_C | scale: S_B − S_A | shape: S_C − S_B | total: S_C − S_A |
|---|---|---|---|---|---|---|
| historical, d = 5 | 0.400 | 0.424 | 0.417 | +0.024 [−0.000, +0.058] | −0.007 [−0.029, +0.012] | +0.016 [−0.006, +0.042] |
| historical, d = 20 | 0.266 | 0.275 | 0.276 | +0.009 [+0.001, +0.018] | +0.001 [−0.004, +0.006] | +0.010 [+0.000, +0.020] |
| NO-QPSO, d = 5 | 0.650 | 0.688 | 0.719 | +0.038 [+0.007, +0.075] | +0.031 [+0.001, +0.065] | +0.068 [+0.033, +0.110] |
| NO-QPSO, d = 20 | 0.438 | 0.443 | 0.478 | +0.005 [−0.001, +0.015] | +0.035 [+0.006, +0.081] | +0.040 [+0.010, +0.085] |

The answer depends on the architecture. In historical QPSO the per-function gain comes from the scale; choosing the
shape adds nothing detectable (−0.007 and +0.001). In NO-QPSO choosing the shape adds +0.031 (d = 5) and +0.035
(d = 20) beyond the per-function scale; in d = 20 it is almost the whole gain. When each kernel's tuned α is added to
the candidates (supplementary, a practical rather than a clean comparison), the picture is the same for NO-QPSO
(shape +0.032 and +0.034) and historical d = 5 (−0.000), while historical d = 20 gains +0.014 [+0.002, +0.030] from
the shape there. Limitations:
- **Equal nominal α is not equal effective scale.** By X3, a kernel at α acts like Laplace at α · J_K(u*)/J_L(u*),
  with ratios gauss 0.79, airy 0.82, logistic 0.84, square 0.77, t3 0.92, cauchy 1.47 (u* = 0.161). C therefore
  reaches effective scales between the three Laplace values and outside [0.5, 1.0] (about 0.38 to 1.47). Part of
  S_C − S_B may be a finer or wider coverage of the scale rather than shape. Separating the two needs a grid matched
  in effective scale, which the stored runs do not contain.
- The holdout has already been seen; halves of 7 and 8 instances make the selection noisy (which tends to lower
  out-of-fold gains, more so for the 21 candidates of C); no correction across the 4 configurations × 3 components.

**X7. IPOP-CMA-ES by function** (descriptive, the best QPSO value is selected and therefore optimistic). The QPSO family
equals IPOP-CMA-ES (all targets) on f1, f2, f5, f6, f11 in both dimensions. Its best configuration exceeds IPOP-CMA-ES
on the separable multimodal f3 and f4 in d = 5 (0.65 vs 0.42; 0.26 vs 0.16). It falls far behind on ill-conditioned
functions in d = 20 (f7, f10, f13: about 0.2 vs 1.00) and on most of f15–f19 (f15: 0.25 vs 1.00 in d = 5, 0.05 vs
0.30 in d = 20). Part of the gap on separable functions may come
from the different handling of bounds (QPSO clips to [−5, 5], IPOP-CMA-ES is unbounded).

**X8. Cost per function evaluation** (CPU, includes the BBOB evaluation). Relative to Laplace: tabulated kernels
(gauss, airy, square, t3) 1.07–1.53×, logistic 0.90–1.14×, cauchy 0.86–1.09×; the largest in historical d = 20
(t3 1.53×). No kernel showed a detected average gain that would offset its extra cost.

---

# Answers to the questions of Step 1.2e

| question | answer | basis |
|---|---|---|
| Series A: value of the shape at fixed α | large (33 / 72 significant, effects up to ±0.29), but its sign reverses with α in the order of tail weight | confirmatory; interpretation exploratory |
| Series B: after tuning α | no statistically significant difference from Laplace detected (0 / 24); \|Δ\| ≤ 0.029 | confirmatory |
| Position vs momentum | no detected practical advantage (1 / 16 significant, \|Δ\| ≤ 0.048); t3 is the jump law closest to Laplace (KS 0.027), with differences at both ends | confirmatory + X4 |
| QI vs Cauchy | no QI kernel showed a detected advantage over the Cauchy control | X5 (exploratory) + I.4 |
| Function groups / problem geometry | large per-function effects, reproduced on a second instance set (also after centring); cross-validated per-function choice +0.015 to +0.050 | descriptive + X6, X9 |
| Scale vs shape of the per-function gain | historical QPSO: scale; NO-QPSO: shape adds +0.031 / +0.035 beyond scale (partly possibly finer effective scale) | X9b (exploratory) |
| Dimensionality | no difference in the confirmatory result; sensitivity to α and the gap to CMA grow with d | confirmatory + descriptive |
| IPOP-CMA-ES | far ahead (0.838 / 0.699 vs at most 0.678 / 0.448), except separable functions | descriptive + X7 |
| Computational cost | Laplace cheapest; tabulated kernels up to 1.53× per evaluation, without an average gain | descriptive + X8 |

# Hypotheses for the next steps (exploratory, to be tested on new data)

- **H1 (scale law).** The optimal α of a median-normalised kernel is α_L · J_L(u*) / J_K(u*) with u* ≈ 0.16, except
  for power-law tails heavier than t3. Prospective test: predict α for new kernels before tuning.
- **H2 (shape × geometry).** The best shape depends on the problem, and this dependence was reproduced on a second
  instance set. A per-problem choice of the kernel gained 1.5–5 percentage points of score out of sample (X9). By
  X9b, the part attributable to the shape beyond the scale appears in NO-QPSO (about 3 points) but not in historical
  QPSO. Next tests: a design matched in effective scale (H1 × H2), and online selection with its costs included.
  This prepares Step 3 (adaptive geometry).
- **H3 (heavy tails).** Cauchy wants α ≤ 0.3 in 3 of 4 configurations; its optimum and the role of the extreme tail
  need a dedicated grid in Step 2 (Amendment 2, item 4).
- **H4 (architecture first).** The base architecture changes the score by 0.17–0.25 and the kernel by at most 0.03
  after tuning. The geometry of the update (basis, sign semantics, population) is the larger lever; X9b suggests that
  it also decides whether the shape of the jump can matter. The causal contribution of the individual architectural
  components is not yet separated.
- **Instances for later confirmatory tests** (preliminary, team proposal): 96–110 for Step 1.3, 111–125 for Step 2,
  126–140 reserved for Step 3; instances 81–95 are now seen and cannot serve as an unseen holdout again. New instances
  test transfer between instances of the same functions, not to new problem classes.

# Files

- `holdout/report.md`, `holdout/tables.json`, `holdout/ecdf_series_B.png`, `holdout/effects_series_B.png` — frozen
  analysis, primary.
- `historical/report.md`, `historical/tables.json`, `historical/ecdf_series_B.png` — frozen analysis, descriptive.
- `exploratory/report.md`, `exploratory/tables.json`, `exploratory/x2_shape_by_alpha.png`,
  `exploratory/x3_scale_matching.png`, `exploratory/x6_per_function_reproducibility.png` — Part II;
  `experiments/step1_2_exploratory/explore.py`, `x9b_plan.json`.

# Corrections (2026-12-05, after the independent review by GPT)

The confirmatory part (Part I) is unchanged except for one sentence; the frozen analysis, the store and the protocol
were not changed.

1. **X4 (mathematical error).** The first version examined only u ∈ [10⁻⁸, 0.5] and stated that J_t3 is within
   ±10 % of J_laplace for 98.6 % of the jumps. Over the whole range the interval is u ∈ [0.0138719, 0.7499092], i.e.
   73.6 %; the short jumps also differ. The statement that the long jumps are "rarely used" was removed.
   Kolmogorov–Smirnov distances were added. (In the chat message of 2026-12-05 the KS distance of gauss was given as
   0.086; the computed value is 0.0855, reported as 0.085.)
2. **I.3.** "t3 is the kernel closest to Laplace in every family" was wrong: it holds in 11 of 16 families.
3. **X6.** Unadjusted Spearman p-values over 144 dependent cells were removed; bootstrap intervals over functions and
   a correlation centred within functions were added; the use of the historical instances in developing NO-QPSO is
   stated.
4. **X9.** It is stated that the choice is of a pair (kernel, α) and is not a test of online adaptation; X9b
   (decomposition into scale and shape, rules fixed beforehand) was added.
5. **Wording.** "No advantage / no difference" was replaced by "no detected (statistically significant) advantage /
   difference" in I.3, X5, X6, X8, the answers table and H2.
