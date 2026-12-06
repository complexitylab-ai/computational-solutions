# complexitylab — shared computational infrastructure

| module | content |
|---|---|
| `benchmarks.bbob` | official BBOB functions through the COCO C library, callable from numba (`feval`); verified bit-exact with cocoex |
| `benchmarks.build_coco` | builds the COCO library from the coco-experiment sdist (Linux/gcc tested) |
| `analysis` | target-based measures (score, AUC, ECDF); paired statistics (exact sign-flip test over clusters, Wilcoxon, cluster bootstrap CI, Holm) |
| `plotting` | ECDF plots with a fixed, validated categorical palette |
| `runner` | resumable, content-addressed experiment runner (the lab computation standard below) |
| `snapshots` | verify a store snapshot; restore the working store from it (`python -m complexitylab.snapshots`) |
| `freeze` | research freeze: complete manifest, computational identity, approval of the reviewed proposal, guard |

Install: `pip install -e shared`, then `python -m complexitylab.benchmarks.build_coco`.
Tests: `python tests/test_shared.py`, `python tests/test_runner.py`, `python tests/test_freeze.py`.

## Computation standard of Complexity Lab (adopted 2026-12-04)

Every computational experiment of the lab that runs longer than a few minutes is executed through
`complexitylab.runner`:

1. **Run identity.** A run is identified by the SHA-256 of a canonical JSON object containing:
   - the algorithm and its parameters;
   - the problem and instance;
   - the budget and stopping rule;
   - the random seed;
   - the hashes of the algorithm sources, of the shared package and of the benchmark library;
   - the computational environment (Python and package versions, platform, C library).

   Study and block labels are metadata, not identity. An identical configuration requested twice is computed once.
   Results obtained with different code or environments are never mixed.
2. **Atomic persistence.** A finished run is stored in one SQLite transaction, completely or not at all.
3. **Checkpointing.** Re-executing a block continues from the first unfinished run.
4. **Idempotency.** Re-executing never creates duplicates.
5. **Deterministic replay.** Every run is seeded by its identity, so an interrupted and resumed computation gives
   bitwise the same scientific results as an uninterrupted one. They are compared with `scientific_digest()`;
   timings and timestamps are kept separately and excluded.
6. **Portable snapshots.** After every block a self-contained copy of the store is made with the SQLite backup API
   (never by copying an open file), with a `.sha256` file, and handed over to the lab's local storage
   (`ComplexityLab/data/`).
7. **Blocks** last at most about one hour, so an interruption costs little and progress is saved regularly.
8. **Restore.** A working store is rebuilt from a snapshot only with `complexitylab.snapshots restore` (verified
   SHA-256 and integrity, backup API, same digest afterwards; an existing store is saved first).
9. **Freeze** (added 2026-12-04, Step 1.2c). Before confirmatory (holdout) computations, the state that defines
   the computations and their analysis is frozen with `complexitylab.freeze`: a complete manifest of a declared
   scope, the computational identity of the run keys, a self-hash; the team approves the SHA-256 of the reviewed
   proposal, and the approval is recorded in a separate document outside the scope. Confirmatory blocks are refused
   unless the approved freeze is in place; analyses build run keys from the frozen identity, so they can be repeated
   on another machine.

`tests/test_runner.py` checks the standard by killing a block with SIGKILL, resuming it and comparing digests.
`research/qpso/01_quantum_inspired/tests/test_resume_qpso.py` does the same with real optimizer runs.
