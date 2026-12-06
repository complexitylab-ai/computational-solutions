# Step 1 — Quantum-Inspired Optimization: Computational Value of Quantum Potentials and Representations

*Publication copy: directories containing exploratory experiments are not included in this repository.*

Which computational value do mathematical objects of quantum mechanics give to a classical optimizer? The QPSO
architecture of Step 0 is kept and only the jump distribution is replaced: ground states |ψ₀|² of several
potentials, the δ-well state in the momentum representation, and a classical control (Cauchy). The plan,
measures and statistics are fixed in [`protocol.md`](protocol.md) before the main experiments.

Status (2026-12-05): **Step 1.1 and Step 1.1a complete. Step 1.2 complete: analysis pipeline (1.2a), tuning (1.2b, Amendment 2), approved freeze (1.2c, Amendment 3), computations (1.2d) and scientific analysis (1.2e, `results/step1_2/step1_2e_report.md`).** The protocol and its Amendments 1–3 are in `protocol.md`.

## Layout

| path | content |
|---|---|
| `protocol.md` | approved protocol with dated amendments (the original text is kept; amendments replace the items they name) |
| `provenance.md` | origin, claim, status and verification of every result |
| `src/qiopt/kernels.py` | the seven jump kernels (inverse survival functions, median normalization, common random numbers) |
| `src/qiopt/qpso_family.py` | historical QPSO and NO-QPSO with any kernel (numba, official BBOB functions) |
| `src/qiopt/experiment.py` | run identities and workers for the resumable runner (QPSO family and IPOP-CMA-ES) |
| `tests/` | kernels; bookkeeping of the runs; equivalence with Step 0; link with the previous NO-QPSO implementation; kill-and-resume replay |
| `experiments/2026-12-02_first_ideas/` | archived code of the first experiments (DMC, Feynman–Hibbs, isotropic ψ, NO-QPSO v1), as it was run |
| `experiments/2026-12-02_bbob_ablation/` | archived code of the BBOB factorial ablation, as it was run |
| `experiments/pilot/` | pilot of Step 1.1 |
| `experiments/step1_2/` | Step 1.2: configuration, task lists, block runner with holdout guard, tuning, analysis, freeze (see below) |
| `results/` | summaries and figures (raw data in `ComplexityLab/data/qpso/raw/`, outside Git) |

The archived experiments read their data from the working directory; to re-run their analysis, copy the files
from `data/qpso/raw/<experiment>/` next to the scripts.

## Setup and checks

From `ComplexityLab/lab`:

```
pip install -e shared                                   # package complexitylab
python -m complexitylab.benchmarks.build_coco           # downloads coco-experiment 2.8.4 sdist, builds the C library (gcc)
python shared/tests/test_shared.py                      # BBOB bit-exact with cocoex, analysis functions
python shared/tests/test_runner.py                      # computation standard: kill, resume, replay, snapshots (POSIX)
cd research/qpso/01_quantum_inspired
python tests/test_kernels.py                            # kernels: accuracy (u up to 1 - 2^-53), boundaries, tails, CRN
python tests/test_qpso_family.py                        # bookkeeping: initial targets, budget, stopping, determinism
python tests/test_step0_equivalence.py                  # three-level link with 00_original/QPSO.py
python tests/test_noqpso_vs_previous.py 5               # new NO-QPSO vs the 2026-12-02 implementation
python tests/test_resume_qpso.py                        # kill-and-resume replay with real QPSO runs (POSIX)
python experiments/pilot/run_pilot.py                   # pilot through the runner (about 2.5 minutes on 2 cores)
python experiments/pilot/summarize_pilot.py             # results/pilot/pilot_report.md
python tests/test_step1_2_analysis.py                   # Step 1.2: tuning rule, statistics, freeze guard, recorded identity
```

## Restoring the working store from a snapshot

Archives deliver the run store as verified snapshots (`data/qpso/runs/snapshots/*.sqlite` with `.sha256`), not as the
working file `data/qpso/runs/step1.sqlite`. Unpacking an archive therefore does not update the working store. To make
it an exact copy of the latest snapshot, from `ComplexityLab/` (Windows paths work the same way):

```
python -m complexitylab.snapshots verify  data/qpso/runs/snapshots/<latest>.sqlite
python -m complexitylab.snapshots restore data/qpso/runs/snapshots/<latest>.sqlite data/qpso/runs/step1.sqlite
```

`restore` checks the SHA-256 and SQLite integrity of the snapshot, saves an existing working store as
`step1.before_restore_<time>.sqlite`, refuses if that store holds runs the snapshot lacks (`--force` overrides), copies
through the SQLite backup API and confirms the same number of runs and the same scientific digest.

## Step 1.2 workflow (`experiments/step1_2/`)

```
python run_block.py tuning                 # series-B tuning on the training instances 6-10 (resumable, blocks <= 1 h)
python tune.py                             # tuned_alpha.json, tuning_report.md (records the computational identity)
python tune.py --check                     # reproduce the selection from the store with the recorded identity
python make_freeze.py --propose            # freeze_proposed.json + its SHA-256, for the team's review
python make_freeze.py --approve <SHA-256> --by "<decision>"   # only after the team's approval
python make_freeze.py --verify             # is the approved freeze in place?
python run_block.py A-holdout | B-holdout | B-historical | cma-holdout | cma-historical   # refused without the freeze
python analyze.py holdout | historical     # primary / secondary analysis (keys from the frozen identity)
python analyze.py training                 # pipeline test only (in-sample)
```

Requirements: see `lab/requirements-lock.txt`. The COCO build is tested on Linux x86_64 with gcc; on Windows it
needs a C compiler (e.g. MinGW-w64) and has not been tested yet. Heavy computations run in the cloud environment.
