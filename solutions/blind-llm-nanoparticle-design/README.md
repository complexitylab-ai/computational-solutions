# Blind LLM Nanoparticle Design

**Can a language model that never sees the names of the metals design better catalyst nanoparticles than optimization algorithms, with the same 50 design evaluations?**

The task is to choose one metal for each symmetry orbit of a 309–318-atom nanoparticle. The particle should use as little platinum as possible. At least 90 % of its surface atoms must be platinum, and the surface must be compressed by about 2 %. No subsurface atom may prefer to swap places with a surface platinum atom. Every design is evaluated by atomistic simulation with the EMT potential: one relaxation of the particle and one more for each swap test that the design triggers. Each method gets 50 design evaluations.

The language model sees the metals only as labels M0–M4. It reasons from the numbers that each evaluation returns.

## What we achieved

Objective: Pt fraction + 2·|strain + 2 %| for feasible designs (lower is better); infeasible designs score above 1.

| Particle (orbits) | Language model, 50 evaluations | Surrogate model, 10 seeds: median (best) | TPE, 10 seeds: median (best) | Algorithms with 6–10× the budget |
|---|---:|---:|---:|---|
| Truncated octahedron (15) | **0.622** (2 of 2 runs, exploratory) | 0.773 (0.690) | 0.782 (0.692) | TPE, 300: 0.689 and 0.688 |
| Icosahedron (11) | **0.4858** (2 of 2 runs, exploratory; one stopped at 20 evaluations at the floor) | 0.615 (0.4855) | 0.555 (0.526) | TPE, 300: 0.499 and 0.486 |
| Decahedron (30) | **0.585**, median of 10 runs (0.544–0.616), confirmatory series | 0.702 (0.677) | 9 of 10 infeasible | surrogate, 300: 0.730; TPE, 500: 0.658 and 0.606 |

<p align="center">
  <img src="docs/decahedron_results.png" width="700"
       alt="Decahedron: final results of 10 language-model runs and of the algorithms">
</p>

*On the decahedron, all 10 language-model runs beat every surrogate seed at 50 evaluations. No algorithm run reached the language model's median even with 6–10 times the budget; the better TPE run at 500 evaluations beat 2 of the 10 language-model runs. On the truncated octahedron and the icosahedron the evidence is two runs each; on the icosahedron, 3 of 10 surrogate seeds reached the same level as the language model.*

## What the language model did

Without metal names, the model inferred from the swap energies that a subsurface metal can be stabilised by its environment: by an expanding deep core or by isolation among platinum neighbours. It then made whole-layer structural changes that the surrogate did not propose. One of the best decahedron designs (0.544, found by four independent runs) has a gold deep layer, nickel in 7 of 9 subsurface orbits and nickel on two small surface orbits (12 of the 172 surface atoms). Runs with differently permuted labels converged to the same real designs.

## Does adding an optimization algorithm help?

We tested whether the language model works better together with the surrogate model, which proposes part of the designs inside a search region that the language model specifies. The test was fixed in advance in two steps: a series of 5 triples of runs on the decahedron, then a replication with 5 more, each fixed before its own runs. Each triple compares the language model alone, the language model with the surrogate, and a blinded control in which the surrogate's designs were replaced by random designs in the same region.

| With the surrogate, minus the language model alone | Mean gain | Better in | 90 % bootstrap interval | Required (pre-set) |
|---|---:|---:|---:|---|
| 10 triples | +0.009 | 7 of 10 | −0.009 to +0.027 | mean ≥ 0.02 and ≥ 8 of 10 |

The combination did not show an advantage by the pre-set criterion: the mean gain was positive, but small, and its interval includes zero. The surrogate supplied reliable designs (77 of its 160 designs were feasible, against 9 of 160 random ones), but in this setting, with few evaluations and discrete choices, that did not translate into better final designs.

<p align="center">
  <img src="docs/coupling_series.png" width="700"
       alt="Ten triples: language model alone, with the surrogate, with random designs">
</p>

## Do the designs hold up in a second model?

We re-checked the best design of every decahedron run with CHGNet, a machine-learned interatomic potential trained on DFT data: the strain and the three weakest swap tests of each design.

| Best designs of | Passed the CHGNet re-check |
|---|---:|
| Language model alone, 10 runs | 8 of 10 |
| Language model with the surrogate, 10 runs | 7 of 10 |
| Language model with random designs, 10 runs | 4 of 10 |
| The 3 best surrogate seeds | 0 of 3 |

<p align="center">
  <img src="docs/chgnet_transfer.png" width="700"
       alt="Transfer from EMT to CHGNet">
</p>

*Passing is concentrated among the best-scoring designs: 6 of the 7 distinct designs below 0.575 passed, 3 of 12 above. Every design found by three or more runs passed. A pass here covers three swap pairs; the two best decahedron designs of the preceding three-run pilot (0.544 and 0.571) passed a full check of all their 20 and 18 active pairs.*

## How we tested

- Evaluator: asap3 EMT with FIRE relaxation. Three particle shapes; symmetry orbits from interatomic-distance fingerprints. Analytic lower bounds on the Pt fraction, in table order: 0.535, 0.4854 and 0.503.
- Algorithms: a bootstrap-ridge surrogate with simulated annealing and Optuna TPE, 10 seeds each, every evaluation counted, plus a few runs with 150–500 evaluations.
- Equal budgets mean an equal number of design evaluations. The number of relaxations per evaluation depends on the design: on the decahedron a run of 50 evaluations needed, in median, 1,106 relaxations for the language model alone, 513 for the surrogate and 996 for TPE. The longer algorithm runs used more relaxations than any language-model run (2,237 for the surrogate with 300 evaluations, about 7,600 for TPE with 500) and still did not reach its median. Computing cost is not equal either: a language-model round costs far more computation than a surrogate step. The comparison models a setting where each design evaluation is the expensive part.
- The language model's brief lists, for each orbit, its layer, coordination number, size and neighbouring orbits; the surrogate uses the orbit, its layer and its surface coordination, but not the neighbour graph, and TPE only the choice of metal per orbit. We compare whole methods of solving the task, not search mechanisms with identical inputs.
- Language model: Claude (Opus 5.5), a fresh instance per run, without code or search. Metal labels were hidden, and in the confirmatory series permuted for every triple. Every brief, reply and feedback text is stored.
- Results on the truncated octahedron and the icosahedron are exploratory (two runs each). On the decahedron, a three-run pilot preceded the confirmatory series. The headroom gate, the pilot test of the combination and the confirmatory series with its replication were each fixed before the runs they govern; the series files were also hashed. All deviations are listed.
- Limitations: EMT is a model potential, not DFT; CHGNet is a second model, not experiment. Language-model runs are not bit-reproducible, but their transcripts and every evaluation are stored.
- All numbers on this page and in the technical report are rebuilt from the stored runs, and checked against both pages, with two commands.

[Technical report, protocols and transcripts](lab/research/blind-llm/) · [Research history](lab/research/blind-llm/history/) · [Run data and checksums](data/)
