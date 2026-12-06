# Natural-Orbital QPSO (NO-QPSO)

NO-QPSO performs the update of quantum-behaved particle swarm optimization (QPSO) in the basis of natural orbitals: the eigenvectors of the centred second-moment matrix of the particles' personal best positions, S = Σᵢ (pbestᵢ − m)(pbestᵢ − m)ᵀ with m their mean, a classical analogue of the one-particle density matrix. Mathematically, this change of basis is principal component analysis of the personal best positions. For each particle move, an adaptive rule chooses between this basis and the original coordinate axes according to their recent success rates.

The algorithm runs entirely on classical hardware. No quantum advantage or priority for the mechanism is claimed.

## Results

![Ablation study](results/step2/confirmatory/ablation_scores.png)

*Proportion of targets reached on the BBOB benchmark (24 functions, 15 held-out instances each), dimensions 5 and 20.*

Compared with the same algorithm in the original axes, the natural-orbital basis alone raised the proportion of targets reached by +20.2 and +16.3 percentage points (d = 5 and 20; Holm-adjusted p = 0.015 and 0.034); NO-QPSO with the adaptive choice, by +23.5 and +16.3 points (p = 0.003 in both dimensions). IPOP-CMA-ES remains ahead: 83.4% and 69.5% against 67.9% and 43.8%.

![Gain by problem class](results/step2/confirmatory/gain_by_class.png)

*Gain of NO-QPSO over the same algorithm in the original axes, by BBOB function group. Outlined bars: not significant after Holm correction.*

The gain is concentrated on non-separable functions with moderate to large condition numbers, where variables are coupled.

Five constructs from quantum mechanics were evaluated in total — natural orbitals, ground states of alternative potentials (see [`../01_quantum_inspired/`](../01_quantum_inspired/)), excited states, a variational wave-packet width, and few-orbital excitations. Only natural orbitals gave a confirmed improvement. All results, including the negative ones: [`results/step2/results_report.md`](results/step2/results_report.md).

## Evidence

| Material | Content |
|---|---|
| [`protocol.md`](protocol.md) | plan, measures, and statistics, fixed before the experiments |
| [`provenance.md`](provenance.md) | origin and timeline of every result (publication copy) |
| [`experiments/step2/`](experiments/step2/) | frozen code: run blocks, selections, freeze, confirmatory analysis |
| `experiments/step2/freeze.json`, `freeze_approval.json` | file hashes and computational identity frozen before the test; team approval |
| [`results/step2/`](results/step2/) | selection results (part of the freeze) and reports |
| [`results/step2/confirmatory/`](results/step2/confirmatory/) | confirmatory analysis, per-function table, figures |
| [`src/natorb/`](src/natorb/), [`tests/`](tests/) | algorithm and tests |
| [`experiments/step2_reporting/`](experiments/step2_reporting/) | scripts for the figures and tables (outside the freeze) |

## Reproduction

Setup, from `lab/` (requires gcc for the COCO library):

```
pip install -r requirements.txt
pip install -e shared
python -m complexitylab.benchmarks.build_coco
```

The installation requirements differ from the frozen lock file only in the Pillow version (13.0.0 instead of 13.0.0.post1). This does not affect the recorded computational identity.

Download the run databases into `data/` as described in [`data/README.md`](../../../../data/README.md). Then, from `research/qpso/02_natural_orbitals/experiments/step2`:

**1. Integrity of the frozen files** — checks that every frozen file is present and unchanged:

```
python make_freeze.py --check-proposal
```

**2. Results from the stored runs** — tests, then the analyses rebuilt from the run databases; the rebuilt files must equal the published ones (`git diff` shows no change):

```
python ../../tests/test_natorb.py && python ../../tests/test_step2_analysis.py
python selection.py alpha --check
python selection.py screening --check
python selection.py gate --check
python selection.py controls --check
python analyze.py
```

**3. Bit-for-bit recomputation of runs** — only in the recorded computational environment: Linux x86_64, CPython 3.13.18, NumPy 2.5.3, Numba 0.68.1, glibc 2.39, COCO 2.8.4 built with gcc. `python make_freeze.py --verify` checks this environment; the runner refuses to compute in any other. In this environment, `python linkage.py` compares the runs of this study with those of the kernel study bit for bit. To recompute the confirmatory runs, start from an empty run database and use `run_block.py` (usage in its header); the runner checks the approved freeze and the environment before computing.

These procedures were verified on Linux x86_64. Other platforms have not been tested.

## Article

*Link to be added on publication.*
