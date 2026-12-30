# STATUS — open-representation Pt headroom gate

Folder: `/home/claude/pt3`. Protocol: `GATE.md` (fixed before any search). Geometry: `pt3geo.py`. Runner: `pt3run.py` (resumable).

## Done
- Concepts on Ih, TO, Dh: `results/<shape>_concepts.json`. FIRE converged in all relaxations.
  Best feasible concept objective: Ih 0.825, Dh 0.863, TO none feasible (best 1.175).
- Analytic Pt floors: Ih 0.4854, Dh 0.5031, TO 0.5350.

## Gate result so far (2026-12-29 ~19:35 MST) — see gate_result.json
- Ih: strong A = TPE, median 0.555 vs reference 0.4855 (analytic floor reached): gap 0.070 >= 0.051 -> PASS; concepts best 0.825.
- TO: strong A = surrogate, median 0.773 vs best found 0.690: gap 0.083 >= 0.046 -> PASS; TPE 4/10 infeasible; concepts none feasible.
- Dh: surrogate median 0.700 vs best found 0.677 (reference runs pending): gap 0.024 < 0.050 -> not yet.
- The task verdict (>= 2 of 3 shapes) is already fixed: reference runs can only lower the reference and widen the gaps.
- FIRE converged in every relaxation so far.

## Running / to run (each seed writes `results/<shape>_<mode>_<B>_<seed>.json`; existing files are skipped)
Core 1: Ih sur, Ih tpe, TO sur, TO tpe (seeds 1–10, B = 50), then Ih ref, TO ref (seeds 101,102, B = 300)
Core 2: Dh sur, Dh tpe (seeds 1–10, B = 50), then Dh ref (seeds 101,102, B = 300)

## Resume after an interruption
```
cd /home/claude/pt3
for s in Ih TO; do for m in sur tpe; do python3 pt3run.py $s $m 1,2,3,4,5,6,7,8,9,10; done; done
for s in Ih TO; do python3 pt3run.py $s ref 101,102; done
python3 pt3run.py Dh sur 1,2,3,4,5,6,7,8,9,10; python3 pt3run.py Dh tpe 1,2,3,4,5,6,7,8,9,10; python3 pt3run.py Dh ref 101,102
python3 gate_eval.py      # applies the GATE.md rule to whatever is in results/
```
Software as in the CityLearn calibration plus asap3 3.13.11, ase 3.30.0, optuna 5.1.0.

## Quick approximate L-loop on TO (2026-12-29 evening; L = the session model itself, NOT blind)
- 4 rounds x 10 designs (40 calls), diagnostics per round: strain and every swap-channel dE. Log: results/lprobe_TO.jsonl, script lprobe.py.
- Best feasible after 30 calls: 0.622 (Pt 0.611, strain -1.49 %, min swap dE +0.054 eV): subsurface orbits 5, 8, 10 = Ni, 9 = Pt;
  deeper orbits 11-14 = Au; surface orbit 4 (100-face centres) = Ni; rest of surface Pt.
- Strong A on TO: median 0.773 at 50 calls (surrogate), 0.689 / 0.688 at 300 calls (TPE, 2 seeds), 0.774 at 150 calls (surrogate).
- Caveat: the L player was not blind (it had seen concepts and A's general behaviour, not A's best designs). Needs a blind pilot.
- Background reference runs (B=300 on Ih, Dh) were stopped with the session; Dh TPE B=50 also incomplete. Resume commands above.

## BLIND pilot, TO (L = fresh subagent, anonymized metals M0..M4, no tools, 5 rounds x 10)
- Files: pilot.py, spec_TO.txt, pilot_rounds/TO_r*.json (designs as returned by L) and TO_r*_results.txt (feedback sent), results/pilot_TO.jsonl.
- Best-so-far after 10/20/30/40/50 calls: 2.314 / 0.689 / 0.689 / 0.622 / 0.622.
- L found independently the same 0.622 design as the non-blind probe (M3=Ni at orbits 4,5,8,10; M2=Au deeper; M0 at orbit 9);
  it inferred from the dE feedback that the 'expanding' metal in the deeper layer stabilizes the subsurface.
- Strong A on TO at 50 calls: surrogate median 0.773, TPE median 0.782 (best seed 0.692); TPE at 300 calls 0.689 / 0.688.
## Next: BLIND pilot on Ih (same protocol), then summary.

## BLIND pilot, Ih (same protocol; subagent a3a4307a4cb647eff) — DONE
- Files: spec_Ih.txt, pilot_rounds/Ih_r1..r5.json and Ih_r*_results.txt, results/pilot_Ih.jsonl.
- Best-so-far after 10/20/30/40/50 calls: 0.825 / 0.731 / 0.605 / 0.488 / 0.4858. Analytic lower bound 0.4855.
- Best design (de-anonymized): orbits 0-3 Au (M2), orbits 4,5 and vertex 7 Cu (M1), orbit 6 Ni (M3), orbits 8-10 Pt.
  Pt fraction 0.485, strain -1.98 %, min swap dE +0.103 eV.
- L's route: (r1) every full-core design unstable -> (r2-r3) found that subsurface stability depends on the core's strain,
  an expanding Au core makes a Ni/Cu subsurface stable -> (r4) whole subsurface non-Pt -> (r5) tuned strain to -2 %.
- A on Ih at 50 calls: TPE per seed 0.526..0.721 (median 0.555, 0/10 <= 0.4858); surrogate median 0.615, 3/10 seeds reached 0.4855-0.4856.
- A references at 300 calls (TPE): 0.4987 and 0.4862 (run 2026-12-29).

## Pilot summary (n = 1 L run per shape; A = 10 seeds)
| shape | L blind @50 | A-sur @50 median (best) | A-TPE @50 median (best) | A-TPE @300 |
|---|---|---|---|---|
| TO | 0.622 (from 40) | 0.773 (0.690) | 0.782 (0.692) | 0.689 / 0.688 |
| Ih | 0.4858 | 0.615 (0.4855) | 0.555 (0.526) | 0.499 / 0.486 |
- TO: L beats all 20 A seeds at 50 calls and A at 300 calls. Ih: L ~ optimum; matched by 3/10 surrogate seeds; TPE needs ~300 calls.
- Not yet: symmetric A<->L arm, L->A arm, best-of-N, repeat L runs (variance), Dh, CHGNet check of winners.

## Night run 2026-12-29 (autonomous; in progress)
- New scripts: fusion.py (A<->L arm: per round 5 L + 5 surrogate-A designs, shared history), lseed.py (L->A arm: A starts from L's round-1 designs),
  chgcheck.py (CHGNet cross-check), rounds2/run.sh (one round of any run). L prompt: L_PROMPT.md; fusion specs spec_fusion_<shape>.txt.
- Round files and feedback: rounds2/<shape>_<tag>_r<N>.json / _results.txt. Logs: results/pilot_<shape>_b2.jsonl, results/fusion_<shape>_f1.jsonl.
- Runs: TO_b2 / Ih_b2 = 2nd blind L run; TO_f1 / Ih_f1 = A<->L run.
- Ih_b2 stopped after 20 evaluations: best 0.4858 already (bound 0.4855).
- L->A (Ih, 5 seeds): stuck at 0.783 (deep-core-only basin) for all seeds; TO (3 seeds): 0.775, 0.774, 0.779 at 50.
- Finished: TO_b2 (best 0.6216 at 40: deep 11-14 Au, Ni at 4,5,8,10), TO_f1 (0.6879), Ih_f1 (0.7833). See table at the end.
- CHGNet on Ih winner (Au core, Cu 4,5,7, Ni 6, Pt shell): strain -1.49 % (EMT -1.98 %), swap 9-5 dE = -0.185 eV (EMT +0.103) -> NOT stable under CHGNet.
- Dh_b1 (blind L, Dh): best-so-far 10/20/30/40/50 = 3.300 / 0.769 / 0.730 / 0.715 / 0.660. Best: Ni at 0,1,12,15,23,24,25; Cu in deep 2,3,6,7,10,13,19; rest Pt;
  Pt 0.645, strain -2.78 %, min dE +0.102. (Found in the last round by a 'long shot' design.)
- Dh A at 50 (finished tonight): TPE 10 seeds, 9/10 infeasible (best 0.770); surrogate 10 seeds median 0.701, best 0.677.
- CHGNet on TO winner (Ni 4,5,8,10; Au 11-14): strain -1.20 % (EMT -1.49 %); dE 6-10 +0.020 (EMT +0.054, below 0.05 threshold), 2-10 +0.084, 2-5 +0.085.
- A polishing after L (TO_b2 history + 20 surrogate calls): no improvement (0.6216).

## NIGHT SUMMARY TABLE (objective, lower is better; 50 evaluations unless noted)
| arm | TO | Ih (bound 0.4855) | Dh |
|---|---|---|---|
| blind L run 1 | 0.6216 | 0.4858 | 0.6603 |
| blind L run 2 | 0.6216 (same design) | 0.4858 (at 20) | 0.7394 |
| A-surrogate, median of 10 (best) | 0.773 (0.690) | 0.615 (0.4855) | 0.701 (0.677) |
| A-TPE, median of 10 (best) | 0.782 (0.692) | 0.555 (0.526) | infeasible 9/10 (0.770) |
| A-TPE at 300 calls (2 seeds) | 0.689 / 0.688 | 0.499 / 0.486 | - |
| A-surrogate at 150 calls (1 seed) | 0.774 | - | 0.767 |
| L->A (A starts from L's 10 round-1 designs) | 0.775 / 0.774 / 0.779 | 0.783 (5 seeds) | - |
| A<->L shared history, 5+5 per round | 0.6879 (1 run) | 0.7833 / 0.4857 (at 40) | - |
- Started: Dh_b2 (2nd blind L on Dh), Ih_f2 (2nd A<->L run on Ih). Dh surrogate reference B=150 seed 101 running (results/Dh_sur_150_101.json).
- Dh surrogate reference, 150 calls, seed 101: 0.767 (worse than the 50-call median 0.701: this seed stuck).
- Ih_f2 (2nd A<->L run) stopped after 40 evaluations at 0.4857 (bound 0.4855). Best-so-far 10/20/30/40: 0.784/0.750/0.495/0.4857.
  All gains came from L's designs; A's best in that run was 0.746. So: run 1 herded into A's basin (0.783), run 2 did not.
- Dh_b2: best-so-far 10/20/30/40/50 = 3.300 / 0.806 / 0.806 / 0.786 / 0.739 (Ni at 0,4,1,23 + Ni deep layer). Worse than Dh_b1 and than 9/10 A-surrogate seeds.

## Reading of the night (for discussion)
1. Blind L alone: clear win on TO (2/2 runs 0.6216 vs best of 20 A seeds 0.690 and A at 300 calls 0.688);
   on Ih 2/2 runs at the bound (A: 3/10 surrogate seeds also reach it, medians 0.615/0.555); on Dh mixed (0.660 / 0.739 vs A median 0.701).
2. L's edge is mechanistic: it infers from dE feedback that subsurface stability depends on the environment (expanding core, isolation)
   and then makes large structured jumps (whole orbits) that A's surrogate does not propose.
3. Coupling as implemented does NOT help: L->A start and the 5+5 shared-history A<->L are no better than L alone; in one Ih run L was
   herded into A's safe basin (0.783). In the other Ih run all progress came from L. A adds only fine strain polishing (<= 0.01).
4. EMT->CHGNet transfer: TO winner borderline (dE 6-10 +0.020 < 0.05), Ih winner fails (Cu at orbit 5, dE -0.19). EMT is a toy evaluator.
- v2a started (agent ad23e4f25ab197c45)

## Pilot v2 on Dh (started 2026-12-30 morning; protocol PROTOCOL_V2.md fixed before any v2 run)
- Code: fusion2.py (+ fusion2_fmt.py compact format; pilot.py now honours PILOT_COMPACT=1). Briefs: prompts/v2a.txt, prompts/v2b.txt.
- Logs: results/fusion2_Dh_<tag>.jsonl, contracts results/fusion2_Dh_<tag>_contract_r<N>.json; rounds in rounds3/.
- One round: python3 fusion2.py step <tag> rounds3/<tag>_r<N>.json [compact]  (round 1 already in the log via 'init').
- Agents: v2a = ad23e4f25ab197c45 (pair 1, from Dh_b1 r1, full format); v2b = a8d6baa1bf537aeb5 (pair 2, from Dh_b2 r1, full);
  Dh_b3 = a3798132a1291ae8c (pair 3 control, L alone, compact; PILOT_TAG=_b3 PILOT_COMPACT=1). v2c branch from Dh_b3 r1 (compact) - to start.
- Small difference noted: Dh_b1's control saw a wrong note "surface holds 182" with its round-1 results; v2a did not.
- Progress: v2a r3 done (best 0.7310 at 30; control Dh_b1 0.7302 at 30). v2b r2 done (0.8061 at 20; control 0.8061). Dh_b3 r1 done. v2c initialised from Dh_b3 r1.
- v2c agent = a3d3b884da89ed3ea (started from Dh_b3 r1, compact)
- Progress: v2a r4 done: best 0.6719 at 40 (A_r4_5; control Dh_b1 0.7147 at 40). v2b r3 done: 0.6098 at 30 (L; control Dh_b2 0.8056). Dh_b3 r2 done (no feasible yet).
- v2a FINISHED: best 0.6039 (L design tri_plus5_12_deepM4, round 5); control Dh_b1 0.6603 -> v2 better by 0.056. v2b r4: 0.5726 at 40 (A_r4_5). Dh_b3 r3: 0.5734 at 30 (L alone).
- v2b FINISHED: best 0.5713 (A_r5_6, A polishing L's region); control Dh_b2 0.7394 -> v2 better by 0.168. Dh_b3 r4 done (no improvement, best 0.5734).
- Dh_b3 (L alone, compact) FINISHED: 10/20/30/40/50 = 2.199/1.661/0.5734/0.5734/0.5436 (R5_P1_u1M0: M0 0.541, strain -1.86%). v2c in progress (0.5792 at 30). CHGNet v2a job killed by OOM (two CHGNet at once); v2b CHGNet running; rerun v2a after.
- v2c r4 done: best 0.5734 at 40 (control Dh_b3 0.5734 at 40). v2c agent hit an API parse error once; output was intact and used.
- v2c FINISHED: best 0.5734 (L, round 4); control Dh_b3 0.5436 -> v2 WORSE by 0.030 (control's gain came from its round-5 design, 10 L slots vs 3 in v2).

## PILOT v2 VERDICT (pre-registered rule in PROTOCOL_V2.md): NO-GO
| pair | control L alone (10/20/30/40/50) | v2 (10/20/30/40/50) | gain |
|---|---|---|---|
| 1 | 3.300/0.769/0.730/0.715/0.660 | 3.300/0.806/0.731/0.672/0.604 | +0.056 |
| 2 | 3.300/0.806/0.806/0.786/0.739 | 3.300/0.806/0.610/0.573/0.571 | +0.168 |
| 3 (compact) | 2.199/1.661/0.573/0.573/0.544 | 2.199/0.684/0.579/0.573/0.573 | -0.030 |
- Rule: no loss > 0.005 (FAILS in pair 3), >= 2 wins (OK, 2), mean gain >= 0.02 (OK, 0.065). => NO-GO.
- Not pre-registered, descriptive: v2 finals 0.604/0.571/0.573 (spread 0.033) vs L-alone 0.660/0.739/0.544 (spread 0.195);
  all three v2 runs beat every A-surrogate seed on Dh (best 0.677). Who found the best: v2a L (round 5), v2b A (round 5, polishing L's region), v2c L (round 4).
- Confound: pair 3 used compact feedback in both arms; the compact L-alone run was the strongest L-alone run so far.
- CHGNet check of Dh winners (strain; 3 weakest EMT pairs):
  v2b 0.5713: strain -1.44 % (EMT -1.74), dE 17-18 +0.124, 17-9 +0.129, 8-9 +0.076 -> PASSES.
  Dh_b3 0.5436: strain -1.51 % (EMT -1.86), dE 17-18 +0.115, 8-9 +0.056, 11-5 +0.110 -> PASSES (8-9 marginal).
  v2a 0.6039: strain -1.73 % (EMT -1.99), dE 17-12 +0.004, 8-5 -0.056, 22-15 +0.082 -> FAILS (Pd(M4)-rich deep core).
  (Only the 3 weakest EMT pairs were re-tested, not all pairs.)
- Repo assembly started: /home/claude/repo/fusion-nanoparticle-demo (lab/ = code+data, docs/, figures/; lab/make_tables.py recomputes all numbers). Full CHGNet chain running (chgfull.py v2b then b3).
- Correction: L-alone spread on Dh is 0.196 (0.1958), not 0.195.
- FULL CHGNet v2b (Dh pair 2 v2 winner, 0.5713): all 18 active pairs pass (min dE +0.074 eV, 28-25), strain -1.44 %. Structure: results/structure_Dh_v2b_chgnet.extxyz.
- FULL CHGNet b3 (Dh pair 3 control, 0.5436): all 20 active pairs pass (min +0.056 eV, 8-9), strain -1.51 %.
- Repo final draft packaged: /home/claude/repo/fusion-nanoparticle-demo.zip (README numbers verified by lab/verify_numbers.py).

## v3 confirmatory series (started 2026-12-30 ~11:10 MST) — see PROTOCOL_V3.md (frozen; sha256 in results/v3_prereg_sha256.txt)
- Code: fusion3.py (r1/init/step; arms L, F, R; per-triple label permutation; compact everywhere). Briefs: mk_v3.py -> prompts/v3_*.txt.
- Workflow per triple t: r1 agent -> rounds4/t<t>_r1.json -> `python3 fusion3.py r1 t rounds4/t<t>_r1.json` -> `python3 mk_v3.py branch t`
  -> `for a in L F R: python3 fusion3.py init t $a` -> 3 branch agents; each round: save reply to rounds4/t<t>_<arm>_r<N>.json,
  `python3 fusion3.py step t <arm> rounds4/t<t>_<arm>_r<N>.json`, send rounds4/t<t>_<arm>_r<N>_results.txt back to the same agent.
- Agents (id per run) logged below.
- v3 agents: rounds4/agents.json; driver: python3 v3_next.py <t> <arm> after each 'written'.
- r2,r3 done for all 15 runs (Wed Dec 30 11:26:32 MST 2026)
- v3 FINISHED (all 15 runs, 50 evals each). python3 v3_analyze.py -> results/v3_summary.json.
  Finals L/F/R: t1 0.6020/0.5975/0.5436 | t2 0.6156/0.5734/0.6086 | t3 0.5848/0.5734/0.6041 | t4 0.5848/0.5416/0.5436 | t5 0.5436/0.5848/0.6104
  H1 (F vs L): mean +0.012, 4/5, p 0.19 -> NO-GO.  H2 (F vs R): mean +0.008, 4/5 -> NO-GO.
  Medians L 0.5848, F 0.5734, R 0.6041; spread L 0.072, F 0.056, R 0.067. All 15 runs < 0.677 (best A seed).
  F: best design always from L's slots; A's designs feasible 34/80 (best within 0.0002-0.017 of L's best); random partner feasible 2/80.
  New best Dh design 0.5416 (t4F, by L). Same real designs recur across triples despite label permutation (0.5436 x3, 0.5848 x3, 0.5734 x2).
  CHGNet of best 3 A-surrogate seeds (strain + 3 weakest): all 3 FAIL (Asur8 all 3 pairs < 0; Asur1 22-15 +0.018; Asur9 8-9 -0.195).
  CHGNet of unique v3 winners running: chg_v3_chain.sh -> results/chgnet_Dh_v3*.json
- Note: branch agents used Read/Write for brief/results/reply files (protocol channel change vs v2, logged); all used 2 tool calls per round except t5F r4 (3).
- Dh long A references started (descriptive, how many evals A needs): sur-300 seed 301, TPE-500 seeds 201, 202 -> results/Dh_*_300_301.json, Dh_tpe_500_*.json
- v3b (t6-t10) pre-registered (PROTOCOL_V3.md addendum). r1 agents of t6-t10 use the file channel too (Read brief, Write reply).
- v3b FINISHED (t6-t10). Finals L/F/R: t6 0.5436/0.5738/0.5859 | t7 0.6082/0.5425/0.5932 | t8 0.5734/0.5725/0.5734 | t9 0.5980/0.5717/0.6170 | t10 0.5734/0.6104/0.5734
  v3b: H1 +0.005 (3/5) NO-GO; H2 +0.014 (4/5) NO-GO. Pooled t1-t10: H1 +0.0086, 7/10, sign p 0.17, Wilcoxon p 0.19, CI90 [-0.009, 0.027] NO-GO;
  H2 +0.0112, 8/10, sign p 0.055, Wilcoxon p 0.16, CI90 [-0.007, 0.028] NO-GO (mean < 0.02). Medians (10): L 0.5848, F 0.5734, R 0.5896.
- Long A refs on Dh: sur-300 0.7296; TPE-500 0.6582 and 0.6059.
- 13:44 env restart killed CHGNet v3b chain; restarted with skip-if-done guards (chg_v3b_chain.sh).
- CHGNet v3 complete (strain + 3 weakest pairs): run winners pass L 8/10, F 7/10, R 4/10; distinct designs 9/19; A seeds 0/3.
  0.5416 (t4F) passes with min dE +0.051. Fig5 = EMT objective vs CHGNet weakest dE.
- Repo updated: README (bottom line, v3 section, CHGNet v3, regimes), fig4 (10 triples), fig5, verify_numbers (v3 checks), docs/PROTOCOL_V3.md, INFORMATION.md.
- 15:45 Gemini review fixes applied: README (pilot vs v3 Dh spread, CHGNet pilot-table caveat, range 0.542-0.617, label map/permutation, v3 deviations, CHGNet wording 6/7 vs 3/12 and >=3-run designs), fig1 Dh (pilot) labels, fig4 title, fig5 label; verify_numbers extended.
