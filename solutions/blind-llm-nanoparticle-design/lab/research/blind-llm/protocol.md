# Protocols

[Back to the technical report](README.md)

Three protocols, each written before the runs it governs and reproduced here verbatim (headings demoted by one level).
SHA-256 of each file as fixed: gate `9e1c7baa25cf6667…`, pilot v2 `0941bdddeb52fd9a…`, series v3 with its
addendum `ddaf774e7b399182…`. The series v3 file was also hashed when it was fixed: see
`results/v3_prereg_sha256.txt` (first version 17:55 UTC; with the replication addendum 18:48 UTC, 2026-12-30).

## 1. Headroom gate

*Headroom gate for the open-representation Pt core–shell task (fixed before any search result)*

Written 2026-12-29, before running any search on these shapes.

### Task (per shape; the shape is fixed within a task)
- Shapes: Mackay icosahedron Ih (309 atoms, 11 orbits), Marks decahedron Dh p=4 q=3 r=1 (318 atoms, 30 orbits), truncated octahedron TO length 8 cutoff 2 (314 atoms, 15 orbits). Orbits = sets of atoms with identical sorted distance profiles in the ideal cluster.
- Design: one element per orbit from {Pt, Ni, Cu, Pd, Au}. Oracle: asap3 EMT, FIRE fmax 0.02 eV/Å, ≤ 800 steps, convergence logged.
- Constraints: surface Pt share ≥ 0.9 (analytic); surface Pt–Pt strain vs the pure-Pt particle of the same shape in [−3 %, −1 %]; stability: for every (surface orbit, adjacent subsurface orbit) pair with Pt on the surface side and another metal below, the representative swap must cost > 0.05 eV after relaxation.
- Objective (minimize): feasible: pt_frac + 2·|strain − (−0.02)| (1 % strain deviation = +0.02); infeasible: 1 + violation.

### Arms in the gate (10 seeds each, budget 50 oracle calls)
- **A-sur**: generic multi-channel surrogate: features = one-hot (orbit × element) plus element counts per (layer, element) and per (surface coordination, element); separate bootstrap-ridge ensembles (K = 8, common alpha) for strain and for each swap channel; P(feasible) from ensemble mean and spread; inner search = simulated annealing over designs satisfying the analytic surface constraint; 10 random valid initial designs, then one design per round.
- **A-tpe**: Optuna TPE, categorical per orbit, deterministic repair of the surface constraint.
- **Concepts** (no search): textbook core–shell designs (Pt shell 1 or 2 layers over Ni, Cu, Pd cores; Pd or Ni buffer; Au on lowest-coordination surface orbit).
- **Reference**: A-sur with budget 300, 2 seeds; reference value = best feasible objective found by any run on that shape.
- No physics templates are given to the A arms.

### Gate rule
Strong A = the better of A-sur and A-tpe by median objective at 50 calls.
A shape **passes** if strong A at 50 calls has
(a) ≥ 3 of 10 infeasible seeds, **or**
(b) median gap to the reference ≥ max(0.04, 0.1 × (1 − analytic Pt floor of the shape)),
**and** the best concept is not better than strong A's median.
The task **passes** if at least 2 of the 3 shapes pass. Otherwise the open-representation Pt task is closed.

## 2. Pilot test of the combination (protocol v2)

*Pilot of protocol A<->L v2 on Dh (pre-registered 2026-12-30, before any v2 run)*

### Question
Does the role-split protocol v2 (L = physics, hypotheses, search contract; A = statistics + combinatorial search inside L's contract)
beat L alone on Dh (30 orbits, 27 swap pairs) at the same budget of 50 evaluations?

### Pairs (shared round 1 = the same 10 L designs and results)
- Pair 1: control = Dh_b1 (L alone, already run, final 0.6603); v2 branch "v2a" starts from Dh_b1 round 1.
- Pair 2: control = Dh_b2 (L alone, already run, final 0.7394); v2 branch "v2b" starts from Dh_b2 round 1.
- Pair 3: new L-alone run Dh_b3 (compact feedback) and v2 branch "v2c" from its round 1 (compact feedback).
- Metal labels fixed (M0=Pt, M1=Cu, M2=Au, M3=Ni, M4=Pd), never shown to L.

### v2 rules
- Budget per round (L/A): r1 10/0 (shared), r2 6/4, r3 6/4, r4 5/5, r5 3/7. Total L 30, A 20.
- Each round L submits its designs plus a contract for A: orbit groups, allowed metals per orbit, ceiling on Pt fraction,
  optional pairwise group interactions.
- A: multi-channel bootstrap-ridge surrogate (strain + every swap-pair dE channel) on L's group features + layer features,
  refitted on ALL history; simulated annealing over single-orbit and whole-group moves inside the contract; no duplicates
  of past designs or L's current designs. A proposes after L's designs of the round are evaluated.
- Report to L after each round: raw results of the round's designs (pairs 1-2: full dE list, same as control; pair 3: compact,
  same as its control), plus (a) two-track summary: top-3 feasible, top-3 low-Pt near-misses (infeasible, Pt fraction below best
  feasible) with failing pairs; (b) regression summary from A: largest group/metal contributions to strain, to the 4 weakest dE
  channels, and the 3 largest strain-model residuals.
- Compact format (pair 3, both arms): obj, Pt fraction, surface share, strain, feasible, number of tested/failed pairs, min dE,
  3 weakest pairs.

### Go / No-Go (fixed now)
GO if all three: (1) v2 is not worse than its control by more than 0.005 in any pair; (2) v2 is better in >= 2 of 3 pairs;
(3) mean gain (control - v2) >= 0.02.  Otherwise NO-GO. (Directional pilot only: n=3 cannot be significant.)
Known risk, recorded in advance: Dh_b1's gain came from an L long shot in round 5; v2 gives L only 3 slots there.

### After
CHGNet check of the best design of each arm in each pair (strain + 3 weakest pairs).

## 3. Confirmatory series (protocol v3)

*Confirmatory series v3 on Dh (pre-registered 2026-12-30, before any v3 run)*

### Questions
H1. Does L + A (arm F) beat L alone (arm L) on Dh at 50 evaluations when the feedback format is the same?
H2. Is F's gain due to A's surrogate-guided proposals, i.e. does F beat the same protocol with A's slots filled by random
    designs inside L's contract (arm R)?
H3. (descriptive) Spread of final results per arm; number of runs better than the best A-surrogate seed on Dh (0.677).

### Design
- Shape Dh (318 atoms, 30 orbits, 27 swap pairs), evaluator and objective unchanged (asap3 EMT, FIRE fmax 0.02, <= 800 steps).
- 5 triples t1..t5. Each triple: one fresh L agent writes round 1 (10 designs) from the neutral specification; three fresh L
  agents (arms L, F, R) continue from the same round 1 and its results. All agents are blind to arm and to other agents.
- Label permutation per triple (M0 = Pt always; generated with numpy default_rng(20261230)):
  t1 M1=Pd M2=Cu M3=Ni M4=Au | t2 M1=Ni M2=Pd M3=Cu M4=Au | t3 M1=Ni M2=Au M3=Cu M4=Pd
  t4 M1=Cu M2=Au M3=Pd M4=Ni | t5 M1=Cu M2=Ni M3=Pd M4=Au
- Feedback format: compact in every arm and round (obj, M0 fraction, surface M0, strain, feasible, tested/failed pairs, min dE,
  3 weakest pairs).
- Arm L: rounds 2-5 = 10 L designs each; raw results only.
- Arm F: rounds 2-5 = 6 L designs + contract, then 4 A designs (A as in PROTOCOL_V2: bootstrap-ridge surrogate on L's groups,
  simulated annealing inside the contract). Raw results + A's summary (two-track + regression + largest strain misses).
- Arm R: identical to F, including the prompt, the summary and the wording, except that the 4 partner designs per round are
  drawn uniformly at random inside L's contract (allowed metals, pt_frac_max, repair, no duplicates).
- Budget 50 evaluations per run (L arm: 50 by L; F and R: 34 by L, 16 by partner).
- Every run is reported. An agent failure is handled by re-sending the same round inputs to the same agent (or, if the agent is
  lost, to a fresh agent given the full history); this is logged.

### Decision rules (fixed now)
Gain in triple t: g_t = final(L) - final(F) for H1; h_t = final(R) - final(F) for H2 (lower objective is better).
- H1 GO if mean(g) >= 0.02 AND g_t > 0 in at least 4 of 5 triples. Otherwise NO-GO.
- H2 GO if mean(h) >= 0.02 AND h_t > 0 in at least 4 of 5 triples. Otherwise NO-GO.
- Reported in addition: one-sided sign test, paired bootstrap 90 % interval of the mean gain, per-arm median and range.
Interpretation fixed in advance:
- H1 GO and H2 GO: L + A beats L alone on Dh, and the gain is due to A's search.
- H1 GO and H2 NO-GO: the gain comes from the protocol (contract, summary, extra exploratory slots), not from A's model.
- H1 NO-GO: at this budget and format L alone is sufficient on Dh; L + A is reported as a stabiliser only if H3 shows it.
n = 5 is still small: 5/5 gives a one-sided sign-test p = 0.031, 4/5 gives p = 0.19.

### Secondary (after the runs)
CHGNet (strain + the 3 weakest EMT pairs) for the best design of every v3 run and for the best design of the best 3
A-surrogate seeds on Dh; pass rate per arm. Descriptive only.

### Addendum (2026-12-30, after the analysis of t1-t5, before any t6-t10 run): replication v3b
Reason: v3 gave NO-GO on H1 and H2 with a positive but small mean gain (+0.012, 4/5); v3b estimates the effect size.
- Triples t6..t10, protocol identical to t1..t5 (same briefs, arms, schedule, compact feedback, evaluator).
- Label permutations (numpy default_rng(20261231)): t6 M1=Pd M2=Cu M3=Au M4=Ni | t7 M1=Ni M2=Au M3=Cu M4=Pd |
  t8 M1=Ni M2=Pd M3=Au M4=Cu | t9 M1=Au M2=Cu M3=Ni M4=Pd | t10 M1=Au M2=Cu M3=Pd M4=Ni
- Decision rules: (a) v3b alone, the same rules as above (mean >= 0.02 and >= 4 of 5); (b) pooled t1..t10, fixed now:
  GO if mean gain >= 0.02 AND gain > 0 in >= 8 of 10 triples (one-sided sign test p = 0.055). Reported in addition:
  pooled mean, paired bootstrap 90 % interval, Wilcoxon signed-rank p. The v3 verdicts above stand as they are.
