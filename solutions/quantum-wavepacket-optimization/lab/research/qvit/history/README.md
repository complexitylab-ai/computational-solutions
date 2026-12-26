# Research history

[Back to QVIT-H9](../README.md)

How QVIT-H9 was reached, including the routes that did not work. Each step was recorded as a protocol amendment before it was computed ([`protocol.md`](../protocol.md)). Development used instances 6–30; only the held-out tests on 156–170 and 171–185 are confirmatory.

## The design track

| Step | Idea | Outcome |
|---|---|---|
| Stage 1 | Gaussian wave packet in imaginary time: potential only (K0) or with one of two kinetic terms (KI, KS) | K0 matches IPOP-CMA-ES on the 12 functions both solve; the isotropic mass (KI) diverges and the geometric mass (KS) freezes the packet in 20 dimensions |
| Stage 2 | K0 plus few-mode excitations | above NO-QPSO by 15–25 points, but short of IPOP-CMA-ES (+1.0 at d = 20, −0.9 at d = 5): no effective restarts on f17/f18, core twice as slow |
| Round B | BIPOP restarts | worse: the slow core plus half the budget on small restarts (group 4 −18.8 at d = 5) |
| Heller chirp | momentum of the packet's shape | core 3.6–3.8 times faster in 20 dimensions; fails on f23 |
| Decoherence | coherence of the centre's phase momentum controls the width | near IPOP-CMA-ES speed; f23 fixed |
| Median stagnation (H7) | classical restart rule | means +5.4 (d = 5) and +4.7 (d = 20); group 4 behind |
| Ensemble damping (H9) | coherence measured in a large ensemble self-averages | f18 collapse fixed; group 4 close to the limit — **frozen and tested** |

## Routes that did not work

- **Adaptive excitation share** (a second two-level system deciding how much budget goes to excitations): worse than a fixed 20%.
- **Energy-gap stopping** (kill a packet that is clearly worse than the best point): killed good packets on f23.
- **Slower decoherence** and **H10** (adding the momentum memory rate to the damping): worse.
- **Anharmonic leakage** (a Hermite-statistics measure of non-Gaussianity as a restart signal): did not separate stalled packets from working ones.
- **Born-rule mode selection** for excitations (in the preceding study that produced the excitation module): worse than the thermal basis choice alone.
- **Kinetic terms**: the isotropic mass diverges; the geometric mass cancels the projection's contraction in 20 dimensions.

## A parallel line: QVIT-R

QVIT-R rebuilds IPOP-CMA-ES itself from quantum steps: CMA-ES written as a damped Gaussian wave packet, with pycma 4.6 coefficients and without calling pycma. Without excitations it matched IPOP-CMA-ES on development instances (+0.88 and +0.87 points, before its coefficients were aligned exactly with pycma's defaults). With the same few-mode excitations, it was frozen and tested on held-out instances 156–170, two seeds per instance: **+6.56 points** at d = 5 [+4.29, +8.88] and **+5.92** at d = 20 [+4.80, +7.08]; every group met the −2 limit except group 4 at d = 20 (−2.03; IPOP-CMA-ES against itself with another seed gave −2.09 in that group).

QVIT-R and QVIT-H9 were tested on different instance blocks and are not ranked against each other. H9 is the main result because its core does not use the CMA-ES covariance update.

## Working reports

The original working reports, in Russian, kept as they were: [`reports_ru/`](reports_ru/).

| File | Content |
|---|---|
| `STAGE1.md`, `STAGE2.md` | stages 1 and 2 |
| `ROUND_B.md` | BIPOP round |
| `MANUAL_TRACK.md` | the manual track map (H7, H9 diagnostics) |
| `BLIND.md` | QVIT-R held-out test |
| `BLIND_H9.md`, `ABLATION_F21_F22.md` | H9 held-out test and Gallagher diagnostics, as first reported |
| `CASE_QVIT_H9.md` | working summary of the case (see the editorial corrections in [`provenance.md`](../provenance.md)) |
| `STATUS.md` | the working log with times and protocol checksums |

The source code of the intermediate cores and the development run databases are not part of this publication.
