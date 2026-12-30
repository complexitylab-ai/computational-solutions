# Confirmatory series v3 on Dh (pre-registered 2026-12-30, before any v3 run)

## Questions
H1. Does L + A (arm F) beat L alone (arm L) on Dh at 50 evaluations when the feedback format is the same?
H2. Is F's gain due to A's surrogate-guided proposals, i.e. does F beat the same protocol with A's slots filled by random
    designs inside L's contract (arm R)?
H3. (descriptive) Spread of final results per arm; number of runs better than the best A-surrogate seed on Dh (0.677).

## Design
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

## Decision rules (fixed now)
Gain in triple t: g_t = final(L) - final(F) for H1; h_t = final(R) - final(F) for H2 (lower objective is better).
- H1 GO if mean(g) >= 0.02 AND g_t > 0 in at least 4 of 5 triples. Otherwise NO-GO.
- H2 GO if mean(h) >= 0.02 AND h_t > 0 in at least 4 of 5 triples. Otherwise NO-GO.
- Reported in addition: one-sided sign test, paired bootstrap 90 % interval of the mean gain, per-arm median and range.
Interpretation fixed in advance:
- H1 GO and H2 GO: L + A beats L alone on Dh, and the gain is due to A's search.
- H1 GO and H2 NO-GO: the gain comes from the protocol (contract, summary, extra exploratory slots), not from A's model.
- H1 NO-GO: at this budget and format L alone is sufficient on Dh; L + A is reported as a stabiliser only if H3 shows it.
n = 5 is still small: 5/5 gives a one-sided sign-test p = 0.031, 4/5 gives p = 0.19.

## Secondary (after the runs)
CHGNet (strain + the 3 weakest EMT pairs) for the best design of every v3 run and for the best design of the best 3
A-surrogate seeds on Dh; pass rate per arm. Descriptive only.

## Addendum (2026-12-30, after the analysis of t1-t5, before any t6-t10 run): replication v3b
Reason: v3 gave NO-GO on H1 and H2 with a positive but small mean gain (+0.012, 4/5); v3b estimates the effect size.
- Triples t6..t10, protocol identical to t1..t5 (same briefs, arms, schedule, compact feedback, evaluator).
- Label permutations (numpy default_rng(20261231)): t6 M1=Pd M2=Cu M3=Au M4=Ni | t7 M1=Ni M2=Au M3=Cu M4=Pd |
  t8 M1=Ni M2=Pd M3=Au M4=Cu | t9 M1=Au M2=Cu M3=Ni M4=Pd | t10 M1=Au M2=Cu M3=Pd M4=Ni
- Decision rules: (a) v3b alone, the same rules as above (mean >= 0.02 and >= 4 of 5); (b) pooled t1..t10, fixed now:
  GO if mean gain >= 0.02 AND gain > 0 in >= 8 of 10 triples (one-sided sign test p = 0.055). Reported in addition:
  pooled mean, paired bootstrap 90 % interval, Wilcoxon signed-rank p. The v3 verdicts above stand as they are.
