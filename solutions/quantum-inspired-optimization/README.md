# Quantum-Inspired Optimization

**From advanced mathematics to validated computational solutions: a case study in algorithm design and experimental verification.**

Classical optimization using the mathematical formalism of quantum mechanics. No quantum hardware is required, and no quantum advantage is claimed.

## How the algorithm searches

![QPSO on the 2-D Rastrigin function](lab/research/qpso/00_original/qpso_demo.gif)

*Quantum-behaved particle swarm optimization (QPSO) on a two-dimensional test function: the swarm, the distribution of a particle's next move, and convergence.*

## What we achieved

![Ablation study: proportion of targets reached](lab/research/qpso/02_natural_orbitals/results/step2/confirmatory/ablation_scores.png)

*Within the same QPSO algorithm, searching in the basis of natural orbitals (blue) instead of the original coordinate axes (grey) raised the proportion of targets reached by 16.3–23.5 percentage points.*

## Where it helps

![Gain by problem class](lab/research/qpso/02_natural_orbitals/results/step2/confirmatory/gain_by_class.png)

*The gain is concentrated on non-separable functions with moderate to large condition numbers, where variables are coupled.*

## Key results

- Five constructs from quantum mechanics were turned into search mechanisms; one — natural orbitals — gave a confirmed improvement.
- Tested on the BBOB benchmark (24 functions, dimensions 5 and 20) on held-out instances, under a protocol and code fixed in advance.
- IPOP-CMA-ES remains ahead in our benchmarks. Principal-component-based search rotations have been proposed before; we claim no priority for the mechanism.

## Contents

- [Original QPSO](lab/research/qpso/00_original/) — the baseline algorithm and its animation
- [Natural-orbital QPSO](lab/research/qpso/02_natural_orbitals/) — the new algorithm, results, and evidence
- [Data](data/) — run databases and how to verify them
- Article: *link to be added on publication*
