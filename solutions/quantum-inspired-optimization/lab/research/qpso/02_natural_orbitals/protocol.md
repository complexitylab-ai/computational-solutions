# Step 2 protocol: QPSO in the natural-orbital basis, with quantum-inspired add-ons

Status: revision 3 (2026-12-04), **approved by the team on 2026-12-04**, including the α check for V2 and the
12-function screening set. Replaces revision 2 (approved 2026-12-04; kept in `background/protocol_revision2.md`)
before any computation; the changes are listed in Section 8. Later changes are appended as dated amendments.

## 1. Goal and success criterion

Demonstrate that the mathematical formalism of quantum mechanics can be used to construct computational mechanisms
that, integrated into our QPSO, give a reproducible improvement of its computational characteristics on at least one
class of problems. Not a state-of-the-art claim and not a claim of quantum advantage. A quantum-inspired component
counts if it has an independent positive contribution in an ablation. IPOP-CMA-ES is a reference only.

Step 2 is the lab's first demonstration case — *Engineering with Quantum Formalism*; Step 3 is the next one —
*Problem-Specific Algorithm Design*. The aim is a convincing, reproducible engineering case, not an exhaustive academic
study of the algorithm. Accordingly, the exploratory part (α, add-on hyperparameters, add-on selection) is kept short,
and the confirmatory experiment is kept complete: 24 BBOB functions, 2 dimensions, 15 independent instances.

Step 2 is successful if the main result (natural-orbital basis) is confirmed, even if no add-on passes the gate. If no
add-on gives a convincing improvement (Section 5, gate), the add-ons are not refined further: Step 2 confirms NO-QPSO
and closes. No new search cycles for improvements are started within Step 2.

Scope (Step 2 vs Step 3): the potential is given or parametrically adapted; no model of f is built and the problem
geometry is not reconstructed; swarm statistics (positions, pbest, ranks) and values of f at evaluated points may be
used. Every evaluation of f counts in the budget.

Intended output: a public engineering case — the original algorithm, the mathematical basis of the modification,
reproducible experiments, quantitative results.

## 2. Mechanisms

All variants use the historical δ-well kernel J(u) = log(1/u), arithmetic mbest, asynchronous gbest, clipping as in
Step 0, fixed α, population N = 40. The historical QPSO with N = 100 is kept as an external reference only.

**Main mechanism — natural orbitals (main result of Step 2).** The one-body density matrix of the pbest ensemble,
S = Σᵢ (pbestᵢ − mbest)(pbestᵢ − mbest)ᵀ, is diagonalized each iteration; its eigenvectors (natural orbitals) form the
basis in which the δ-well update is applied coordinate-wise: attractor pₖ = φ·(pbestᵢ)ₖ + (1 − φ)·(gbest)ₖ and step
α·|(xᵢ − mbest)ₖ|·J(u) in orbital k. Adaptive variant: per move, natural basis with probability q, canonical otherwise;
q from success rates with forgetting 0.99, clipped to [0.1, 0.9] (exactly as NO-QPSO in Step 1).

**Main ablation variants**

| id | basis | sign of the step | role |
|---|---|---|---|
| V1 | canonical | one per particle | historical QPSO at N = 40 |
| V2 | canonical | per coordinate | classical change only |
| V3 | natural orbitals, always | per coordinate | quantum-inspired basis |
| V4 | adaptive (natural / canonical) | per coordinate | NO-QPSO of Step 1 |

References: historical QPSO exactly as in Step 0 (N = 100, one sign per particle, α = 0.75) — "the original
algorithm"; IPOP-CMA-ES as in Step 1.2, without additional tuning.

**Add-ons** (each added to V4; status: E1, E2 additional; E3 experimental). Each has a classical control that differs
only in the component credited to quantum mechanics. Controls are tuned and run only for add-ons that pass the gate.

- **E1 — excited-state sampling.** With probability p_e per move, the jump vector w is drawn, in coordinates scaled
  per orbital by the ground-state scale Lₖ = α·|(x − mbest)ₖ|, from the density ∝ r^{2n} exp(−r²/(2σ²)): radius
  r = σ·χ with d + 2n degrees of freedom, direction uniform on the sphere. Mathematically this is the uniform average
  over the degenerate states of the d-dimensional isotropic harmonic oscillator with angular momentum l = n and no
  radial node (n_r = 0); it is not a single pure state, and not the average over the whole energy level (which also
  contains l = n − 2, n − 4, …). σ is calibrated so that n = 0 has the same per-coordinate median as the δ-well jump
  (σ = ln 2 / 0.6745). Level n uniform in {1, 2, 3}; grid p_e ∈ {0.05, 0.1, 0.2}.
  Classical control: the same excursions drawn from an isotropic Gaussian with the same mean squared radius,
  E[r²] = σ²(d + 2n), i.e. per-coordinate variance σ²(d + 2n)/d.
- **E2 — few-orbital excitations.** With probability p_f per move, only m natural orbitals are updated (m = 1, 2, 3
  with probabilities 0.60, 0.28, 0.12); the other orbitals keep the particle's pbest. Grid p_f ∈ {0.1, 0.2, 0.3}.
  Classical control: the same move in the canonical basis (coordinate-wise moves).
- **E3 — variational wave-packet width.** A global width factor κ multiplies all jumps; κ₀ = 1, κ ∈ [0.1, 10].
  Each iteration the swarm is split at random into halves using κ·c and κ/c (c = 1.3); for each half the energy
  E = R(κ) + mean of f̃ over its new samples is estimated; f̃ = (f − median)/IQR over the iteration's samples, with
  IQR replaced by the standard deviation if IQR ≤ 10⁻¹²·(1 + |median|), and no update of κ if both are below that
  threshold. κ is multiplied by c^{1/2} towards the half with lower energy and clipped to [0.1, 10]. No extra
  evaluations. Variants differ only in R(κ):
  - quantum: kinetic (zero-point) term R = ħ_t²/κ², ħ_t decreasing **linearly from ħ₀ to 0 in proportion to the used
    evaluation budget**; grid ħ₀ ∈ {0.1, 0.3, 1.0};
  - classical control 1: entropy term R = −T_t·ln κ, T_t linear from T₀ to 0 in the same way; grid T₀ ∈ {0.1, 0.3, 1.0};
  - classical control 2: R = 0 (plain two-point width adaptation; no parameter).

## 3. Problems and instances

BBOB (COCO 2.8.4), d ∈ {5, 20}, budget 10⁴·d evaluations, one run per (function, instance), seeds as in Step 1
(common random numbers across variants).

**Screening set (12 functions)** for the add-on screening and the gate. Fixed now, before any add-on run, from the
Step 1.2 training results (instances 6–10, α = 0.75) by a rule stated in advance:

1. in each of the 5 BBOB groups, the 2 functions with the lowest mean score of NO-QPSO over d = 5 and 20 (the most room
   for improvement);
2. the 2 functions not yet selected with the largest mean gain of NO-QPSO over the historical QPSO. Both are solved
   completely by NO-QPSO; they detect damage by an add-on where the natural basis already works.

| group | selected (rule 1) | NO-QPSO mean score | selected (rule 2) | gain over historical QPSO |
|---|---|---|---|---|
| 1 separable | f3, f4 | 0.32, 0.13 | | |
| 2 low / moderate conditioning | f7, f9 | 0.58, 0.92 | f8 | +0.79 |
| 3 high conditioning, unimodal | f10, f13 | 0.56, 0.59 | f11 | +0.89 |
| 4 multimodal, adequate structure | f15, f19 | 0.09, 0.21 | | |
| 5 multimodal, weak structure | f23, f24 | 0.20, 0.07 | | |

Screening set: f3, f4, f7, f8, f9, f10, f11, f13, f15, f19, f23, f24.

| set | instances | functions | use |
|---|---|---|---|
| training | 6–10 | 24 | linkage tests, α check for V2 |
| training | 6–10 | screening set | add-on screening; tuning of the classical controls of passed add-ons |
| validation | 141–155 | screening set | gate |
| confirmatory holdout | 111–125 | 24 | all primary inference; used once, after the freeze |

Not used in Step 2: instances 96–110 (reserved, Step 1.3 undecided), 126–140 (reserved for Step 3), and the other
12 functions on 141–155.

## 4. Measures and statistics (as in Step 1.2)

Score = fraction of the 51 targets reached; AUC secondary. Paired comparisons: exact sign-flip test over the
functions on integer counts, Holm within each family, function-cluster bootstrap CIs; Wilcoxon over instances
secondary.

**α (taken from Step 1, not re-tuned)**

- **Common α = 0.75** for V1–V4 in all comparisons, and for the final architecture. It is the Step 0 setting of the
  historical QPSO and the value selected for NO-QPSO (= V4) in Step 1.2 in both dimensions (training instances 6–10,
  grid 0.3–1.35, Step 1.2 rule).
- **Fairness check for the comparator:** α of V2 is tuned on the training instances (24 functions) over
  {0.5, 0.6, 0.75, 0.9, 1.05} with the Step 1.2 rule (total targets → total AUC → smaller α). If the selected α_V2
  differs from 0.75 in a dimension, V2 at α_V2 is added to the confirmatory runs in that dimension (comparison S1).
  V1 and V3 are not tuned: V3 at a non-tuned α can only weaken the quantum-inspired claim; V1 enters secondary
  comparisons only.

**Families on the holdout (24 functions, instances 111–125)**

- **F1 (primary, quantum-inspired basis, α = 0.75):** V3 vs V2 and V4 vs V2, per dimension (2 families × 2).
- **F2 (overall improvement):** final architecture vs the historical QPSO (Step 0 configuration), per dimension.
- **F3 (classes of problems, α = 0.75):** V4 vs V2 in each of the 5 BBOB function groups, per dimension (10 tests,
  Holm). With 4–5 functions per group the test is a function-stratified sign-flip over instances (Monte Carlo,
  10⁶ draws); the conclusion concerns the instances of these specific functions.
- **F4 (add-ons):** for each add-on that passed the gate, final architecture vs final architecture without it
  (leave-one-out), per dimension; with one passed add-on this is final architecture vs V4.
- **F5 (quantum vs classical, add-ons that passed):** the add-on vs its classical control(s), per dimension. An add-on
  that improves V4 (F4) but does not beat its classical control (F5) is reported as an engineering improvement, not as
  evidence for the quantum construction.
- Secondary, descriptive: V2 vs V1 (sign rule), V4 vs V3 (adaptive choice), S1 (V4 vs V2 at α_V2, if run; if V4's
  advantage over V2 holds at α = 0.75 but not against V2 at α_V2, the report states that it depends on α),
  IPOP-CMA-ES.

## 5. Procedure

Each step is done once. No second screening, no new add-ons, no re-tuning after the gate.

1. **Linkage tests (no inference):** V4 at α = 0.75 reproduces Step 1 NO-QPSO bitwise, and the historical reference
   reproduces Step 1 historical QPSO bitwise (training instances, 24 functions, 2 dimensions); IPOP-CMA-ES reproduces
   the Step 1.2 runs bitwise on instance 81 (24 functions, 2 dimensions).
2. **α check for V2** (Section 4).
3. **Add-on screening** on the screening set, training instances: each add-on over its 3-point grid, per dimension;
   selection: highest total targets → highest total AUC → the smaller parameter value (weaker intervention). The V4
   runs of step 1 are the reference.
4. **Gate** on validation instances 141–155, screening set: each add-on at its selected setting vs V4. It passes if:
   (a) in at least one dimension the mean improvement over the 12 functions is at least 2 percentage points and
   significant with Holm over the gate family (3 add-ons × 2 dimensions; one-sided exact sign-flip over the 12
   functions); and (b) in the other dimension the observed mean change is not below −2 percentage points. The 2-point
   threshold is a preliminary engineering criterion of practical significance, not a derived constant. The final
   architecture is V4 plus all passed add-ons; if none passes, it is V4.
5. **Classical controls of the passed add-ons only:** tuned on the screening set, training instances, with the same
   grid size and rule as the add-on (E1: p_e grid; E2: p_f grid; E3: T₀ grid; R = 0 has no parameter).
6. **Freeze** (complexitylab.freeze): code, selected parameters, gate decisions, this protocol.
7. **Confirmatory runs** on 111–125, 24 functions, 2 dimensions (720 runs per configuration): V1–V4 at α = 0.75,
   historical QPSO, IPOP-CMA-ES; V2 at α_V2 if required; if add-ons passed, the final architecture, its leave-one-out
   variants and the classical controls. Blocks ≤ 1 h, snapshots after each block.
8. **Analysis** with the frozen script; exploratory analyses separated and labelled, as in Step 1.2e.

**Size and computation time.** Estimated from measured CPU time per run (mean over the 24 functions; d = 5 / d = 20):
V1 0.027 / 0.43 s, V2 0.030 / 0.51 s, V3 0.047 / 0.71 s, V4 0.038 / 0.72 s; historical QPSO 0.029 / 0.44 s and
IPOP-CMA-ES 0.23 / 1.53 s (Step 1.2 store). Add-ons are assumed to cost as much as V4, with +15 % on the screening set
(fewer runs stop early). Wall time = total CPU / 2 processes (in Step 1.2 the parallel efficiency was ≈ 99 %).

| stage | runs | wall time, 2 processes |
|---|---|---|
| linkage tests | 528 | ~2 min |
| α check for V2 | 1 200 | ~3 min |
| add-on screening | 1 080 | ~4 min |
| gate | 1 440 | ~5 min |
| tuning of classical controls | 0–1 200 | 0–4 min |
| confirmatory runs (6–15 configurations) | 4 320–10 800 | 14–34 min |
| **total** | **≈ 8 600–16 200** | **≈ 0.5–0.9 h** |

The range depends on how many add-ons pass the gate and on whether S1 is needed. If the add-ons cost up to 20 % more
than assumed, the total stays below about 1 h.

## 6. Reporting

All pre-registered comparisons are reported, including negative ones. Wording: "no statistically significant
difference was detected", never equivalence. The natural-orbital rotation is mathematically a PCA of the swarm; the
report states that the quantum formalism is the design source, not a source of quantum advantage. The add-on
screening and the gate are reported as exploratory selection on 12 functions; claims about add-ons rest only on F4 and
F5 (24 functions, holdout).

## 7. Infrastructure

New code in `lab/research/qpso/02_natural_orbitals/` (Step 1 code stays frozen); store
`data/qpso/runs/step2.sqlite`; shared package unchanged (runner, freeze, snapshots, statistics).

## 8. Changes from revision 2

1. **α:** the common α is fixed at 0.75 from Step 1 instead of being selected for V1–V4 over a 5-point grid
   (−4 800 runs); individually tuned α for V1–V4 is dropped, except the fairness check for V2 (1 200 runs).
2. **Add-on screening and gate** on 12 functions fixed in advance (Section 3), one pass, instead of all 24.
3. **Classical controls** are tuned and run only for add-ons that pass the gate.
4. **Confirmatory experiment unchanged in scope:** 24 functions, d = 5 and 20, 15 independent instances.
5. **Explicit stop rule:** add-ons that do not pass the gate are not refined; Step 2 then confirms NO-QPSO and closes.
6. **Size:** ≈ 8 600–16 200 runs, ≈ 0.5–0.9 h (revision 2: ≈ 20 000–26 000 runs, ≈ 1.0–1.4 h by the same measurement).
7. Goal section: Step 2 and Step 3 framed as the lab's two successive demonstration cases.
