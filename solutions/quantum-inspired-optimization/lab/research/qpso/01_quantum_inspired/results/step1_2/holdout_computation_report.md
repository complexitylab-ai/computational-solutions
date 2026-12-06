# Step 1.2d — computation report (technical; no results)

Computations of the protocol after the approved freeze. This report contains only technical facts; it does not
contain or interpret scores (protocol: analysis in Step 1.2e with the frozen `analyze.py`).

## Freeze

- `freeze.json` SHA-256 `41e5a86569e74443e805f36334c185d08ca917d8944ffc979b9649f1f738da6a` (the approved proposal,
  byte for byte); approval in `experiments/step1_2/freeze_approval.json`, 2026-12-04 22:03:17 UTC.
- Checks before the first block (team requirement): store integrity ok; 30 240 runs, scientific digest
  `851d9cebde3ea4485f70b0cab73613463479bee63457d58c5240e3f3efbb481f` (as in the proposal); 0 runs on the holdout and
  historical instances; local files and computational identity equal to the proposal; `tune.py --check` reproduced
  the selection.
- `run_block.py` verified the freeze (files, scope, approval, computational identity) before every block.

## Blocks (2 processes, time limit 3 300 s per block)

| block | computed | already in the store | wall time | end | runs in store | snapshot | SHA-256 |
|---|---|---|---|---|---|---|---|
| B-holdout | 10 080 | 0 | 1 756 s | complete | 40 320 | `step1_B-holdout_20261204T223459Z.sqlite` | `5a3b511456a3720e3520874f2d2dfd27bb12cc78aaa2f1ff6a14791ad09468a2` |
| A-holdout (1) | 22 629 | 3 600 (series B, same α) | 3 300 s | time limit | 62 949 | `step1_A-holdout_20261204T233132Z.sqlite` | `f1f13fb0ad044c7ecdeef9260f67fa9275beeb9d173ad1cffe08e3e6727c5a9a` |
| A-holdout (2) | 4 011 | 26 229 | 1 673 s | complete | 66 960 | `step1_A-holdout_20261205T000309Z.sqlite` | `a8b25176fbfd7f1500c8b7ada3509122df3ecbd9787f621af6cedb1f66fab64b` |
| cma-holdout | 720 | 0 | 305 s | complete | 67 680 | `step1_cma-holdout_20261205T000909Z.sqlite` | `8f066c3fe396fc3a122cfc44521972b6fc5da69a5ea2fe881996cf973d5fc2ee` |
| B-historical (1) | 6 933 | 0 | — | environment restart | (74 613) | — | — |
| B-historical (2) | 3 147 | 6 933 | 1 179 s | complete | 77 760 | `step1_B-historical_20261205T005506Z.sqlite` | `77873505f4657dde36cc13b50563c3760b77385ccc686ea3e6fb1a60488a8cba` |
| cma-historical | 720 | 0 | 334 s | complete | 78 480 | `step1_cma-historical_20261205T010105Z.sqlite` | `1a0fc8a68dd289ec8eb85f846a47e3d7cb32a73f0f24ed477fd1b4bd3be7ae5d` |

**Interruption.** The cloud environment restarted during B-historical; the block process ended. After the restart the
store passed the integrity check and held 74 613 runs (6 933 of the block); `make_freeze.py --verify` reported the
freeze in place with the same computational identity. Re-running the block computed only the 3 147 missing runs.

## Final verification (all snapshots verified with `python -m complexitylab.snapshots verify`)

| check | result |
|---|---|
| SQLite integrity | ok |
| runs in the store / distinct run keys | 78 480 / 78 480 |
| completeness per block | tuning 30 240/30 240; B-holdout 10 080/10 080; A-holdout 30 240/30 240; cma-holdout 720/720; B-historical 10 080/10 080; cma-historical 720/720 |
| runs outside the protocol | 0 |
| runs by instance set | training 30 240; holdout 81–95 37 440; historical 1–5, 71–80 10 800 |
| training results unchanged | digest of the 30 240 tuning runs `851d9ceb…481f` (as frozen) |
| non-finite final errors | 0 |
| budget overruns | 0 |
| seeds different from the protocol | 0 |
| freeze after the computations | in place (files, scope, approval, computational identity) |
| deterministic replay | 36 of 36 randomly chosen holdout/historical runs (incl. B-historical after the restart and IPOP-CMA-ES) recomputed bitwise identical |
| scientific digest of the store | `ec109a0c99076afed97b3946e5ea8fc94d0dd0eaef578bd8272b295c2ca5f5b1` |

Final snapshot: `data/qpso/runs/snapshots/step1_cma-historical_20261205T010105Z.sqlite` (78 480 runs).
Check script (outside the frozen scope, no scores): `experiments/step1_2_checks/verify_computations.py` (`--replay` for the replay sample).
