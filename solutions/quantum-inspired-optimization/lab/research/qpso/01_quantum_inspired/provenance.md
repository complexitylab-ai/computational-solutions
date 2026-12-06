# Provenance of results — QPSO research

*Publication copy of the internal provenance log. The text is unchanged except for this note. Some entries refer to materials that are not included in this repository: exploratory experiments, the verification bundle, superseded data, and snapshots other than the final one.*

Every substantial result has one entry. Fields:

- **Origin**: Human (Mikhail Gorelkin), GPT, Claude, Gemini.
- **Contribution**: idea, algorithm, implementation, analysis, verification.
- **Claim**: the exact statement.
- **Status**:
  - *Hypothesis*: stated, not yet implemented;
  - *Implemented*: code exists;
  - *Tested*: run by the author on tuning/development data;
  - *Verified*: reproduced on held-out data or by an independent executor, from the same code version;
  - *Rejected*: tested with a negative outcome.
- **Verification**: method and result.
- **Location**: code, data, results.
- **Code version**: until Git is used, the SHA-256 manifest of the delivered archive (`MANIFEST.sha256`).

---

## P0 — Historical baseline (Step 0)

| field | value |
|---|---|
| Date | 2026-12-04 |
| Origin | Human: original script (Python implementation of QPSO, Sun, Feng, Xu 2004; mbest form of Sun, Xu, Feng 2004). Claude: refactoring, equivalence test, demo. GPT: independent verification and review. |
| Claim | The refactored `QPSO.py` reproduces the search dynamics of the original script bitwise: after every iteration x, pbest, f_pbest, mbest, gbest and f_gbest are identical (5 seeds × 2 configurations). |
| Status | **Verified** |
| Verification | `00_original/test_equivalence.py` passed in 3 environments: Claude (Linux, Python 3.13, NumPy 2.5.3), GPT (Linux, Python 3.13.5, NumPy 2.3.5), Human (Windows AMD64, Python 3.14.4, NumPy 2.5.5). A mutation check showed that the test detects a changed order of random draws, a rounding-only change and a different clipping formula. |
| Location | `lab/research/qpso/00_original/` |

## E1 — First quantum-motivated modifications (2026-12-02)

| field | value |
|---|---|
| Origin | Claude (ideas, implementation, analysis). |
| Claim | None of the following improves QPSO on Rastrigin 10-D: (a) imaginary-time evolution with V = f, realised by diffusion Monte Carlo with ħ annealing; (b) DMC branching added to QPSO; (c) isotropic exponential (1s-like) ψ instead of the product of 1-D Laplace distributions. Median final errors, unrotated / rotated: QPSO 4.5 / 9.5; DMC 18 / 21.5; QPSO + branching 11.9 / 14.4; isotropic ψ 45 / 44. On the development set, (d) a Feynman–Hibbs smoothed attractor and (e) re-preparation (restarts with a growing population) were not better either. |
| Status | **Rejected** (development data only; few runs; CEC-style functions; not repeated on BBOB). |
| Location | Code: `experiments/2026-12-02_first_ideas/` (`bench.py`, `hybrid.py`, `qopt.py`, `dev.py`). Data: `data/qpso/raw/2026-12-02_first_ideas/dev_d*.npy` holds only the last development run of each dimension; earlier development tables exist only in the chat record. |

## E2 — NO-QPSO v1 on a CEC-style suite (2026-12-02)

| field | value |
|---|---|
| Origin | Claude. |
| Claim | NO-QPSO v1 (adaptive choice of PCA/canonical basis, rank-weighted mbest, α annealed 1.0 → 0.5, N = 40) is better than the historical QPSO (N = 100, α = 0.75) on 9 shifted, mostly rotated functions, 25 runs, budget 10⁴·d. Holm over 54 tests: d = 10: 4 better / 5 no significant difference / 0 worse; d = 30: 3 / 5 / 1. Runs solved to 10⁻⁸: 36 → 97 (d = 10) and 32 → 86 (d = 30) of 225. Worse on Schwefel. |
| Status | **Tested** (separate problem instances for tuning and testing, but one instance per function and dimension). |
| Verification | GPT review found: the docstring claimed a weighted density matrix while the code is unweighted; the sign is shared per particle; overclaims (rotation invariance, "heavy tails"); QM is an analogy (PCA basis). |
| Location | `experiments/2026-12-02_first_ideas/qpso_no_v1.py` (version used), `compare.py`, `analyze.py`, `plot.py`; `results/2026-12-02_first_ideas/` |

## E3 — Checks requested by the review: sign per coordinate, weighted scatter (2026-12-02)

| field | value |
|---|---|
| Origin | GPT (critique), Claude (experiment). |
| Claim | Development set, runs solved: d = 10 — sign per coordinate raises QPSO from 19 to 31 and NO-QPSO from 59 to 71 (of 135); d = 30 — QPSO from 14 to 20, NO-QPSO from 36 to 37 (of 90). It worsens Schwefel for the variants with annealed α. A weighted scatter matrix gives no gain. |
| Status | **Tested** (development data only). |
| Location | `experiments/2026-12-02_first_ideas/devfix.py`, `qpso_no.py` (version with these options) |

## E4 — BBOB factorial ablation (2026-12-02)

| field | value |
|---|---|
| Origin | Claude. Design suggested by the GPT review (isolate each mechanism). |
| Claim | Factorial design: basis (3 levels) × sign × mbest × α schedule, plus the historical QPSO (N = 100) and IPOP-CMA-ES; BBOB, d = 5 and 20, 24 functions × 15 default instances, budget 10⁴·d. Effects on the score at budget (paired over 360 instances, Holm over 12 tests): adaptive vs canonical basis +24.6 pp (d = 5) and +15.3 pp (d = 20); sign per coordinate +2.5 and +5.2 pp; α annealing +4.1 and ≈ 0 pp at budget, but AUC −1.9 and −3.6 pp; rank-weighted mbest not significant. Best variant B2-coord-unif-ann: 72.3% / 45.4% of targets vs historical QPSO 42.6% / 26.2% and IPOP-CMA-ES 84.5% / 69.2%. |
| Status | **Tested**. The corrected configuration was chosen on the same 15 instances, so this is not an independent confirmation; Step 1 uses a new holdout (81–95). |
| Location | Code: `experiments/2026-12-02_bbob_ablation/`. Data: `data/qpso/raw/2026-12-02_bbob_ablation/`. Results: `results/2026-12-02_bbob_ablation/summary_bbob.txt`, `bbob_ecdf.png`. |

## I1 — Shared package `complexitylab` 0.1.0 (Step 1.1)

| field | value |
|---|---|
| Origin | Claude. |
| Claim | BBOB values computed through the C library are bit-exact with cocoex 2.8.4 (432 problems: d = 2, 5, 20; instances 1, 6, 10, 71, 81, 95). The training, holdout and historical instance sets are disjoint and give distinct functions. Measures and statistics are correct on inputs with known results. |
| Status | **Verified** (`lab/shared/tests/test_shared.py`). The Windows build of COCO is not tested yet. |

## I2 — Jump kernels (Step 1.1, revised in Step 1.1a)

| field | value |
|---|---|
| Origin | Choice of kernels: team (proposals by Claude, refinements by GPT). Momentum-representation kernel proposed by Claude. Use of the inverse survival function, tail-accuracy checks, checks near u = 1 and tabulation requested by GPT. Implementation: Claude. |
| Claim | Against 50-digit mpmath references for u from 1 − 2⁻⁵³ to 10⁻¹⁶ (Step 1.1a): relative error ≤ 2.5·10⁻¹⁵ for gauss, square and t3 (tabulated, quintic Hermite), ≤ 3.7·10⁻¹⁴ for airy (tabulated), ≤ 2.5·10⁻¹⁶ for logistic and cauchy (closed forms). For u > 0.999 every kernel except Laplace keeps relative error ≤ 5·10⁻¹⁶. The historical Laplace expression log(1./u) reaches 100% relative error at u = 1 − 2⁻⁵³, with absolute error 1.1·10⁻¹⁶. Continuity and monotonicity hold at every table / closed-form boundary. Every kernel has median J = ln 2. Exceedances of the 10⁻³ and 10⁻⁴ quantiles match (2·10⁶ samples). Signed jumps are symmetric, and the kernels draw no random numbers. Laplace is bitwise equal to NumPy's log(1./u) for 99.72% of u, otherwise within 1 ulp. Cost per sample: 8–60 ns; it was 400–570 ns for gauss, square and t3 in Step 1.1. |
| Status | **Verified** (`tests/test_kernels.py`). The KS p-values are identical for all kernels by construction (common random numbers and an exact inverse transform): KS confirms that each quantile function is the inverse of its CDF. The independent accuracy check is the mpmath comparison. |

## I3 — Fast historical QPSO vs Step 0 (Step 1.1)

| field | value |
|---|---|
| Origin | Claude (implementation and test). Three-level design by GPT. |
| Claim | Level I: the random stream is identical (6 seeds). Level II, lockstep over 540 iterations: mbest is always bitwise identical; in the 344 iterations where every log value agrees, the new state is bitwise identical; elsewhere \|Δx\| ≤ 8.9·10⁻¹⁶ with no changed pbest/gbest decision. Level III, 960 complete runs (24 functions × d = 5, 20 × 20 seeds): 778 identical final errors, no statistically significant difference detected for any function (Holm), mean score difference 0. Level III detects differences; it is not a formal equivalence test. Results unchanged after Step 1.1a. |
| Status | **Verified** (`tests/test_step0_equivalence.py`). |

## I4 — New NO-QPSO implementation vs the 2026-12-02 implementation (Step 1.1)

| field | value |
|---|---|
| Origin | Claude. |
| Claim | No statistically significant difference was detected between the implementations on the historical instances, budget 10⁴·d, one run per instance. Score difference new − previous, with 95% cluster bootstrap CI: d = 5: +1.2 pp [−1.7, +5.0], Wilcoxon p = 0.148; d = 20: −0.9 pp [−2.1, +0.1], p = 0.413. This is not an equivalence test: no margin was set. A formal equivalence check was deferred by the team, because the previous implementation is no longer used. |
| Status | **Tested** (`tests/test_noqpso_vs_previous.py`; d = 5 re-run after Step 1.1a with the same result). |

## I5 — Resumable experiment runner, lab computation standard (Step 1.1a)

| field | value |
|---|---|
| Origin | Human (requirement of resumable computation as a lab standard). GPT (run identity components, atomicity, idempotency, deterministic replay, snapshots with the backup API). Claude (design and implementation). |
| Claim | `complexitylab.runner` meets the standard. A block killed with SIGKILL leaves an intact database with only complete runs. Resuming completes it with a scientific digest identical to an uninterrupted run, both for a test workload and for real QPSO-family runs (killed after 16 of 56 runs). Re-execution adds nothing. A block stopped by its time limit resumes correctly. Snapshots are self-contained and their SHA-256 is correct. |
| Status | **Verified** (`lab/shared/tests/test_runner.py`, `tests/test_resume_qpso.py`). Independently re-run by GPT in a different environment (Python 3.13.5, NumPy 2.3.5, numba 0.65.1): all tests passed, the kill-and-resume test after 10 of 56 runs. |
| Note (Step 1.2a) | The run identity now hashes only the shared modules that can change computed results (benchmark access, target bookkeeping, result encoding) instead of the whole package, so that analysis code can change without invalidating stored runs. The pilot was recomputed under the new identity; its 672 results equal the previous ones bitwise. |
| Real use | Series-B tuning was stopped by its time limit after 20 099 of 23 520 runs and resumed in a second block without loss (Step 1.2b). |

## I6 — Statistics: exact sign-flip test (Step 1.1a)

| field | value |
|---|---|
| Origin | GPT (critique of the instance-level Wilcoxon test, definition of the statistic). Claude (exact meet-in-the-middle enumeration). |
| Claim | `signflip_exact` gives exactly the p-value of full enumeration (checked against brute force for 1–13 clusters) and enumerates 2²⁴ sign vectors instantly. Integer counts give exact arithmetic; floats use a relative tie tolerance of 10⁻¹². |
| Status | **Verified** (`lab/shared/tests/test_shared.py`). |

## I7 — Bookkeeping of qpso_family.run (Step 1.1a)

| field | value |
|---|---|
| Origin | GPT (found the defect). Claude (fix and test). |
| Claim | Targets reached during initialization are registered at the evaluation that reaches them (423 such targets checked against an independent computation). The budget is never exceeded. A run stops right after the last target. Identical seeds give bitwise identical runs, and the initial swarm does not depend on the kernel. |
| Status | **Verified** (`tests/test_qpso_family.py`). |

## P1 — Pilot (Step 1.1, repeated in Step 1.1a)

| field | value |
|---|---|
| Origin | Claude. |
| Claim | Repeated through the runner after the refinements: 672 runs on training instance 6 in 138 s on 2 processes; no NaN. The estimated cost of Step 1.2 under Amendment 1 is 75 360 runs, 8.3 CPU hours, about 4.1 hours on 2 processes (it was 10.7 hours before the faster kernels and the reduced plan). |
| Status | **Tested** (descriptive; no decision taken from it). |
| Location | `experiments/pilot/`; store `data/qpso/runs/step1.sqlite` (block "pilot"); report `results/pilot/pilot_report.md`. Superseded and not used in any analysis: the Step 1.1 pilot data (`data/qpso/raw/pilot/`, with Newton kernels and the bookkeeping before the fix) and the first Step 1.1a store (`data/qpso/runs/superseded/`, run identity v1). |

## V1 — Independent verification bundle (Step 1.1a)

| field | value |
|---|---|
| Origin | GPT (requirement and structure). Claude (bundle and report). |
| Claim | The bundle lets any lab agent run all tests offline in a compatible Linux x86_64 environment. It contains a vendored COCO 2.8.4 (source, license, build information, a prebuilt `libcoco.so`). |
| Status | **Verified**: all 8 test groups passed in GPT's independent environment (cocoex comparison skipped there; it passes in Claude's environment). Offline use assumes the Python dependencies are installed. |

## A1 — Step 1.2 analysis pipeline (Step 1.2a)

| field | value |
|---|---|
| Origin | Claude. Integer tuning criterion and lookup by run key requested by GPT. |
| Claim | `experiments/step1_2/` implements the protocol. `tune.py` applies the series-B selection rule (integer total of reached targets, then AUC, then the smallest α). `analyze.py` builds the Holm families with the exact sign-flip test and cluster bootstrap CIs, plus descriptive tables and figures. All results are looked up by run key. `run_block.py` refuses holdout and historical blocks without the approved freeze. |
| Status | **Verified** (`tests/test_step1_2_analysis.py`: tuning rule with ties, a family with known effects, counts/AUC, the holdout guard). Dry run of the whole pipeline on the training instances: `results/step1_2/training/` (in-sample, explicitly not results). |

## T1 — Series-B tuning on the training instances (Step 1.2b)

| field | value |
|---|---|
| Origin | Claude (computation); rule fixed by the protocol. |
| Claim | Tuned α for every (base, kernel, dimension): `results/step1_2/tuned_alpha.json` (23 520 training runs, 672 of them reused from the pilot). The selected α lies on the edge of the grid in 4 of 28 configurations: cauchy at 0.4 (historical d = 5 and 20, NO-QPSO d = 20) and square at 1.2 (historical d = 20). For these the optimum may lie outside the grid. |
| Status | **Tested** (training data); independently verified (V2). Superseded for series B by T2 (extended grid, Amendment 2). |
| Location | Store `data/qpso/runs/step1.sqlite`; snapshot `step1_tuning_20261204T205246Z.sqlite`. The report of this grid was replaced by the T2 report (the T2 table contains all its values). |

## V2 — Independent verification of Step 1.2a and 1.2b (grid of Amendment 1)

| field | value |
|---|---|
| Origin | GPT (independent check). |
| Claim | Recomputed directly from the delivered SQLite snapshot and code: 23 520 of 23 520 runs checked; integrity of the store; all run identities correct; 196 configurations × 120 runs complete; seeds as in the protocol; no budget overrun; no NaN or Inf; all 196 scores and AUC values reproduced; all 28 selected α follow the rule; the 672 pilot results bitwise identical; no run on the holdout 81–95; scientific digest `b14b1eef…60f5` and the 78 manifest checksums match. `tests/test_step1_2_analysis.py` passed (4 of 4) in GPT's environment with the vendored COCO library; the code hashes in the stored identities match the files. |
| Status | **Verified** — an independent check of the stored results and of the selection, not a re-execution of the 23 520 runs. |
| Findings | Four defects of the first freeze mechanism (→ F1) and the missing working store in the archive (→ R1). |

## A2 — Extension of the tuning grid (Amendment 2)

| field | value |
|---|---|
| Origin | Claude (proposal: equal additional budget for all kernels). Team (decision; GPT: last extension in Step 1). |
| Claim | α ∈ {0.3, 0.4, …, 1.2, 1.35} for all 7 kernels, both bases and dimensions; selection rule unchanged; no further extension in Step 1, an edge result is a limitation. Recorded in the protocol before the additional runs (Amendment 2 at 21:06 UTC; block started 21:07 UTC). Based on training data only. |
| Status | **Implemented**. |

## T2 — Series-B tuning on the extended grid (Step 1.2b)

| field | value |
|---|---|
| Origin | Claude (computation); rule fixed by the protocol. |
| Claim | 30 240 training runs (6 720 new, one block of 1 461 s, the 23 520 earlier runs reused by run key); scientific digest `851d9ceb…481f`. The selection changed in 3 of 28 configurations, all cauchy 0.4 → 0.3 (historical d = 5, historical d = 20, NO-QPSO d = 20). Square, historical d = 20 stays at 1.2 (0.254; 0.145 at 1.35), so its optimum lies inside the grid. Cauchy at 0.3 lies on the new edge in these 3 configurations — a limitation under Amendment 2, item 4: in NO-QPSO d = 20 the score still rises steeply towards smaller α (0.364 at 0.4, 0.433 at 0.3); in historical d = 5 it is nearly flat (0.423, 0.424). `tune.py --check` reproduces the selection from the store with the identity recorded in `tuned_alpha.json`. |
| Status | **Tested** (training data). |
| Location | `results/step1_2/tuned_alpha.json`, `results/step1_2/tuning_report.md`; snapshot `step1_tuning_20261204T213310Z.sqlite`; pipeline test with the new α: `results/step1_2/training/` (in-sample, not results). |

## F1 — Freeze mechanism v2 (Amendment 3, Step 1.2c)

| field | value |
|---|---|
| Origin | GPT (defects found, required properties, separate approval document). Claude (implementation and tests). |
| Claim | `complexitylab.freeze` (lab standard), `experiments/step1_2/freeze_guard.py`, `make_freeze.py`. (1) Approval accepts only the reviewed `freeze_proposed.json` with the approved SHA-256 and copies it byte for byte. (2) Verification checks the approval document, the approved SHA-256, the self-hash, the declared scope and the completeness of the manifest (no missing and no additional files). (3) The computational identity (code hashes incl. the COCO binary and source, environment) is frozen and compared before holdout blocks. (4) The analysis builds run keys from the recorded identity (freeze.json; tuned_alpha.json for the pipeline test), so it runs on another machine. The approval is recorded in `freeze_approval.json`, outside the scope, which removes the circular dependency with the protocol. The computational modules (and therefore all run keys) are unchanged. |
| Status | **Tested** (`shared/tests/test_freeze.py`: life cycle, changed/missing/additional files, the reviewer's forged freeze with and without an approval document, a narrowed scope, an edited freeze, another computational identity, a stale proposal; `tests/test_step1_2_analysis.py`: guard on the real tree, keys from the recorded identity on a simulated other machine). Independent verification pending. |

## R1 — Restoring the working store from a snapshot

| field | value |
|---|---|
| Origin | GPT (found that unpacking an archive does not update the working store). Claude (`complexitylab.snapshots`). |
| Claim | `python -m complexitylab.snapshots restore <snapshot> <store>` checks the SHA-256 and integrity of the snapshot, saves an existing store, refuses if that store holds runs the snapshot lacks (unless `--force`), copies through the SQLite backup API and confirms the same runs and scientific digest. Instructions in `README.md`. |
| Status | **Tested** (`shared/tests/test_freeze.py::test_snapshot_restore`, including a corrupted snapshot and a missing `.sha256`). |

## D1 — Holdout and historical computations (Step 1.2d)

| field | value |
|---|---|
| Origin | Claude (computation). Team: approval of the freeze (SHA-256 `41e5a865…da6a`) and of Amendment 3; authorization of Step 1.2d. |
| Claim | All runs of the protocol are in the store: 78 480 (training 30 240, holdout 81–95 37 440, historical 10 800), computed after the approved freeze, in blocks of at most 3 300 s with a verified snapshot after each block. One interruption (environment restart during B-historical) was resumed without loss. Integrity, completeness, budgets, seeds and finiteness checked; 36 of 36 sampled runs replayed bitwise identically; training runs unchanged; scientific digest `ec109a0c…f5b1`. |
| Status | **Tested** (technical verification by the author; no scientific result is claimed). Independent verification pending. |
| Location | `results/step1_2/holdout_computation_report.md`; final snapshot `step1_cma-historical_20261205T010105Z.sqlite`; `experiments/step1_2/freeze.json`, `freeze_approval.json`. |

## S1 — Confirmatory results of Step 1.2 (Step 1.2e)

| field | value |
|---|---|
| Origin | Team (protocol, Amendments 1–3). Claude (frozen analysis run once; report). |
| Claim | Holdout 81–95, frozen `analyze.py`: (1) series B — no tuned kernel differs significantly from tuned Laplace in any of 4 families (0 / 24, Holm within families; largest \|Δ\| 0.029, Holm p 0.082; all CIs within [−0.058, +0.096]); (2) series A — 33 / 72 significant, the direction reversing with α in the order of tail weight; (3) t3 (momentum representation) vs Laplace: 1 / 16 significant, \|Δ\| ≤ 0.048; (4) IPOP-CMA-ES 0.838 / 0.699 vs at most 0.678 / 0.448 for the QPSO family (descriptive). |
| Status | **Tested on the holdout** with the pre-registered frozen analysis. Independent reproduction of the analysis pending. |
| Location | `results/step1_2/step1_2e_report.md` (Part I); `results/step1_2/holdout/`, `results/step1_2/historical/`. |

## S2 — Exploratory observations and hypotheses H1–H4 (Step 1.2e; corrected 2026-12-05)

| field | value |
|---|---|
| Origin | Claude (analyses written after the confirmatory results were seen). Research direction "kernel shape × α × problem geometry", centred X6 and the design of X9b: GPT. |
| Claim | H1: the optimal α follows from matching the jump quantile u* ≈ 0.16 to Laplace (mean log error 0.068 vs 0.231; fitted in-sample on training curves; fails for Cauchy at the grid edge). H2: per-function kernel effects are reproduced on a second instance set (Spearman ρ 0.31–0.66; centred within functions 0.38–0.67; all bootstrap intervals over functions above 0); a cross-validated per-function choice of (kernel, α) gains +0.015 to +0.050 over tuned Laplace. X9b: in historical QPSO the per-function gain comes from the scale; in NO-QPSO choosing the shape adds +0.031 (d = 5) and +0.035 (d = 20) beyond a per-function scale on the common grid {0.5, 0.75, 1.0} — partly possibly a finer coverage of the effective scale. H3: Cauchy needs α ≤ 0.3. H4: the base architecture (0.17–0.25) outweighs the kernel (≤ 0.03 after tuning). X4: t3 is the jump law closest to Laplace (KS 0.027); within ±10 % only for u ∈ [0.0139, 0.7499] (73.6 %). |
| Status | **Hypothesis** (no study-wise error control; holdout already seen; to be tested prospectively on new instances: 96–110, 111–125, 126–140 proposed). |
| Location | `results/step1_2/step1_2e_report.md` (Part II); `experiments/step1_2_exploratory/explore.py`, `x9b_plan.json` (SHA-256 `cbe1a207…3fb7a`, fixed before X9b was written and run); `results/step1_2/exploratory/`. |

## C1 — Corrections to Step 1.2e after the independent review

| field | value |
|---|---|
| Origin | GPT (independent reproduction of all 96 confirmatory comparisons; found the errors). Claude (verification of the findings, corrections). |
| Claim | (1) X4: the first version examined only u ∈ [10⁻⁸, 0.5]; the ±10 % agreement of t3 and Laplace holds for u ∈ [0.0138719, 0.7499092] (73.6 %), not 98.6 %; KS distances added. (2) "t3 closest to Laplace in every family" → 11 of 16. (3) X6: p-values over dependent cells removed; bootstrap intervals over functions and centred correlations added. (4) X9: not a separation of shape and scale, not online adaptation; X9b added. (5) Wording: "no detected (statistically significant) advantage". The confirmatory numbers were reproduced exactly by GPT's independent implementation (bootstrap CIs to 1.1·10⁻¹⁶). |
| Status | **Implemented**; freeze, store and protocol unchanged (`make_freeze.py --verify`: in place; store digest `ec109a0c…f5b1`). |
| Location | `results/step1_2/step1_2e_report.md`, section Corrections; `experiments/step1_2_exploratory/explore.py`. |
