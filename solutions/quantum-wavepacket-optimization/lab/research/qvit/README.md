# QVIT-H9

[Back to Quantum Wave-Packet Optimization](../../../README.md)

QVIT stands for *quantum variational imaginary time*: the family of optimizers developed in this study. **QVIT-H9** is the version frozen and evaluated on held-out instances 171–185. It uses only function values: no derivatives and no prior knowledge of the function class.

## Design

Each generation samples λ points from the packet |ψ|² = N(μ, Σ), evaluates them, and updates the packet.

| Quantum construct | Implementation in H9 | Role in the search |
|---|---|---|
| **Potential-driven imaginary-time evolution** e<sup>−τf</sup>, projected onto Gaussians by **McLachlan's variational principle** | the projection is a natural-gradient step on (μ, Σ); there is no kinetic step (core K0 — the kinetic variants were rejected in stage 1, see [`history/`](history/)) | moves the centre and the covariance |
| **Boltzmann populations** e<sup>−βE</sup>, E = *f* | weights w<sub>i</sub> ∝ e<sup>−β f<sub>i</sub></sup>; β is set each generation so that the effective sample size is 0.3λ | averages the sample; invariant to shifts and positive scaling of *f* |
| **Heller-inspired wave-packet dynamics**: the chirp of a thawed Gaussian, i.e. the conjugate momentum of the width matrix | damped momentum of the whitened logarithmic change of Σ, critical damping g = min(1, 2√c), carried by its trace-free part | inertia of the packet's shape (`qcore_h.py`) |
| **Decoherence-inspired width control** | phase momentum p of the centre accumulates whitened steps; coherence κ = ‖p‖²/d − 1 widens (κ > 0) or collapses (κ < 0) the packet; the step is divided by an ensemble damping D = 1 + 2·max(0, √(N<sub>eff</sub>/d) − 1) | controls the packet's width (`qcore_h2.py`, `qcore_h9.py`) |
| **Few-mode excitations**: a mixed state of δ-well ground states | from the best point so far, steps ±a·ln(1/u) along 1, 2 or 3 modes (probabilities 0.60 / 0.28 / 0.12), a log-uniform between the packet's width along the mode and 5 | escapes from local basins; 20% of evaluations |
| **Two-level thermal density matrix** | chooses coordinate axes or principal directions of Σ from recent success rates of each basis (β = 2 ln 9) | adapts to separable and rotated functions |
| Restarts (classical, as in IPOP) | stop on width < 2·10⁻¹¹, condition number > 10¹⁴, flat values, no improvement, or median stagnation; restart with twice the population | global search |

**Relation to CMA-ES.** The core does not use the standard CMA-ES covariance update: no evolution path for the covariance, no rank-one update, no log-rank weights, no active update. Width control through the coherence of the phase momentum is derived in quantum terms, but it plays the same role as cumulative step-size adaptation (CSA), and the ensemble damping D plays the role of the CSA damping term. Restarts follow IPOP. Boltzmann weights are invariant to shifts and positive scaling of *f*, but not to arbitrary monotone transformations, unlike rank weights.

## Held-out comparison

The BBOB interface and IPOP-CMA-ES implementation are those of [the first case](../../../../quantum-inspired-optimization/lab/): COCO 2.8.4, pycma 4.6.0, popsize 4 + ⌊3 ln d⌋ doubled at each restart, initial point uniform on [−4, 4]<sup>d</sup>, σ<sub>0</sub> = 2. Each run had at most 10,000 × *d* evaluations. The 51 error thresholds run from 10² to 10⁻⁸ in steps of 0.2 on the base-10 log scale.

| QVIT-H9 minus IPOP-CMA-ES | 5 dimensions | 20 dimensions |
|---|---:|---:|
| Mean difference, percentage points | +4.62 | +6.41 |
| Paired 95% bootstrap interval | +3.44 to +5.82 | +5.56 to +7.22 |
| Required mean gain (pre-set) | > 0 | ≥ 2 |
| Worst group difference | −2.43 | −3.03 |
| Required minimum in every group (pre-set) | ≥ −2 | ≥ −2 |

The mean gains met the targets. The group criterion failed in both dimensions on f15–f19 (multimodal, adequate global structure). The interval for that group was −4.73 to −0.29 points in 5 dimensions and −7.36 to +1.23 points in 20 dimensions. The full table, by group and by function, is in [`results/blind_h9.md`](results/blind_h9.md).

**Statistics.** We averaged the two runs per instance, then the functions, and resampled the 15 instances (10,000 paired resamples). The intervals describe variation across instances for this fixed set of functions. Under the seed schedule of the first case, the second run of instance *i* uses the same seed as the first run of instance *i* + 1. The problems differ, but the bootstrap does not model this possible dependence. Group and per-function results are reported descriptively.

**Evaluation cost.** QVIT-H9 overtakes IPOP-CMA-ES after 9,998 evaluations in 5 dimensions and 89,504 in 20 dimensions (20% and 45% of the budget) and stays ahead to the end; before that, IPOP-CMA-ES leads. The mean area under the target-coverage curve on a logarithmic budget scale is therefore lower for H9 (0.341 vs 0.356 in 5 dimensions, 0.236 vs 0.268 in 20). On f1, f10 and f12, H9 needed 1.27–2.92 times as many evaluations at the median to reach an error of 10⁻⁸.

## Post hoc diagnostic: the other 22 functions

Not specified in the protocol; added after review. Leaving out Rastrigin (f3) and Büche–Rastrigin (f4), the mean difference over the remaining 22 functions was −0.76 percentage points in 5 dimensions (95% interval −1.94 to +0.53) and +0.19 in 20 dimensions (−0.93 to +1.18). Both intervals include zero. This comparison does not establish equivalence. The averages mask differences across functions. H9 trails on the f15–f19 group and leads on f21.

## What the Gallagher diagnostics suggest

After the held-out test we changed one mechanism at a time on development instances 11–30, with one run per instance (Amendment 17, exploratory). The 480 runs cover f21 and f22, two dimensions, the full algorithm, four variants and IPOP-CMA-ES. Full table: [`results/ablation_f21_f22.md`](results/ablation_f21_f22.md).

![In 20 dimensions on f21, replacing Boltzmann weights and removing the Heller chirp each lower the score by about 13 points, with intervals that include zero. On f22 in 5 dimensions, removing the few-mode excitations lowers it by 14.6 points.](results/gallagher_diagnostics.png)

On **f21 in 20 dimensions**, H9 reached 79.8% of targets against 62.9% for IPOP-CMA-ES. Without the excitations, the number of targets reached was the same in all 20 instances, although the evaluation counts at which targets were reached differed in all 20. Replacing Boltzmann weights with CMA-ES rank weights lowered the score by 13.1 points, and removing the Heller chirp by 12.5 points. Both intervals include zero. Rank weighting also changes the effective sample size used by other update rules. Without the median-stagnation restart, all 80 runs of the four cells were identical: that rule never fired before the other stopping rules. These observations point to the wave-packet core but leave the size of each contribution uncertain.

On **f22 in 5 dimensions**, removing the excitations lowered the score by 14.6 points (95% interval −27.3 to −3.5). Across the four function–dimension cells, only removing the excitations removed at least half of the summed H9 lead over IPOP-CMA-ES (58%); rank weighting removed 35% and removing the chirp 39%. These are separate comparisons and cannot be added.

## Files

| Path | Content |
|---|---|
| [`protocol.md`](protocol.md) | the study plan and all 17 amendments, in English; original: [`protocol.original.ru.md`](protocol.original.ru.md) |
| [`provenance.md`](provenance.md) | timeline, status of each experiment, editorial corrections |
| [`FREEZE_H9.txt`](FREEZE_H9.txt) | SHA-256 of the frozen files, recorded before the held-out runs |
| [`src/`](src/) | `qcore.py`, `qcore_h.py`, `qcore_h2.py`, `qcore_h9.py` (frozen, unchanged); `qcore_abl.py` (copy of H9 with switches for the diagnostics) |
| [`experiments/`](experiments/) | `run_blind9.py` (frozen) and `blind9_analyze.py`; `run_abl.py`, `abl_analyze.py`; `reproduce.py`, `figures.py` and `claims.py` |
| [`results/`](results/) | reports and figures rebuilt from the run databases; `reproduce_check.json` |
| [`history/`](history/) | the design track, QVIT-R and negative results |

## Reproduction

Setup, from the first case's [`lab/`](../../../../quantum-inspired-optimization/lab/) folder, which provides the shared packages `complexitylab` and `qiopt`:

```
pip install -r requirements.txt
pip install -e shared
```

Download `blind9.sqlite` and `abl.sqlite` into `data/runs/` as described in [`data/README.md`](../../../data/README.md). Then, from `experiments/`:

```
python reproduce.py
```

The script runs no optimizer and needs no benchmark library. It verifies the database checksums and the frozen files in `FREEZE_H9.txt`. For every run, it compares the recorded source and shared-module hashes with the published code. It rebuilds `results/blind_h9.md`, `results/ablation_f21_f22.md` and all three figures. It then checks the table headers, rows and sentence fragments listed in [`experiments/claims.py`](experiments/claims.py) against both README pages. Any new claims must be added to that list. It prints `ALL CHECKS PASSED` and exits with status 0 when everything agrees.

The script selects runs by their stored identity fields, so it can analyse the saved data without recreating the original environment. Recomputing the runs themselves bit for bit requires the recorded environment of the first case (Linux x86_64, CPython 3.13.18, NumPy 2.5.3, Numba 0.68.1, glibc 2.39, COCO 2.8.4 built with gcc). In that environment, `run_blind9.py` and `run_abl.py` resume from an existing database and compute only missing runs. They expect `PYTHONPATH` to include `src/`, the first case's `lab/shared/src` and `lab/research/qpso/01_quantum_inspired/src`, and a `store/` folder in the working directory. The original analysis scripts `blind9_analyze.py` and `abl_analyze.py` look runs up by recomputed run keys and write Russian-language reports; they reproduce only in that environment.

These procedures were verified on Linux x86_64. Other platforms have not been tested.
