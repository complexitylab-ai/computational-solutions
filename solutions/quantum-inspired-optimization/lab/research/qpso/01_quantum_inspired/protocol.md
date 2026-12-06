# Step 1 protocol: Quantum-Inspired Optimization — Computational Value of Quantum Potentials and Representations

Status: approved by the team on 2026-12-04 (Step 1 and Step 1.1). Items marked **[TO CONFIRM]** are proposals
that must be fixed by the team before Step 1.2 (main experiments). This file is written before any main
experiment; later changes are appended as dated amendments, never edited in place.

## 1. Research question

Which computational value do mathematical objects of quantum mechanics give to a classical optimizer?
QPSO is kept as the architecture; only the probabilistic mechanism of the jump is replaced. We study the map

V(y) → ψ₀(y) → |ψ₀(y)|² → search kernel,

for several potentials (Level I: quantum potentials) and for two representations of one state (Level II:
position and momentum). A better kernel does not prove a quantum advantage: the same kernels can be produced
classically. We test the productivity of transferring QM mathematics, not a quantum speed-up.

## 2. Kernels (jump-length distributions)

| id | name | mathematical source | density of the jump y (scale 1) | tail |
|---|---|---|---|---|
| 0 | laplace | δ-well, position representation (historical QPSO) | exp(−2\|y\|) | e^{−c\|y\|} |
| 1 | gauss | harmonic oscillator | exp(−y²/2) | e^{−cy²} |
| 2 | airy | linear potential V ∝ \|y\|, even ground state | Ai(\|y\| + a₁′)², a₁′ = first zero of Ai′ ≈ −1.01879 | e^{−c\|y\|^{3/2}} (with an algebraic factor) |
| 3 | logistic | Pöschl–Teller well, λ = 1 | sech²(y) | e^{−c\|y\|} |
| 4 | square | finite square well, z₀ = 2 (half-width 1) | cos²(zy) inside, cos²z·e^{−2κ(\|y\|−1)} outside; z = 1.0298665, κ = 1.7144605 | e^{−c\|y\|} |
| 5 | t3 | δ-well, momentum representation \|φ₀(k)\|² | (1 + y²)⁻² (Student t, 3 d.o.f., scaled) | \|y\|⁻⁴ |
| 6 | cauchy | external control, not a bound state | (1 + y²)⁻¹ | \|y\|⁻² |

Kernels 0–5 are quantum-inspired; kernel 6 is a classical control. The momentum kernel distinguishes a
physically exact change of representation (ψ₀ → φ₀ by Fourier transform) from our algorithmic hypothesis
(using |φ₀|² as a kernel of spatial search).

## 3. Update rule, normalization, random numbers

Coordinate j of particle i: x′ = p ± α |x − mbest| · J_K(u), u ~ U(0,1), followed by clipping to the region of
interest, exactly as in the historical QPSO.

- **Normalization by the median.** J_K(u) = (ln 2 / m_K) · Q_K(u), where Q_K is the inverse survival function of
  |Z| (P(|Z| > Q_K(u)) = u) and m_K = Q_K(1/2). Every kernel has median(J) = ln 2, the median of the historical
  ln(1/u). The median jump is α|x − mbest| ln 2 for every kernel, so α keeps its historical meaning. The
  normalization does not equalise variances (Cauchy has none); results are interpreted as the effect of the
  *shape* at an equal characteristic jump scale.
- **Laplace kernel:** the historical expression log(1./u), unchanged.
- **Common random numbers:** all kernels transform the same u; kernels draw no random numbers; the random stream
  does not depend on the kernel. Q_K works directly with u (no 1 − u in the tails). u = 0 gives J = ∞ for every
  kernel, as in the original script.
- **Accuracy of Q_K** (tests/test_kernels.py): relative error ≤ 3.5·10⁻¹³ against 50-digit mpmath references for
  u from 0.999 to 10⁻¹⁶.

## 4. Base architectures

| base | description | population |
|---|---|---|
| historical | Step 0 algorithm: canonical axes, one sign per particle, arithmetic mbest, asynchronous gbest, fixed α, clipping | N = 100, as in the original script **[TO CONFIRM]** |
| NO-QPSO | adaptive choice between canonical and PCA basis (success rates, forgetting 0.99, probability in [0.1, 0.9]), independent sign per coordinate, arithmetic mbest, fixed α | N = 40, as in the 2026-12-02 study **[TO CONFIRM]** |

The sign semantics are part of each base and are not changed within a series. The fast implementation of the
historical base is linked to Step 0 by tests/test_step0_equivalence.py (random stream identical; local dynamics
identical to rounding; statistical equivalence of complete runs). The new NO-QPSO implementation is linked to
the 2026-12-02 implementation by tests/test_noqpso_vs_previous.py.

## 5. Series

- **Series A — shape at equal α.** α ∈ {0.5, 0.75, 1.0}, the same grid for every kernel, no tuning. Question: the
  contribution of the distribution shape itself.
- **Series B — tuned α.** α tuned separately for every (kernel, base, dimension) on the training instances, with
  the same tuning budget for every kernel. Question: the practical potential of each shape.
  - Grid **[TO CONFIRM]**: α ∈ {0.4, 0.5, 0.6, 0.75, 0.9, 1.05, 1.2}.
  - Selection: highest mean score on the training instances (24 functions × 5 instances); ties → higher mean AUC
    → smaller α.

## 6. Problems and runs

- BBOB, 24 functions, dimensions 5 and 20, COCO 2.8.4 functions (bit-exact with cocoex).
- Instances:
  - **training 6–10**: tuning (series B) and the pilot;
  - **holdout 81–95**: primary inference, used once, for no algorithmic decision;
  - **historical 1–5, 71–80**: secondary report for continuity with 2026-12-02 (not for inference; the corrected
    NO-QPSO was selected on these instances).
- One run per (function, instance). Seed = 7 000 003·f + 1009·d + instance, the same for every algorithm (common
  random numbers across kernels and series).
- Budget 10⁴·d evaluations, initialization included; iterations run while a full iteration fits in the budget;
  a run stops when f − f_opt ≤ 10⁻⁸.

## 7. Measures

- **Primary:** score of a run = fraction of the 51 targets f_opt + 10^k, k = 2, 1.8, …, −8, reached within the
  budget; the measure of an algorithm is the mean over the 360 holdout problem instances of a dimension.
- **Secondary:** AUC (area under the run's ECDF over log10(evaluations/d) in [0, 4]); scores by BBOB function
  group; CPU time per run; cost of one jump sample per kernel.

## 8. Statistics **[TO CONFIRM: families]**

- Comparison: each kernel vs the Laplace kernel within the same base, dimension and α (series A) or tuned α
  (series B).
- Test: paired Wilcoxon signed-rank over the 360 holdout problem instances (zero differences split).
- Families for the Holm correction (α_FWER = 0.05):
  - series A: one family per (base, dimension, α) = 12 families of 6 comparisons;
  - series B: one family per (base, dimension) = 4 families of 6 comparisons.
- Effect size: mean paired score difference with a 95% bootstrap CI, functions resampled with replacement with all
  their instances (10 000 replicates, seed 0); number of instances better/worse.
- Descriptive only (no tests): function groups, historical instances, IPOP-CMA-ES, CPU time.

## 9. External reference

IPOP-CMA-ES (pycma): x₀ ~ U[−4, 4]^d, σ₀ = 2, default population 4 + ⌊3 ln d⌋ doubled at each restart, the same
budget, stopping rule and seeds; holdout and historical instances; no tuning. Not part of the ablation.

## 10. Interpretation and reporting rules

- All results are reported, including negative ones; no kernel, function or instance is excluded.
- Holdout results are produced once, after the series-B tuning is frozen.
- Claims are about shapes of search kernels derived from QM objects, at an equal median jump scale; no claim of
  a quantum advantage.

## 11. Pilot (Step 1.1)

Training instance 6 only; 7 kernels × 2 bases × 24 functions × d ∈ {5, 20} at α = 0.75. Purpose: cost
estimate and sanity checks. No algorithmic decision is taken from the pilot. Report: results/pilot/.

## 12. Reproducibility

Code identified by SHA-256 (MANIFEST.sha256 of each delivered archive) until Git is used; environment in
lab/requirements-lock.txt; seeds as in section 6; raw results in data/qpso/raw/ (outside Git).

---

## Amendment 1 — 2026-12-04 (Step 1.1a, approved by the team)

Decisions on the items marked [TO CONFIRM] and refinements after the review of Step 1.1. They replace the
corresponding statements above; the original text is kept unchanged for the record.

1. **Populations (§4):** historical QPSO N = 100, NO-QPSO N = 40 — confirmed. Kernels are compared within one base;
   differences between the two bases cannot be attributed to the basis alone (population size and sign semantics
   also differ).
2. **Series B grid (§5):** α ∈ {0.4, 0.5, 0.6, 0.75, 0.9, 1.05, 1.2} — confirmed, with the selection rule of §5.
3. **Historical instances (§6):** series A is NOT run on the historical instances (they were used to develop
   NO-QPSO); only series B (tuned α) is reported there, as secondary results.
4. **Reuse of identical runs:** runs are content-addressed (amendment item 9). A series-B holdout run whose tuned α
   equals a series-A value (0.5 or 0.75) is the same run and is not recomputed. Series-B tuning is frozen before any
   holdout run is computed.
5. **Primary test (§8), replacing the Wilcoxon test over 360 instances:** exact two-sided sign-flip permutation test
   over the 24 functions. For kernel K vs Laplace L within a family:
   D_f = Σ_i (n_{K,f,i} − n_{L,f,i}) over the 15 instances of function f, where n is the number of reached targets
   (integer, so the computation is exact); T = |Σ_f D_f|; p = #{s ∈ {−1, 1}²⁴ : |Σ_f s_f D_f| ≥ T} / 2²⁴, all
   16 777 216 sign vectors enumerated. Validity assumes that under H0 the joint distribution of (D_1, …, D_24) is
   invariant to independent sign changes; equality of means alone is not sufficient. Conclusions concern the 24 BBOB
   functions, not arbitrary optimization problems.
   - The Wilcoxon test over the 360 instances is kept as a secondary statistic (comparison with earlier results).
   - Holm families as proposed in §8 (series A: 12 families × 6; series B: 4 families × 6) — confirmed. Error control
     holds within each family, not over the whole study (96 comparisons).
   - Effect size unchanged: mean paired score difference with the function-cluster bootstrap CI.
6. **Kernels (§3):** gauss, the inside of the square well and t3 now use quintic Hermite tables in w = −ln u with
   nodes from exact forward formulas (like airy). Verified against 50-digit mpmath references for u from 1 − 2⁻⁵³ to
   10⁻¹⁶: relative error ≤ 2.5·10⁻¹⁵ for these kernels; continuity and monotonicity at all table / closed-form
   boundaries. Cost per sample 37–60 ns (was 400–570 ns). The cauchy closed form uses tan(π(1 − u)/2) for u > 1/2.
   The historical Laplace expression log(1./u) is unchanged; near u = 1 it loses relative accuracy (absolute error
   ≤ 1.1·10⁻¹⁶ at u = 1 − 2⁻⁵³).
7. **Target registration:** targets reached during the initialization are registered at the evaluation that reaches
   them (previously at the N-th evaluation). The search is unchanged; AUC and ECDF are affected, the score is not.
8. **Equivalence wording:** tests without an equivalence margin are reported as "no statistically significant
   difference was detected", not as equivalence.
9. **Computation standard (lab-wide):** all runs go through `complexitylab.runner`: content-addressed run identity
   (algorithm and parameters, problem and instance, budget and stopping rule, seed, hashes of the algorithm sources,
   of the shared package and of the COCO library, computational environment); atomic persistence in SQLite;
   checkpointing; idempotency; deterministic replay (verified by killing and resuming real QPSO blocks); portable
   snapshots through the SQLite backup API with SHA-256 after every block. Store: `data/qpso/runs/step1.sqlite`.
10. **IPOP-CMA-ES (§9)** runs through the same runner (`qiopt.experiment.cma_task`), without bounds as is standard for
    BBOB (the QPSO family clips to [−5, 5]).
11. **Freeze:** before any holdout run, the code, configurations, tuning procedure and analysis scripts are frozen;
    the frozen state is identified by a SHA-256 manifest and recorded here as Amendment 2.

## Amendment 2 — 2026-12-04 (Step 1.2b, approved by the team; recorded before the additional runs)

Decision after the review of the initial series-B tuning. It is based on the training instances 6–10 only; no run on
the holdout (81–95) or historical (1–5, 71–80) instances existed when it was taken.

1. **Reason.** With the grid of Amendment 1, item 2, the selected α lay on an edge of the grid in 4 of 28
   configurations: cauchy at 0.4 (historical d = 5, historical d = 20, NO-QPSO d = 20) and square at 1.2 (historical
   d = 20). For cauchy, NO-QPSO d = 20, the score decreased monotonically over the whole grid. The optimum may lie
   outside the grid, which would leave these kernels under-tuned in series B.
2. **Extended grid (§5; replaces Amendment 1, item 2):** α ∈ {0.3, 0.4, 0.5, 0.6, 0.75, 0.9, 1.05, 1.2, 1.35} for
   all 7 kernels, both bases and both dimensions, so that every kernel receives the same tuning budget: 9 values ×
   28 configurations × 120 runs = 30 240 training runs (23 520 already computed, 6 720 added).
3. **Selection rule unchanged:** highest total number of reached targets (integer), ties → highest total AUC →
   smallest α.
4. **Last extension in Step 1.** If a selected α again lies on an edge (0.3 or 1.35), the grid is not changed again:
   the case is reported as a limitation (the kernel may be under-tuned in series B), and the question moves to
   Step 2.
5. **Freeze:** Amendment 1, item 11 (freeze recorded as Amendment 2) is replaced by Amendment 3, after the review
   found defects of the freeze mechanism.

## Amendment 3 — 2026-12-04 (Step 1.2c: freeze procedure; proposed together with the freeze)

Replaces Amendment 1, item 11. The review of Step 1.2b found four defects of the first freeze mechanism: approval
re-created the manifest instead of approving the reviewed one; the guard checked only the files listed in the
manifest (a freeze.json with an empty file list and an invalid checksum was accepted); the COCO binary and the
computational environment were not frozen; the analysis rebuilt run keys from the environment of the machine running
it. The approval of this amendment and of the freeze is recorded in `experiments/step1_2/freeze_approval.json`, not
in this protocol, because the protocol is itself part of the frozen state.

1. **Scope.** The frozen state is every file matched by `FREEZE_SCOPE` (`experiments/step1_2/config.py`): the
   dependency lock file, the sources and tests of the shared package, the `qiopt` sources, the Step 1.2 scripts, the
   Step 1 tests, `results/step1_2/tuned_alpha.json` and this protocol. The manifest must be complete: the files that
   match the scope must be exactly the listed ones.
2. **Computational identity.** The code hashes that enter the run keys (algorithm sources, shared computation
   modules, COCO binary and source) and the computational environment (Python, NumPy, numba, llvmlite, SciPy; pycma
   for IPOP-CMA-ES) are part of the freeze.
3. **Proposal.** `make_freeze.py --propose` writes `freeze_proposed.json` with its self-hash (`content_sha256`) and
   prints the SHA-256 of the file. It refuses if the tuning cannot be reproduced from the store
   (`tune.py --check`), if `tuned_alpha.json` was computed with another computational identity, or if the store
   already holds runs on the holdout (81–95) or historical (1–5, 71–80) instances.
4. **Approval.** The team approves the SHA-256 of `freeze_proposed.json`. `make_freeze.py --approve <SHA-256> --by
   "<decision>"` accepts only the file with exactly this SHA-256 that still matches the current state, copies it byte
   for byte to `freeze.json` and writes `freeze_approval.json`. The three freeze files are outside the scope.
5. **Guard.** Before any holdout or historical block, `run_block.py` requires: the approval document; `freeze.json`
   with the approved SHA-256; a valid self-hash; the declared scope; a complete and unchanged manifest; the same
   computational identity as frozen. Any failure refuses the block.
6. **Analysis.** The holdout and historical analyses build run keys from the computational identity recorded in
   `freeze.json` (the training-mode pipeline test: from the identity recorded in `tuned_alpha.json`), so they can be
   repeated on another machine; they require the approved freeze with unchanged files.
7. **Changes after the freeze** require a new dated amendment and a new freeze.
