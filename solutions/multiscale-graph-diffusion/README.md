# Custom-Designed Quantum-Inspired Multiscale Graph Diffusion for Global Optimization

**AI is changing the paradigm of computational algorithm design.** It lets us rapidly design and test algorithms that exploit the structure of a problem and its search space.

At [Complexity Lab](https://complexitylab.ai/), we designed Multiscale Graph Diffusion (Q) for landscapes with many competing minima. With 2,000 evaluations per landscape, it reached the target on **80 of 100 held-out problems**, compared with **52 for IPOP-CMA-ES**.

[**Launch interactive demo**](https://complexitylab-ai.github.io/computational-solutions/multiscale-graph-diffusion/) · [Q algorithm in Python](demo/reference/benchmark_q_restart_v3.py#L120-L240) · [IPOP-CMA-ES baseline](demo/reference/benchmark_q_restart_v3.py#L247-L291) · [Quick start](METHOD.md#quick-start)

## How the algorithm searches

[![Q restarts at evaluation 1,000 and reaches the target at 1,367. IPOP-CMA-ES explores the same landscape with an expanding population across restarts.](docs/search-replay.gif)](https://complexitylab-ai.github.io/computational-solutions/multiscale-graph-diffusion/?seed=30001)

*Seed 30001. Particle colors show the five step sizes available to Q. The ellipses show where IPOP-CMA-ES samples. At evaluation 1,000, Q restarts after concentrating in a local basin. It reaches the target at 1,367.*

[Replay this search](https://complexitylab-ai.github.io/computational-solutions/multiscale-graph-diffusion/?seed=30001) · [Watch IPOP-CMA-ES win](https://complexitylab-ai.github.io/computational-solutions/multiscale-graph-diffusion/?seed=30012) · [Run locally](demo/README.md#view-or-embed)

## What we achieved

![Q reached the target on 80% of landscapes, Q without restarts on 58%, and IPOP-CMA-ES on 52%. Evaluations per success were 1,251, 1,970 and 2,422 respectively.](docs/performance.svg)

*Each two-dimensional test landscape contains 12 Gaussian wells and periodic ripples. Success means finding a point with f(x) ≤ 10⁻³. The evaluation cost includes unsuccessful runs.*

## Where it helps

![Cumulative fraction of problems solved as the evaluation budget increases from zero to 2,000. IPOP-CMA-ES leads early and Q pulls ahead later.](docs/target-attainment.svg)

*IPOP-CMA-ES leads at 250 evaluations, 20% to 5%. At 500 the methods are nearly even. By 2,000, Q leads by 28 percentage points. Without restarts, Q levels off at 58%.*

## Key results

- **Reliability.** Q reached the target in **80%** of runs versus **52%** for IPOP-CMA-ES ($p = 4.26 \times 10^{-6}$). Q alone solved 33 problems, IPOP-CMA-ES alone solved 5, and neither solved 15. On the 47 both solved, IPOP-CMA-ES reached the target first on 28 and Q on 19.
- **Evaluation cost.** Q reduced expected running time (ERT) by **48.4%**, from 2,422 to 1,251 objective evaluations per success.
- **Restart effect.** Enabling the collapse-triggered restart raised Q’s success rate from **58% to 80%** ($p = 2.98 \times 10^{-6}$).

*Both comparisons use [exact two-sided McNemar tests](METHOD.md#paired-results) at 2,000 evaluations. The p-values are unadjusted.*

## Algorithm structures

![Five graph layers share one grid. After weighted resampling, a stalled and concentrated population restarts. Otherwise, particles diffuse before the next evaluation.](docs/algorithm-structures.svg)

*Each particle can change its step size by moving between layers at the same location. Long steps explore distant basins. Short steps refine a candidate within a basin.*

Q draws on a **tight-binding Hamiltonian**, **imaginary-time evolution**, **operator splitting** and **diffusion Monte Carlo**. It runs on classical hardware. We claim no quantum advantage. [How the quantum formalism becomes a search algorithm](METHOD.md#quantum-inspired-search)

## Contents

- [Method and experiment](METHOD.md) — objective function, graph, restart rule and baseline settings
- [Interactive replay and reproduction guide](demo/README.md) — 100 recorded comparisons and local setup
- [Benchmark setup](demo/reference/benchmark_q_restart_v3.py#L315-L329) — Q-Multi-Restart calls `run_q_multiscale` with `use_restart=True`. The control uses the same function with restarts disabled.
- [Full Python source](demo/reference/benchmark_q_restart_v3.py) · [300 validation runs](demo/reference/runs_v3.csv) · [Verification record](demo/verification.txt)
- [Quantum-Inspired Optimization](../quantum-inspired-optimization/) — our earlier study of natural-orbital QPSO on the BBOB benchmark
