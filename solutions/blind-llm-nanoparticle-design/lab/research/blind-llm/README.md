# Blind LLM nanoparticle design — technical report

[Back to Blind LLM Nanoparticle Design](../../../README.md)

This report gives every table behind the case page, the protocols and the evidence. Notation: **L** is the language
model (a fresh Claude Opus 5.5 instance per run, metal labels hidden); **A** is an optimization algorithm, either the
bootstrap-ridge surrogate with simulated annealing (A-surrogate) or Optuna TPE (A-TPE). Shapes: truncated octahedron
**TO** (314 atoms, 15 orbits, 11 swap pairs), icosahedron **Ih** (309, 11, 6), decahedron **Dh** (318, 30, 27).
"L + A" denotes the protocols in which L and A share the budget: v1 (shared history), the pilot v2 and the
confirmatory series v3, whose arms are **L** (L alone), **F** (L with A-surrogate) and **R** (L with random designs
inside L's search region). The code files of these protocols keep their internal names (`fusion*.py`).

Status of the evidence: TO and Ih, two L runs each, exploratory; Dh, a three-run pilot (v2) and the confirmatory
series v3 (10 triples, pre-registered). Provenance and timeline: [`provenance.md`](provenance.md).

## Main results

Objective (lower is better) = Pt fraction + 2·|strain + 2 %| for feasible designs; infeasible designs score > 1.

| shape (orbits) | blind L alone | L + A (pilot: protocol v2; series v3: arm F) | A-surrogate, 10 seeds: median (best) | A-TPE, 10 seeds: median (best) | A with a larger budget | Pt floor* |
|---|---|---|---|---|---|---|
| TO (15) | **0.622, 0.622** (2 runs, same design) | not run | 0.773 (0.690) | 0.782 (0.692), 4/10 infeasible | TPE 300 calls: 0.689, 0.688; surrogate 150: 0.774 | 0.535 |
| Ih (11) | **0.4858, 0.4858** (2nd run stopped at 20 evaluations) | not run | 0.615 (0.4855) | 0.555 (0.526) | TPE 300 calls: 0.499, 0.486 | 0.4854 |
| Dh (30), pilot | 0.660, 0.739, **0.544** | **0.604, 0.571, 0.573** | 0.702 (0.677) | 9/10 infeasible (0.770) | surrogate 150: 0.767; surrogate 300: 0.730; TPE 500: 0.658, 0.606 | 0.503 |
| Dh (30), series v3, 10 triples | median 0.585 (0.544–0.616) | median **0.573** (0.542–0.610) | same as above | same as above | same as above | 0.503 |

\*Analytic lower bound on the Pt fraction from the surface rule alone; not known to be reachable under the stability rule.

Read per shape, not as one claim:

- **TO and Ih — blind L alone.** On TO both L runs found the same design (0.622). It is better than all 20 A seeds
  (best 0.690) and better than A after 300 evaluations (0.688). On Ih both L runs reached 0.4858 against the floor of
  0.4854. 3 of 10 surrogate seeds reach the same level; the A medians are 0.555 (TPE) and 0.615 (surrogate).
  Textbook core–shell designs without search: TO none feasible, Ih 0.825.
- **Dh — the larger, 30-orbit shape.** In the pilot, blind L alone looked unstable: 0.544 / 0.660 / 0.739 (the 0.739
  run is worse than 9 of 10 surrogate seeds), while all 3 runs of L + A (v2) were better than every A seed (best 0.677),
  with a spread of 0.033 against 0.196; the pre-registered test of v2 against L alone was NO-GO. In the confirmatory
  series v3 (same compact feedback in every arm, permuted labels, 10 triples) the spreads are similar: L alone
  0.544–0.616 (0.072), L + A 0.542–0.610 (0.069), and every one of the 30 runs is better than every A seed. The large
  pilot spread of L alone came from its runs with the full feedback format (pairs 1–2); the series does not separate
  format from other run-to-run differences.
  The two best Dh designs (0.544 from L alone, 0.571 from v2) pass a full CHGNet re-check of all their swap pairs.
- **What L did.** Without metal names, L inferred from the swap energies that a subsurface metal can be stabilised by
  its environment: an expanding deep core (the metal behind label M2) or isolation among Pt neighbours. It then made
  whole-layer structural jumps that the surrogate did not propose. Example winners (real metals):
  TO — Ni on the 6-atom surface orbit (CN 8) and in three of four subsurface orbits over an Au deep core, Pt elsewhere;
  Ih — Au deep core, Cu/Ni subsurface, Cu on the 12 vertices, Pt elsewhere;
  Dh 0.544 (L alone) — Au deep layer; Ni in 7 of 9 subsurface orbits (all except orbits 1 and 12); Ni on surface orbits 0
  and 21 (12 atoms); Pt fraction 0.541;
  Dh 0.571 (v2, found by A inside L's contract) — Au deep layer with Pd on orbit 19; Ni in 7 of 9 subsurface orbits
  (all except 5 and 12); Ni on surface orbits 0 and 21; Pt fraction 0.566.

![best so far](results/figures/fig1_best_so_far.png)

## Pre-registered pilot: L + A (v2) against L alone on Dh — NO-GO

Protocol [`protocol.md`](protocol.md#2-pilot-test-of-the-combination-protocol-v2), fixed before the first v2 run. Roles: L proposes structural hypotheses and gives A a
"contract" (orbit groups, allowed metals, Pt ceiling); A is the multi-channel surrogate refitted on all data, searching
only inside the contract, and it reports to L a two-track summary (best feasible / best low-Pt near misses) and
regression coefficients. Budget per round, L/A: 10/0, 6/4, 6/4, 5/5, 3/7. Each pair shares the same first round.

| pair | L alone | L + A v2 | gain of v2 |
|---|---|---|---|
| 1 | 0.660 | 0.604 | +0.056 |
| 2 | 0.739 | 0.571 | +0.168 |
| 3 (compact feedback in both arms) | 0.544 | 0.573 | −0.030 |

Rule: no loss larger than 0.005 (**fails**, pair 3), at least 2 wins of 3 (holds), mean gain ≥ 0.02 (holds, 0.065).
Verdict **NO-GO**. Diagnosis, recorded as a risk before the run: A's 7 designs in the last round improved the best
objective by 0, 0.0013 and 0;
in pair 3 the control L found its best design (0.544) with 10 slots in round 5, while v2 gave L only 3.
A's measurable contribution came in rounds 2–4 (first feasible design in pair 3 at 20 evaluations: 0.684 vs 1.661;
round-4 leaders in pairs 1 and 2). Pair 3 also changed the feedback format (compact) in both arms; the compact control
was the strongest L-alone run, so format and protocol effects are not separated.

![Dh spread](results/figures/fig2_dh_spread.png)

## Pre-registered confirmatory series v3 on Dh: L alone vs L + A vs L + random — NO-GO

Protocol [`protocol.md`](protocol.md#3-confirmatory-series-protocol-v3), fixed (and hashed) before the first run; the replication t6–t10 and the pooled rule were
added and hashed after the analysis of t1–t5 and before any t6–t10 run. What changed against the pilot: the same compact
feedback in every arm; metal labels M1–M4 permuted per triple; a third, blinded arm **R** that is identical to F (same
prompt, same summary, same wording) except that the 4 partner designs per round are random designs inside L's contract.
Each triple shares round 1; then L: 10 L designs per round; F and R: 6 L + 4 partner designs per round.

| triple | L alone | L + A (F) | L + random (R) |
|---|---|---|---|
| t1 | 0.602 | 0.598 | **0.544** |
| t2 | 0.616 | **0.573** | 0.609 |
| t3 | 0.585 | **0.573** | 0.604 |
| t4 | 0.585 | **0.542** | 0.544 |
| t5 | **0.544** | 0.585 | 0.610 |
| t6 | **0.544** | 0.574 | 0.586 |
| t7 | 0.608 | **0.543** | 0.593 |
| t8 | 0.573 | **0.573** | 0.573 |
| t9 | 0.598 | **0.572** | 0.617 |
| t10 | **0.573** | 0.610 | **0.573** |
| median of 10 | 0.585 | **0.573** | 0.590 |

(t8: F 0.5725 vs L and R 0.5734.)

| test | mean gain | F better in | sign test p | Wilcoxon p | 90 % bootstrap interval | rule | verdict |
|---|---|---|---|---|---|---|---|
| F vs L, t1–t5 | +0.012 | 4/5 | 0.19 | 0.16 | −0.012 … +0.035 | mean ≥ 0.02 and ≥ 4/5 | NO-GO |
| F vs R, t1–t5 | +0.008 | 4/5 | 0.19 | 0.31 | −0.020 … +0.030 | same | NO-GO |
| F vs L, t6–t10 | +0.005 | 3/5 | 0.50 | 0.50 | −0.022 … +0.034 | same | NO-GO |
| F vs R, t6–t10 | +0.014 | 4/5 | 0.19 | 0.16 | −0.011 … +0.039 | same | NO-GO |
| F vs L, pooled 10 | +0.009 | 7/10 | 0.17 | 0.19 | −0.009 … +0.027 | mean ≥ 0.02 and ≥ 8/10 | NO-GO |
| F vs R, pooled 10 | +0.011 | 8/10 | 0.055 | 0.16 | −0.007 … +0.028 | same | NO-GO |

What this shows:
- **L does the work.** All 30 runs reach 0.542–0.617; the best A-surrogate seed at 50 evaluations is 0.677, the
  surrogate at 300 evaluations 0.730, TPE at 500 evaluations 0.658 and 0.606. No A run reached the L median (≈0.58)
  even with 10× the budget; the better TPE-500 run beats 6 of the 30 L runs.
- **A's contribution is small and not established.** F is better than L in 7 of 10 triples by +0.009 on average; the
  interval includes 0. In F the best design came from L's own slots in 8 of 10 runs, from A in 2.
- **What A demonstrably does:** 77 of A's 160 designs were feasible, against 9 of 160 random designs in the same
  contracts. F used 34 L designs per run and matched L alone with 50.
- **Different triples converge to the same real designs** despite permuted labels: the designs at 0.5436, 0.5734 and
  0.5848 recur in 4, 6 and 3 of the 30 runs. The best design found anywhere is 0.5416 (t4, arm F, an L design).

![v3 series](results/figures/fig4_v3_series.png)

## Negative results

- **Naive coupling does not help.** A↔L with a shared history and 5 + 5 designs per round: TO 0.688 (L alone 0.622);
  Ih 0.783 in one run, where L followed A's safe, Pt-rich designs, and 0.4857 in the other, where all progress came
  from L (A's best 0.745).
- **L → A hand-off does not help.** A started from L's first 10 designs: TO 0.774 / 0.775 / 0.779, Ih 0.783 (5 seeds),
  i.e. no better than A alone, because L's early probes were all infeasible full cores.
- **EMT → CHGNet transfer is partial** (CHGNet model v0.3.0, threshold 0.05 eV). The two best Dh designs pass the
  full check (relaxed structures: `results/structure_Dh_*_chgnet.extxyz`, with the orbit index of every atom);
  the TO, Ih and Dh pair-1 winners fail on their weakest pairs. In this pilot table, CHGNet was run only on the best
  design of the L and v2 runs, not on pure-A runs (those are checked in the series-v3 table below):

| winner | strain EMT → CHGNet | swap pairs re-checked | result |
|---|---|---|---|
| TO, L (0.622) | −1.49 % → −1.20 % | 3 weakest | one pair +0.020 eV: fails, borderline |
| Ih, L (0.4858) | −1.98 % → −1.49 % | 3 weakest | two pairs −0.185 and −0.083 eV: fails (Cu subsurface) |
| Dh, v2 pair 1 (0.604) | −1.99 % → −1.73 % | 3 weakest | −0.056 and +0.004 eV: fails |
| Dh, v2 pair 2 (0.571) | −1.74 % → −1.44 % | all 18 active pairs | **all pass**, weakest +0.074 eV |
| Dh, L alone pair 3 (0.544) | −1.86 % → −1.51 % | all 20 active pairs | **all pass**, weakest +0.056 eV (marginal) |

![CHGNet](results/figures/fig3_chgnet_transfer.png)

**Transfer of the series-v3 winners and of the best A seeds** (CHGNet strain + the 3 weakest EMT pairs; the 0.5436 design
was checked on all 20 pairs). 19 distinct winning designs from the 30 runs, plus the best designs of the 3 best
A-surrogate seeds:

| origin | winners passing CHGNet |
|---|---|
| L alone, 10 runs | 8 / 10 |
| L + A (F), 10 runs | 7 / 10 |
| L + random (R), 10 runs | 4 / 10 |
| distinct v3 designs | 9 / 19 |
| best design of A-surrogate seeds (0.677, 0.692, 0.693) | 0 / 3 |

Every design found by 3 or more runs passes (6, 4 and 3 runs); the one found by 2 runs (0.610) fails; the best design found anywhere (0.5416)
passes with a margin of 0.001 eV. A pass here covers 3 pairs, not all active pairs.

![CHGNet v3](results/figures/fig5_chgnet_v3.png)

## Information parity

[`information.md`](information.md) states exactly what L and A see, the label maps (pilot: M0 = Pt, M1 = Cu, M2 = Au,
M3 = Ni, M4 = Pd, fixed; series v3: M0 = Pt, M1–M4 permuted per triple, see [`protocol.md`](protocol.md)), how
evaluations are counted and every orchestrator remark that L received. L had no code or search; in series v3 it could
read the file it was pointed to and write its reply. The orchestrator relayed the evaluator's text output verbatim.
`results/lprobe_TO.jsonl` is a non-blind probe by the orchestrator and is not used in any result.

## Deviations

- **Gate references.** The gate's reference was "A-surrogate, 300 evaluations, 2 seeds"; those runs were interrupted.
  The references used were TPE-300 (TO, Ih; 2 seeds) and surrogate-150 (TO, Dh; 1 seed). The gate passed on 2 of 3
  shapes (TO, Ih), see `results/gate_result.json`. Longer runs on Dh (surrogate 300, TPE 500) were added later as
  descriptive references.
- **Series v3.** (1) Brief, feedback and replies went through files (the agent could Read the named file and Write its
  reply, no code). (2) The round-1 designs of triples 2–5 were transcribed from the agents' replies by
  `src/r1_transcribe.py` (regular core / subsurface / deep-layer patterns); triple 1 verbatim; triples 6–10 written by
  the agents themselves. (3) In arm R the agent was told, as in arm F, that its partner is a statistical surrogate,
  while the partner's designs were random inside the search region (blinded control). (4) The replication t6–t10 and
  its pooled rule were added after the analysis of t1–t5 and before any t6–t10 run. (5) After the protocol and code
  were hashed (17:55 UTC) and before the first evaluation (17:58 UTC), the reader of L's replies was made more robust
  and the branch briefs got the file-channel wording; the label maps for t6–t10 were added with the replication. The
  files with the recorded hashes and every difference are in [`frozen/`](frozen/).
- **Pilot v2.** One orchestrator remark gave L a wrong surface count (182 instead of 172); it is listed in
  `information.md`. The pilot's pair 3 used the compact feedback format in both arms, pairs 1–2 the full format.

## Reproduce

From this folder:

```
python3 experiments/reproduce.py     # results/summary_tables.json, results/figures/, ../../../docs/*.png
python3 experiments/claims.py        # checks every number on both README pages against the recomputed tables
python3 frozen/check_frozen.py       # checks the series-v3 protocol and code against the hashes recorded when it was fixed
```

Re-running a search (not needed to rebuild the numbers): `python3 src/pt3run.py <TO|Ih|Dh> <sur|tpe> <seeds> [budget]`
for A; L rounds are evaluated with `src/pilot.py` (L alone), `src/fusion2.py` (v2) and `src/fusion3.py` (v3), see the
docstrings; CHGNet re-checks with `src/chgcheck.py` and `src/chgfull.py`.

```
src/           evaluator and geometry (pt3geo.py, pt3run.py), A-surrogate and A-TPE, gate (gate_eval.py),
               L rounds (pilot.py), protocols v1 / v2 / v3 (fusion.py, fusion2.py, fusion3.py, mk_v3.py, v3_*.py),
               L -> A hand-off (lseed.py), CHGNet re-checks (chgcheck.py, chgfull.py, chg_*.sh)
experiments/   reproduce.py, claims.py
results/       raw logs (*.jsonl per evaluation, *.json per A run), CHGNet results, relaxed structures (*.extxyz,
               with the orbit index of every atom), summary_tables.json, figures/
transcripts/   what L was given (spec_*.txt, prompts/, L_PROMPT.md) and, per round, its reply (*.json; full replies with
               reasoning in rounds4/) and the feedback it received (*_results.txt): pilot_rounds/ (TO, Ih),
               rounds2/ (repeats, v1), rounds3/ (Dh pilot), rounds4/ (series v3)
frozen/        the series-v3 protocol and code with their recorded SHA-256, diffs to the published versions
history/       how the study developed; reports_ru/STATUS.md is the original working log (Russian)
```

Versions: see [`../../requirements-lock.txt`](../../requirements-lock.txt) (Python 3.13, ase 3.30, asap3 3.13.11,
optuna 5.1, scikit-learn 1.9.1, chgnet 0.4.2 with model v0.3.0).

**Not done.** Tests of the combination on TO and Ih (there L alone reached the floor or the same design twice); DFT checks.
