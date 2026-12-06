# Step 2 — provenance

*Publication copy of the internal provenance log. The text is unchanged except for this note. Some entries refer to materials that are not included in this repository: background documents, the internal public kit, and the draft public case.*

Origin, claim, status and verification of every Step 2 result. Newest entries at the end.

**Dates and times are UTC** (snapshot names and `approved_utc` use UTC). The team works in America/Denver
(UTC−7): the whole selection, the freeze and the confirmatory runs took place on the local evening of
2026-12-04, which is 2026-12-05 in UTC. Two frozen or approved documents carry the local date and are not changed:
the status line of `protocol.md` ("approved by the team on 2026-12-04") and the decision text in
`freeze_approval.json`.

## P1 — Protocol (approved 2026-12-05, about 04:50 UTC)

- **Origin:** `protocol.md`, revision 3; revision 2 in `background/protocol_revision2.md`; background documents
  `background/literature_review.md`, `background/comparative_analysis.md`.
- **Status:** approved by the team on 2026-12-04, including the α check for V2 and the 12-function screening set.
  Rev. 3 replaced rev. 2 before any computation.

## C1 — Code (2026-12-05 UTC, before the first Step 2 run at 05:01 UTC)

- **Origin:** `src/natorb/qpso_no.py` (V1–V4, historical reference, add-ons E1–E3 with classical controls),
  `src/natorb/experiment.py` (run identities, worker), `experiments/step2/` (configuration, task lists, block runner,
  linkage check, selections, confirmatory analysis, freeze), `tests/`.
- **Implementation details fixed in the code before the first add-on run.** The protocol leaves them open.
  1. V2 and V3 use the NO-QPSO random block of Step 1. The basis-choice number is drawn and not used, so V2, V3 and
     V4 share common random numbers.
  2. E1: the move uses the basis chosen for it (adaptive rule), as a regular move would.
  3. E2: the move is always in the natural orbitals (quantum version) or always in the canonical axes (control),
     independent of the adaptive choice. The m orbitals are uniform without replacement.
  4. Precedence: the E2 decision first; E1 only if E2 does not fire. Only regular moves update the success statistics
     of the adaptive basis choice.
  5. E3: random halves by Fisher–Yates each iteration. The width is updated after a complete iteration. A tie in
     energy leaves it unchanged. The IQR fallback uses the population standard deviation.
  6. An add-on and its control draw the same random numbers (common random numbers within a pair). Without add-ons
     no extra random number is drawn.
  7. Add-on parameters and control parameters are selected per dimension, like α in Step 1.2.
- **Verification:**
  - `tests/test_natorb.py`: all passed. It checks a 60-run bit-for-bit link with Step 1, the basis modes, the E1
    radius distributions (KS tests, mean squared radius), the E2 move structure, the E3 update rule, common random
    numbers within pairs, budget and determinism.
  - `tests/test_step2_analysis.py`: all passed. It checks the one-sided exact test against brute force, the
    stratified Monte Carlo test against exact enumeration, the selection and gate rules, a synthetic confirmatory
    analysis, the design and the guards.

## R1 — Linkage tests (2026-12-05, about 05:01 UTC, block `linkage`, 528 runs)

- **Claim:** 528 of 528 runs are identical bit for bit with the Step 1 store (hits, evaluations, final f − f_opt):
  - V4 = Step 1 NO-QPSO;
  - the historical reference = Step 1 historical QPSO (training instances 6–10, 24 functions, d = 5 and 20);
  - IPOP-CMA-ES = Step 1.2 (instance 81).
- **Origin:** `results/step2/linkage.json` (`experiments/step2/linkage.py`).

## R2 — α check for V2 (2026-12-05, about 05:05 UTC, block `alpha-v2`, 1 200 runs)

- **Claim:** α_V2 = 0.9 at d = 5 and 0.75 at d = 20 (training instances, 24 functions, Step 1.2 rule). S1 is
  therefore added at d = 5.
- **Origin:** `results/step2/alpha_v2.json`; reproduced from the store by `selection.py alpha --check`.

## R3 — Add-on screening (2026-12-05, about 05:10 UTC, block `screening`, 1 080 new runs)

- **Claim:** selected settings: E1 p_e = 0.2 (d = 5) / 0.05 (d = 20); E2 p_f = 0.2 / 0.1; E3 ħ₀ = 1.0 / 1.0.
- **Origin:** `results/step2/screening.json`; `selection.py screening --check`.
- **Status:** exploratory selection on 12 functions × 5 training instances; no inference.

## R4 — Gate (2026-12-05, about 05:15 UTC, block `gate`, 1 440 runs on 141–155)

- **Claim:** E2 passes the gate. At d = 5: +2.68 pp, one-sided exact p = 0.0059, Holm over 3 × 2 = 0.035. At
  d = 20: +0.14 pp. E1 and E3 do not pass.
- **Origin:** `results/step2/gate.json`; `selection.py gate --check`.
- **Verification:** an independent recomputation from the identity fields in the store reproduced all six means and
  p-values. It used brute-force enumeration of the 4 096 sign vectors and its own Holm.
- **Status:** a selection decision, not a confirmatory result. Claims about E2 rest only on F4 and F5 on 111–125.

## R5 — Classical control of E2 (2026-12-05, about 05:17 UTC, block `controls`, 360 runs)

- **Claim:** E2-control (canonical axes) p_f = 0.2 (d = 5) / 0.3 (d = 20).
- **Origin:** `results/step2/controls.json`; `selection.py controls --check`.
- **Exploratory remark:** on the training data the control is at least as good as E2 at the selected settings
  (`results/step2/selection_report.md`, Section 7). F5 decides.

## F1 — Freeze (proposed 2026-12-05 05:23 UTC; approved 05:28 UTC)

- **Origin:** `experiments/step2/freeze.json`, identical to `freeze_proposed.json`. SHA-256
  `5b9535db6a58eb1758c4fd99a86f1e8cf4f67331740d8c1dd2171fe96a313b99`: 44 files and the computational identity.
- **Approval:** `freeze_approval.json`. The team approved this SHA-256 at 05:28 UTC (22:28 local time, 2026-12-04). Decision: confirmatory
  experiment on 111–125 with 6 120 runs; E1 and E3 closed; E2 kept with its classical control; no further research
  cycles.

## R6 — Confirmatory experiment and analysis (2026-12-05, 05:29–05:50 UTC)

- **Origin:**
  - block `confirmatory`: 6 120 runs on 111–125, three resumable parts, about 19 min of wall time;
  - final snapshot SHA-256 `8d0264e29bcf7308155b12a0e500be57dfdcd2b2d8bc24913b79b28e40657aea`;
  - frozen analysis `analyze.py` → `results/step2/confirmatory/analysis.json`, `confirmatory_report.md`;
  - summary `results/step2/results_report.md`;
  - descriptive figures and tables `experiments/step2_reporting/` (outside the frozen scope).
- **Claims:**
  - F1, all significant: V4 vs V2 +23.47 pp (d = 5, Holm p = 0.0029) and +16.35 pp (d = 20, p = 0.0035; +16.3 pp to one decimal); V3 vs V2
    +20.20 / +16.27 pp.
  - F2: final vs historical +27.95 / +19.31 pp.
  - F3: significant in groups 2, 3 and 4 in both dimensions (group 4 at d = 20 borderline, Holm p = 0.049).
  - F4 (E2 leave-one-out) not significant; F5 (E2 vs classical control) not significant. E2 is neither a
    confirmed improvement of NO-QPSO nor evidence for the quantum construction; it stays only in the extended
    configuration.
- **Verification:**
  - an independent recomputation from the identity fields of the store (exact sign-flip by dynamic programming, own
    Holm) reproduced all means, p-values and adjustments of F1, F2, F4, F5 and S1;
  - the F3 Monte Carlo p-values were checked against the exact distributions; all decisions are the same.
- **Status:** confirmatory. The conclusions concern the 24 BBOB functions, d = 5 and 20, budget 10⁴·d, instances
  111–125.

## P2 — Public kit and naming (2026-12-05, about 06:30 UTC)

- **Decision (team, 2026-12-04 local):**
  - no stage prefix in file names inside the stage directory;
  - no stage labels in public materials;
  - content-based titles instead.
- **Changes:**
  - `public_case_draft.md` renamed to `public_case.md`;
  - figure titles "NO-QPSO: Ablation Study" and "NO-QPSO: Runtime Distributions";
  - report titles "NO-QPSO: Experimental Results" and "NO-QPSO: Per-Function Scores";
  - public kit `public/`, built by `experiments/step2_reporting/build_public_kit.py`.
- **Not changed:** the frozen material — `protocol.md`, `experiments/step2/`, `results/step2/*.json` — and the
  archived output of the frozen analysis (`results/step2/confirmatory/confirmatory_report.md`). The public copy of
  that report differs only in its title.
- **Check:** `make_freeze.py --verify` → FREEZE IN PLACE. The builder refuses to finish if any stage label or
  internal path remains in the public kit.
