# QVIT — provenance

[Back to QVIT-H9](README.md)

Origin and timeline of every result, from the working log (`history/reports_ru/STATUS.md`) and the timestamps stored in the run databases. All times are UTC. Protocol checksums are SHA-256 of the protocol file at the time of the amendment.

## Status of the experiments

| Experiment | Instances | Status |
|---|---|---|
| Stages 1–2, round B, manual track (Amendments 1–11), stage R (12–14) | 6–30 | development: design decisions; not published as evidence |
| QVIT-R held-out test (Amendment 15) | 156–170 | confirmatory for QVIT-R; summarized in [`history/`](history/) |
| **QVIT-H9 held-out test (Amendment 16)** | **171–185** | **confirmatory; the result of this case** |
| Gallagher diagnostics (Amendment 17) | 11–30 | exploratory |

## Timeline

| Time (2026-12-25 unless noted) | Event | Protocol SHA-256 |
|---|---|---|
| 19:02:18 | Protocol fixed before stage 1 | f348a9c6… |
| — | Stage 1: K0 passes (100% / 100%); KI (49 / 17) and KS (100 / 28.5) fail. Stage 2 (K0): goal not reached (+1.01 at d = 20, −0.85 at d = 5) | |
| 20:24:32 | Amendment 1 (round B). Round B fails parity at d = 5 (group 4 −18.8) | 1f5fab13… |
| 20:49:45 | Amendment 2 (Heller packet). F1 passes (speed-up 3.6–3.8 at d = 20); F2 fails on f23 | e6f469f0… |
| 20:57:39 | Amendment 3 (decoherence) | 56b8ea07… |
| 20:58:23 | Amendment 4 (no energy-gap stop) | 4d47b970… |
| 21:01:08 | Amendment 5 (larger instance sets) | 965c8cf0… |
| 21:05:35 | Amendment 6 (adaptive excitation share); fails, withdrawn | 8e143219… |
| 21:08:49 | Amendment 7 (median stagnation, H7); F3 fails only on f19 | ec0f3c2a… |
| 21:32:27 | Amendment 9 (ensemble damping, H9); G4 −2.29 / −2.94 | e492b021… |
| 21:34:36 | Amendment 10 (H10); worse, withdrawn by Amendment 11 | 977753ad… |
| 22:08:54 | Amendment 12 (stage R) | 9223154e… |
| 22:19:15 | Amendment 14 (pycma coefficients) | cc6d589f… |
| 22:31:30 | Amendment 15: QVIT-R frozen; held-out test 156–170 | faa1ba47… |
| 23:53:33 | Amendment 16: **QVIT-H9 frozen** (`FREEZE_H9.txt` written) | 032f45a3… |
| 23:53:37 – 00:29:56 (26 Dec) | Held-out runs of H9 and IPOP-CMA-ES, 2,880 runs (`blind9.sqlite`) | |
| 23:53:54 | `blind9_analyze.py` written, while the runs were in progress and before any result was read; it implements the rules of Amendments 15–16 and is not in the freeze manifest | |
| 00:48:05 (26 Dec) | Amendment 17 appended to the protocol (file modification time) | |
| 00:48:07 – 00:53:15 (26 Dec) | Gallagher diagnostic runs, 480 runs (`abl.sqlite`) | |

Amendments 8, 11 and 13 record decisions without new code and carry no separate checksum in the log.

## Notes on the record

- **Amendment 17 timestamp.** The heading of Amendment 17 in the original protocol reads `2026-12-26T00:55Z`. That time was typed by hand and is wrong. The protocol file was saved at 00:48:05, two seconds before the first diagnostic run finished (00:48:07); the last diagnostic run finished at 00:53:15. The amendment therefore preceded the runs it governs. The original file is kept unchanged; this note is the correction.
- **Analysis scripts.** `blind9_analyze.py` and `abl_analyze.py` are outside the freeze manifests. The published numbers are rebuilt by `experiments/reproduce.py`, written for publication, which reproduces the original analyses exactly (same statistics, same resampling seeds) and checks them against the quoted values.
- **Freeze manifest paths.** `FREEZE_H9.txt` lists paths of the original working folder, including an absolute path to `qiopt/experiment.py` of the first case. `reproduce.py` matches the files by name; all six checksums agree with the published files.
- **Instance seeds.** The two runs per instance use the repository seed and seed + 1. Because the repository seed increases by one from instance to instance, the second run of instance *i* shares its seed with the first run of instance *i* + 1. This was noticed in review after the test; it is stated with the results.
- **Stale description in the H9 source.** The docstring of `qcore_h9.py` (lines 8–11) still describes the adaptive excitation share of Amendment 6 (share = 0.45·p<sub>ex</sub>, from 0.045 to 0.405), inherited from the H6–H7 line. Amendment 7 withdrew that mechanism, and the code uses the fixed share `SHARE = 0.2` of `qcore.py`; the two-level population p<sub>ex</sub> is still computed each generation but not used. Line 5 of the same docstring states the fixed share correctly. The file is frozen and is not edited; the stored runs record `"share": 0.2` in their identities and a mean share of 0.2 in their metadata.
- **Development reuse of IPOP-CMA-ES runs.** During development, IPOP-CMA-ES runs were taken from the same databases across filters; in the held-out tests both algorithms were run fresh on the new instances.

## Editorial corrections before publication

Statements in the working report (`history/reports_ru/CASE_QVIT_H9.md`) that were changed after review:

| Working report | Published wording | Reason |
|---|---|---|
| "No CMA-ES update formula is used in the core (no evolution path, rank-one, rank-μ, CSA)" | "The core does not use the standard CMA-ES covariance update … width control … plays the same role as CSA" | the coherence of the phase momentum is functionally CSA |
| "The gain on f21 comes from the core" | "Diagnostics point to the wave-packet core; the intervals include zero" | component intervals on f21 include zero |
| "With 10 group tests the chance of a false alarm is about 40%" | removed | the independence it assumes was not established |
| — | seed overlap between adjacent instances stated | review finding |
| Amendment 17 dated 00:55 | 00:48 | see the first note above |
| Technical page, first draft: "imaginary-time evolution with H = kinetic term + *f*" | "potential-driven imaginary-time evolution e<sup>−τf</sup>; no kinetic step (core K0)" | H9 has no kinetic step; the kinetic variants were rejected in stage 1 |
| "Imaginary-time evolution", "Heller wave-packet dynamics", "Decoherence and collapse" | "Potential-driven imaginary-time evolution", "Heller-inspired wave-packet dynamics", "Decoherence-inspired width control" | the names state the quantum source of each mechanism without claiming more than the code does |
| Working diagnostics report: without the excitations, f21 runs at d = 20 "coincide bit for bit with V0" | the number of targets reached is the same in all 20 instances; the evaluation counts differ in all 20 | review finding; bit-for-bit identity holds only for the variant without the median-stagnation restart (all 80 runs) |
| — | post hoc diagnostic: mean difference over the 22 functions other than f3 and f4 (−0.76 and +0.19 points) | review finding; reported as post hoc, not as a protocol criterion |
| Reproduction check: a list of expected numbers inside the script; source hashes checked for QVIT runs only | each quantitative claim of the README pages checked as an exact sentence or table row rebuilt from the data (`experiments/claims.py`); source and shared-module hashes checked for all runs, IPOP-CMA-ES included | review finding: a list of numbers would not catch values swapped between algorithms |

The working reports and the original protocol in [`history/reports_ru/`](history/reports_ru/) and [`protocol.original.ru.md`](protocol.original.ru.md) are kept as they were.
