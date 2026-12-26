# Quantum Wave-Packet Optimization

**Can an optimizer built from quantum mechanics outperform IPOP-CMA-ES under the same evaluation budget?**

In our [first case](../quantum-inspired-optimization/), we improved a quantum-behaved particle swarm by changing its search basis. IPOP-CMA-ES still reached more targets on average.

Here we built a new optimizer, **QVIT-H9**, from the mathematics of quantum dynamics: a Gaussian wave packet evolving in imaginary time. At the full evaluation budget, QVIT-H9 outperformed IPOP-CMA-ES in both 5 and 20 dimensions on a blind test, measured by the mean share of targets reached across 24 BBOB functions.

The algorithm runs on ordinary classical hardware. No quantum computer is required, and no quantum advantage is claimed.

## What we achieved

Each run had 51 successively tighter accuracy targets. The score is the share of targets reached by the evaluation limit, averaged equally across the 24 functions.

| Dimensions | Evaluation limit | QVIT-H9 | IPOP-CMA-ES | Gain, percentage points [95% CI] |
|---|---:|---:|---:|---:|
| 5 | 50,000 | 88.06% | 83.44% | **+4.62** [+3.44, +5.82] |
| 20 | 200,000 | 75.40% | 68.99% | **+6.41** [+5.56, +7.22] |

![Mean target coverage over the evaluation budget in 5 and 20 dimensions. IPOP-CMA-ES leads early; QVIT-H9 overtakes it and finishes ahead in both dimensions.](docs/targets_by_budget.png)

*The budget matters. IPOP-CMA-ES is faster at first: in 20 dimensions it led 56.1% to 36.6% after 20,000 evaluations. QVIT-H9 moves ahead after about 10,000 evaluations in 5 dimensions and about 90,000 in 20 dimensions — 20% and 45% of the budget — and stays ahead to the end.*

The strongest advantage emerged on separable multimodal landscapes (f3 and f4). Across the remaining 22 functions, the mean difference was −0.76 percentage points in 5 dimensions and +0.19 in 20 dimensions.

## How the algorithm searches

The search state is a quantum wave packet: a Gaussian cloud that says where the optimizer samples next. Each mechanism below is a construct from quantum mechanics turned into a working part of the search.

- **Potential-driven imaginary-time evolution — how the search state evolves.** Evolving a wave function in imaginary time drives it towards the lowest-energy state. Here the objective function is the potential energy, and only the potential drives the evolution, so the packet drifts towards low values of *f*. McLachlan's variational principle keeps it Gaussian at every step.
- **Boltzmann weighting — how the ensemble is reweighted.** Sampled points receive thermal populations e<sup>−βE</sup>: lower values of *f* get more weight. The temperature adjusts itself so that about 30% of the sample carries the weight.
- **Heller-inspired wave-packet dynamics — inertia of the packet's shape.** Following Heller's thawed Gaussian wave packets, the packet carries a "chirp": a momentum of its shape. It keeps stretching or contracting along directions that worked before, with critical damping.
- **Decoherence-inspired width control — the packet's size.** When the centre moves coherently, the packet widens; when its steps become random, the packet collapses. This plays the same role as step-size adaptation in CMA-ES.
- **Few-mode excitations — exploring alternative regions.** About 20% of evaluations go to excited states around the best point found so far: jumps along one to three modes, drawn from a mixture of δ-well states.
- **Two-level thermal density matrix — adaptive choice of basis.** The excitations use either coordinate axes or the packet's principal directions. A two-level thermal system chooses between them from recent success, so the algorithm needs no advance knowledge of whether a function is separable or rotated.

Restarts follow IPOP: when a packet converges or stalls, a new one starts with twice as many points.

## Where it helps

![At full budget the largest gains occur on separable functions. QVIT-H9 trails on multimodal functions with global structure.](docs/blind_by_group.png)

- **Separable multimodal functions.** The largest gains. On 20-dimensional Rastrigin (f3), QVIT-H9 reached 97% of targets versus 12% for IPOP-CMA-ES; on Büche–Rastrigin (f4), 74% versus 9%.
- **Weak global structure.** On the non-separable Gallagher 101-peaks function (f21) in 20 dimensions, QVIT-H9 reached 70% versus 48%. Diagnostics on development instances point to the wave-packet core itself: replacing Boltzmann weights with CMA-ES rank weights, or removing the Heller chirp, each lowered the score by about 13 points. The intervals for these exploratory comparisons still include zero.
- **Smooth functions.** The same share of targets as IPOP-CMA-ES, but slower: on f1, f10 and f12, QVIT-H9 needed 1.3–2.9 times more evaluations to reach full accuracy.
- **Multimodal functions with global structure.** QVIT-H9 trailed by 2.43 percentage points in 5 dimensions and 3.03 in 20. Both gaps exceeded our pre-set limit of 2 points.

## How we tested

- BBOB benchmark (COCO 2.8.4): 24 functions, dimensions 5 and 20, budget 10,000 × *d* evaluations per run.
- The optimizer and launch script were frozen before testing on 15 held-out instances per function (171–185), never used during development. Two runs per instance, two dimensions and two algorithms gave 2,880 runs.
- IPOP-CMA-ES is the same reference implementation as in the first case (pycma 4.6.0).
- Every design step was recorded as a protocol amendment before it was computed, including the dead ends.
- All numbers and figures on this page can be rebuilt from the stored runs with one command.

[Algorithm, test protocol and diagnostics](lab/research/qvit/) · [Research history](lab/research/qvit/history/) · [Run data and checksums](data/)
