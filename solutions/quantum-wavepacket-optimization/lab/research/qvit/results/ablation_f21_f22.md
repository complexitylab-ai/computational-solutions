# Gallagher diagnostics: one mechanism at a time (exploratory)

Rebuilt by `experiments/reproduce.py` from `abl.sqlite`. Development instances 11–30 (not held out), one run per instance, budget 10⁴·d. Each variant changes one mechanism of QVIT-H9. Change versus full H9 in percentage points, with paired 95% bootstrap intervals over 20 instances. Protocol: Amendment 17.

| | f21, d = 5 | f22, d = 5 | f21, d = 20 | f22, d = 20 | Share of the summed H9 lead removed |
|---|---|---|---|---|---|
| QVIT-H9 (full) | **87.9%** | **87.3%** | **79.8%** | **20.9%** | — |
| IPOP-CMA-ES | 87.9% | 77.1% | 62.9% | 17.7% | — |
| Rank weights instead of Boltzmann weights | +6.4 [-4.9, +19.8] | -2.6 [-13.8, +9.7] | -13.1 [-30.3, +3.7] | -1.1 [-11.6, +6.6] | 35% |
| No Heller chirp | +6.1 [-0.2, +16.1] | -2.7 [-15.7, +9.4] | -12.5 [-29.4, +4.1] | -2.5 [-11.6, +2.6] | 39% |
| No median-stagnation restart | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0% |
| No few-mode excitations | -3.1 [-7.8, +0.0] | -14.6 [-27.3, -3.5] | +0.0 [+0.0, +0.0] | +0.3 [+0.0, +0.9] | 58% |

Reading: on f21 in 20 dimensions, switching off the excitations left the number of targets reached unchanged in 20 of 20 instances, though the evaluation counts at which targets were reached differed in 20 of 20; switching off the median-stagnation restart gave identical runs in all 80 instance pairs of the four cells (80 of 80). Replacing Boltzmann weights with rank weights or removing the Heller chirp each lowers the score by about 13 points, with intervals that include zero. On f22 in 5 dimensions the few-mode excitations carry the lead. These are separate comparisons and their effects cannot be added.

