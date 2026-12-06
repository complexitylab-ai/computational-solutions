# NO-QPSO: Experimental Results

Confirmatory experiment on the BBOB holdout instances 111–125.

Protocol revision 3. Freeze approved by the team on 2026-12-04:
- `freeze.json` SHA-256 `5b9535db6a58eb1758c4fd99a86f1e8cf4f67331740d8c1dd2171fe96a313b99`;
- 44 files and the computational identity.

The confirmatory runs were made after the approval. There were 6 120 runs:
- 24 BBOB functions × 15 instances × 2 dimensions;
- budget 10⁴·d evaluations;
- one run per problem.

The analysis was made once, with the frozen analysis script. Its outputs are:
- full output: `analysis.json`;
- the generated report: `confirmatory_report.md`;
- per-function table: `per_function.md`;
- figures: `ablation_scores.png`, `ecdf.png`.

The score is the percentage of the 51 targets reached. Differences are in percentage points (pp), with 95 %
function-cluster bootstrap CIs. The tests are exact two-sided sign-flip tests over the 24 functions, with Holm within
each family, except F3 (see Section 3).

## Summary

1. **Main result confirmed.** The natural-orbital basis improves our QPSO in both dimensions, significantly in all
   four primary tests:
   - V4 (NO-QPSO) vs V2 (canonical basis, everything else equal): **+23.5 pp at d = 5** and **+16.3 pp at d = 20**
     (+23.47 and +16.35 pp with two decimals);
   - V3 (natural orbitals always) vs V2: +20.2 / +16.3 pp.
2. **Overall improvement over the original algorithm.** The final architecture vs the original QPSO (historical configuration: N = 100, one sign per particle, α = 0.75):
   - d = 5: **68.7 % vs 40.7 % (+28.0 pp)**;
   - d = 20: **46.4 % vs 27.0 % (+19.3 pp)**.
3. **Class of problems.** The gain comes from functions with correlated variables and moderate to high conditioning
   (BBOB groups 2 and 3):
   - group 3, d = 5: from 24.9 % to 97.8 %;
   - group 2, d = 20: from 22.7 % to 77.5 %.

   There is a smaller significant gain on multimodal functions with global structure (group 4). There is no
   detectable effect on separable functions (group 1) or weakly structured multimodal functions (group 5).
4. **Add-ons.** E1 and E3 were closed at the gate. E2 passed the gate but in the confirmatory experiment:
   - it does not improve the final architecture significantly (F4: +0.8 / +2.6 pp, not significant);
   - no statistically significant difference from its classical control was detected (F5: +0.1 / −1.1 pp);
     equivalence was not established.

   E2 is therefore neither a confirmed improvement of NO-QPSO nor evidence for the quantum construction. It stays
   only in the extended configuration, as an engineering component.
5. **Reference.** IPOP-CMA-ES stays clearly ahead: 83.4 % / 69.5 %. This is not a state-of-the-art claim.

![NO-QPSO: Ablation Study](confirmatory/ablation_scores.png)

## 1. F1 — natural-orbital basis (primary; α = 0.75; Holm within each dimension)

| d | comparison | mean change | 95 % CI | p (Holm) | functions higher / lower / equal |
|---|---|---|---|---|---|
| 5 | V3 vs V2 | +20.20 pp | [+5.77, +35.58] | 0.0148 | — |
| 5 | **V4 vs V2** | **+23.47 pp** | [+10.88, +37.18] | **0.0029** | 15 / 5 / 4 |
| 20 | V3 vs V2 | +16.27 pp | [+2.53, +30.41] | 0.0335 | — |
| 20 | **V4 vs V2** | **+16.35 pp** | [+6.01, +28.14] | **0.0035** | 14 / 5 / 5 |

All four are significant. The AUC (speed) also improves: by +0.05 to +0.06 at d = 5 and by +0.01 at d = 20.

**Fairness check S1** (d = 5, where α_V2 = 0.9 was selected on the training instances): V4 vs V2 at α = 0.9 is
+23.48 pp [+10.78, +37.37], with p = 0.0015 unadjusted. The tuned α gives V2 no advantage on the holdout:
44.46 % vs 44.47 %. The advantage of NO-QPSO is therefore not an artefact of an α that favours it.

## 2. F2 — final architecture vs the original QPSO (historical configuration)

| d | final | historical | mean change | 95 % CI | p (Holm) |
|---|---|---|---|---|---|
| 5 | 68.7 % | 40.7 % | +27.95 pp | [+14.89, +41.69] | 3.1 · 10⁻⁵ |
| 20 | 46.4 % | 27.0 % | +19.31 pp | [+7.18, +32.81] | 0.0040 |

## 3. F3 — classes of problems (V4 vs V2 by BBOB group; function-stratified sign-flip over instances, 10⁶ draws; Holm over 10)

| BBOB group | d = 5: V2 → V4 | change | p (Holm) | d = 20: V2 → V4 | change | p (Holm) |
|---|---|---|---|---|---|---|
| 1 separable (f1–f5) | 75.6 → 74.7 | −0.8 | 1 | 63.6 → 63.8 | +0.2 | 1 |
| 2 low/moderate conditioning (f6–f9) | 53.2 → 94.5 | **+41.3** | < 10⁻⁴ | 22.7 → 77.5 | **+54.8** | < 10⁻⁴ |
| 3 high conditioning, unimodal (f10–f14) | 24.9 → 97.8 | **+72.9** | < 10⁻⁴ | 21.0 → 52.3 | **+31.2** | < 10⁻⁴ |
| 4 multimodal, adequate structure (f15–f19) | 31.5 → 40.9 | **+9.4** | 0.014 | 14.5 → 16.9 | **+2.4** | 0.049 |
| 5 multimodal, weak structure (f20–f24) | 38.8 → 37.0 | −1.8 | 1 | 14.5 → 15.2 | +0.8 | 0.35 |

The d = 20 result for group 4 is borderline (Holm p = 0.049). The Monte Carlo p-values were checked against the exact
instance-level sign-flip distribution (dynamic programming). All ten decisions are the same; for group 4 at d = 20 the
exact Holm p is 0.0494.

## 4. Add-ons

| add-on | gate (141–155) | confirmatory |
|---|---|---|
| E1, excited-state sampling | not passed: −0.4 / +0.7 pp | closed |
| E3, variational width | not passed: −1.7 / −10.2 pp; the width rule contracts the jumps | closed |
| E2, few-orbital excitations | passed: +2.7 pp at d = 5, Holm p = 0.035 | F4 and F5 below |

- **F4 (leave-one-out), final vs final without E2:** +0.76 pp [−1.41, +3.17] at d = 5 and +2.57 pp [−0.50, +7.61]
  at d = 20. Holm p = 0.56 and 0.28: not significant.
- **F5, E2 vs its classical control** (the same move in the canonical axes): +0.09 pp [−5.74, +6.37] at d = 5 and
  −1.08 pp [−9.56, +7.17] at d = 20. Holm p = 0.98 and 0.62: no significant difference detected.

Neither F4 nor F5 is significant. The protocol's F5 rule (an add-on that improves V4 but does not beat its control) does not
apply directly, because E2 did not improve V4 significantly either. E2 is therefore neither a confirmed improvement
nor evidence for the quantum construction. It is kept only in the extended configuration, as an engineering component.

*Descriptive, not tested:* the two versions of the move win on different classes, and the averages hide this.
- The canonical version is better on separable functions, e.g. f3 at d = 20: 79.6 % vs 8.6 %.
- The natural-orbital version is better on ill-conditioned rotated functions, e.g. f12 at d = 5: 100 % vs 50.8 %.

## 5. Secondary comparisons (descriptive, unadjusted)

- **Sign rule, V2 vs V1:** +4.99 pp [+1.74, +8.48] at d = 5; −0.23 pp at d = 20.
- **Adaptive choice, V4 vs V3:** +3.28 pp [−0.22, +7.83] at d = 5; +0.07 pp at d = 20. The adaptive choice protects
  separable functions, where the natural basis alone hurts. Examples:
  - f2 at d = 20: V3 29.3 %, V4 100 %;
  - f3 at d = 5: V3 15.9 %, V4 57.3 %.
- **IPOP-CMA-ES vs final:** CMA-ES leads by 14.7 pp at d = 5 and 23.1 pp at d = 20 (−14.75 and −23.15 pp with two decimals; p < 0.001). The gap is largest
  on group 4 (multimodal with global structure): 88.8 vs 41.3 % at d = 5 and 65.1 vs 18.2 % at d = 20. At d = 20 it
  is also large on groups 3 and 2: 100 vs 65.1 % and 100 vs 74.5 %.

## 6. Interpretation and limits

- The natural-orbital rotation is mathematically a principal-component rotation of the swarm. The quantum formalism
  (the one-body density matrix and its natural orbitals) is the design source of the mechanism, not a source of
  quantum advantage.
- The conclusions concern these 24 BBOB functions, d = 5 and 20, budget 10⁴·d, and the 15 holdout instances.
  "No significant difference" is never a claim of equivalence.
- One α (0.75) and N = 40 for all variants. The fairness check S1 covers the main comparator.

## 7. Verification and computation

The means, the exact p-values and the Holm adjustments of F1, F2, F4, F5 and S1 were recomputed independently from
the run store:
- from the identity fields, without run keys or the analysis code of this study;
- exact sign-flip distributions by dynamic programming.

All agree with the frozen analysis. F3 was checked against exact distributions (Section 3).

The confirmatory block ran in three resumable parts, about 19 min of wall time on 2 processes (2 202 CPU seconds).
The estimate was about 20 min. Final run-store snapshot: SHA-256
`8d0264e29bcf7308155b12a0e500be57dfdcd2b2d8bc24913b79b28e40657aea`.
