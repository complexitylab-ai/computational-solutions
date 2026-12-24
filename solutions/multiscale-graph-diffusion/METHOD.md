# Multiscale Graph Diffusion for Global Optimization

[Back to the illustrated overview](README.md) · [Quick start](#quick-start) · [Benchmark code](demo/reference/benchmark_q_restart_v3.py) · [Results](#paired-results)

## The optimization problem

Minimize the following objective on $[-1,1]^2$ using at most 2,000 function evaluations. The target is $f(x) \leq 10^{-3}$.

$$
f(x)=R(x)\prod_{j=0}^{11}\left(1-d_j\exp\left[-\frac{\lVert x-c_j\rVert^2}{2\sigma_j^2}\right]\right)
$$

$$
R(x)=1+0.30\left[2-\cos(16\pi x_1+\phi_1)-\cos(16\pi x_2+\phi_2)\right].
$$

The generator samples candidate centers uniformly in $[-0.85,0.85]^2$, accepting each if its distance from all previous centers is at least 0.28. All 12 widths share the same uniform distribution on $[0.09,0.19]$. The centers are continuous and independent of the search grid.

The first well has depth $d_0=1$. Wells 1–3 have depths drawn uniformly from $[0.86,0.93]$ and wells 4–11 from $[0.68,0.86]$. Both phases are uniform on $[0,2\pi)$. The ripple factor is at least one, and only the first well can make a factor vanish. This gives a unique global minimum $f(c_0)=0$. Neither optimizer receives its location.

## Quantum-inspired search

A particle occupies a state $(i,j,s)$ with $i,j\in\lbrace 0,\ldots,511\rbrace$ and $s\in\lbrace 0,\ldots,4\rbrace$. Its position is $(-1+2i/511,-1+2j/511)$. The five layers assign spatial strides of 1, 4, 16, 64 and 128 grid intervals, respectively. A layer transition changes the stride at a fixed position. The objective depends only on position.

Each initial population consists of 100 particles sampled uniformly over grid indices and layers. The algorithm evaluates them, selects ancestors by systematic resampling, checks for collapse and then either restarts or diffuses. During diffusion, only the endpoints of the random walks consume evaluations. Every evaluated point counts, including duplicates and fresh populations.

The method draws on imaginary-time dynamics governed by a graph Hamiltonian of the form

$$
H=-tA+\operatorname{diag}(\varepsilon),
$$

where $A$ is the graph adjacency matrix, including self-loops for blocked moves, $t$ is the hopping coefficient and $\varepsilon$ represents objective values.

| Mathematical mechanism | Computational realization |
|---|---|
| Graph (tight-binding) Hamiltonian | Coupling between neighboring search states and an objective-dependent diagonal potential |
| Imaginary-time evolution | Exponential weighting toward low-energy regions of the search space |
| Operator splitting | Separate energy-dependent resampling and unconditional stochastic diffusion |
| Diffusion Monte Carlo principles | A finite population of particles undergoing diffusion and weighted resampling |

Imaginary-time evolution, $\psi(\tau)=e^{-\tau H}\psi(0)$, motivates the separation of the kinetic and potential contributions to the search. The implemented algorithm resamples 100 particles using weights

$$
w_i=\exp\big[-\Delta\tau(\varepsilon_i-\varepsilon_{\min})\big],
$$

where $\Delta\tau=8/\widehat{W}$ and $\widehat{W}=\max(\operatorname{IQR}(\varepsilon_{\mathrm{init}}),10^{-12})$ is calculated at initialization and at each restart. Each particle then takes a Poisson-distributed number of graph jumps with mean 12, without intermediate objective evaluations.

### Graph regularity and imaginary-time diffusion

Each vertex has four spatial move directions of multiplicity $m_h=3$ and two interlayer directions of multiplicity one. A blocked move contributes a self-loop. The symmetric adjacency matrix $A$ counts these move slots, so its row sum is constant, $d=4m_h+2=14$. The one-step transition matrix is $P=A/d$.

For a Poisson-distributed jump count $K\sim\operatorname{Poisson}(\lambda)$ with $\lambda=12$, the unconditional diffusion operator is

$$
D_\lambda=\mathbb E[P^K]
=\exp\big[\lambda(P-I)\big]
=e^{-\lambda}\exp\left(\frac{\lambda}{d}A\right).
$$

Up to normalization, diffusion therefore implements the kinetic factor of the split imaginary-time propagator with effective hopping coefficient $t=\frac{\lambda}{d\Delta\tau}$. On iterations without a restart, the diffusion and objective-weighted selection stages correspond in the infinite-population limit to the normalized product $e^{\Delta\tau t A}e^{-\Delta\tau V}$, where $V=\operatorname{diag}(\varepsilon)$. This is a first-order operator splitting. The actual implementation uses a finite population and systematic resampling.

### Collapse-triggered restart

The five-layer graph provides transitions between spatial scales within the same population. To recover from premature concentration, Q restarts after at least two consecutive generations with improvement in the current restart's best objective below $2\times10^{-4}$, provided the selected population satisfies

$$
\max\big(\operatorname{IQR}_x,\operatorname{IQR}_y\big)<0.05.
$$

The spatial interquartile ranges are computed in $[-1,1]^2$ **after resampling**. The restart initializes a new random population and re-estimates $\widehat{W}$ while preserving the global best observation and remaining evaluation budget.

For seed 30001 at evaluation 1,000, the last evaluated batch has spatial IQRs of 0.0431 and 0.0675. Resampling reduces them to 0.0274 and 0.0323. Both now fall below 0.05, and the stall condition holds. The restart follows. The new population first reaches the target at evaluation 1,367.

This classical stochastic method makes no claim of exact quantum simulation or quantum advantage.

## Benchmark design

Each method runs once on each of 100 held-out landscapes. Instance seeds 30000–30099 pair with algorithm seeds 40000–40099 in order. The no-restart control uses the same Q implementation with its restart check disabled.

Both algorithms receive the same bounds $[-1,1]^2$ and the same budget of 2,000 black-box objective evaluations. IPOP-CMA-ES uses `pycma` 4.6.0, initial population size 6 doubled at each restart, initial step size $\sigma=0.5$, random starting points in $[-0.8,0.8]^2$, `tolfun=1e-5` and `tolx=1e-4`.

Q searches a discrete grid. IPOP-CMA-ES searches the continuous domain. Both use the same objective and threshold. The first-hit count uses the recorded order within each batch. The optimizers update only after complete batches.

## Paired results

![Fraction of validation instances reaching f ≤ 0.001 by evaluation budget](docs/target-attainment.svg)

*First-hit distributions on 100 unseen landscapes. The no-restart variant isolates the contribution of collapse-triggered restarts.*

| Method | Target reached at 500 evals | At 1,000 | At 1,500 | At 2,000 | ERT |
|---|---:|---:|---:|---:|---:|
| **Q-Multi-Restart** | 31% | **58%** | **72%** | **80%** | **1,251** |
| Q-Multi (no restart) | 31% | 55% | 58% | 58% | 1,970 |
| IPOP-CMA-ES | 29% | 39% | 50% | 52% | 2,422 |

The target is $f(x) \leq 10^{-3}$. ERT (expected running time) is measured in objective evaluations. It is the sum of first-hit counts for successful runs and the full budget for failures, divided by the number of successful runs.

| Comparison with Q-Multi-Restart | Q only | Other only | Both | Neither | Exact two-sided McNemar p |
|---|---:|---:|---:|---:|---:|
| IPOP-CMA-ES | 33 | 5 | 47 | 15 | $4.26\times10^{-6}$ |
| Q without restart | 23 | 1 | 57 | 19 | $2.98\times10^{-6}$ |

These tests use discordant pairs at 2,000 evaluations. The p-values are unadjusted for multiple comparisons. On jointly solved instances IPOP-CMA-ES reached the target first 28 times and Q 19 times. Q reduced ERT by 48.4% relative to IPOP-CMA-ES. ERT can exceed the budget for one run because it includes the cost of failures.

The curves use every recorded first-hit index. The 250-evaluation comparison in the overview is a descriptive reading of those curves. The four table columns are the benchmark checkpoints.

This result applies to the specified synthetic family, dimension, target and budget. The experiment compares optimizers. It does not measure the effect of AI on development speed or establish performance on other problem families.

## Quick start

From this method's directory, use Python 3.12 to install the pinned dependencies, reproduce the benchmark and serve the recorded replay.

```bash
python -m pip install -r demo/requirements.txt
python demo/reference/benchmark_q_restart_v3.py
python -m http.server 8000 --bind 127.0.0.1 --directory demo
```

Open [the local interactive demonstration](http://127.0.0.1:8000/?seed=30001) after starting the server. The browser replays the supplied records. See the [reproducibility guide](demo/README.md) for the reference environment and trajectory verification commands.

For playback alone, run only the last command. To regenerate the trajectories and check them against the [reference CSV](demo/reference/runs_v3.csv), run the following from the method directory in the reference environment.

```bash
python demo/export_trajectories.py --out regenerated
```

The [verification record](demo/verification.txt) covers 300 rows. Checks include both first-hit indices, four checkpoint values, final distance, restart counts and evaluation counts before rounding. The CSV contains summary records. The replay uses trajectories regenerated from the same seeds, with displayed coordinates rounded to four decimals. The overview GIF samples recorded evaluation indices with brief pauses at key events.

[Complexity Lab](https://complexitylab.ai/) · [Source code license](../../LICENSE) · [Documentation, figures and data license](../../LICENSE-docs). External dependencies retain their respective licenses.
