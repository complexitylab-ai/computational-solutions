# Complexity Lab | Multiscale Graph Diffusion

[**Launch interactive demo**](https://complexitylab-ai.github.io/computational-solutions/multiscale-graph-diffusion/) · [View the algorithm](reference/benchmark_q_restart_v3.py#L120-L240)

The web component replays recorded Python runs of Q-Multi-Restart and IPOP-CMA-ES on the same 100 synthetic two-dimensional landscapes. The third series in the aggregate chart shows Q without restarts. No search runs in the browser.

## View or embed

Publish only `index.html` and its sibling `data/` folder under the same HTTP path. Each replay loads one matching JSON file. The instance selector uses instance seeds 30000–30099 and algorithm seeds 40000–40099. The standalone HTML supplied separately also works directly from disk.

From this directory, run the following for a local preview.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/. For an iframe, set the source to the hosted index, use width 100% and allow vertical scrolling. The standalone copy has all 100 runs built in. The server version loads data on demand.

## What to check

Open [Collapse & Restart (30001)](https://complexitylab-ai.github.io/computational-solutions/multiscale-graph-diffusion/?seed=30001). Q restarts at evaluation 1,000 and first satisfies f ≤ 0.001 at 1,367. For an example where only IPOP-CMA-ES succeeds, open [CMA-ES Wins (30012)](https://complexitylab-ai.github.io/computational-solutions/multiscale-graph-diffusion/?seed=30012). The four shortcuts are illustrative selections. Every aggregate includes the entire test set.

The two methods share a budget of 2,000 objective evaluations. The cursor shows the logged order of evaluations within batches. The algorithms do not receive partial batch updates. Faint Q points are from the previous batch. Green crosshairs locate the true minimum, which is hidden from the solvers. The white ring indicates the best evaluated point to date. The two contours are one and two Gaussian standard deviations before boundary handling. Wall time in the expert panel includes trajectory recording. ERT divides the sum of first-hit counts plus 2,000 for each unsuccessful run by the number of successes.

## Reproduce the records

The reference environment used Python 3.12.16 with one OpenBLAS thread and the versions in requirements.txt. Use a new directory to avoid overwriting the supplied JSON during verification.

```sh
python -m pip install -r requirements.txt
python export_trajectories.py --out regenerated
```

The exporter includes an additional per-run check against reference/runs_v3.csv. The frozen benchmark is in reference/benchmark_q_restart_v3.py. Run the latter independently to reproduce the original aggregate test. Libraries, platforms and floating-point environments may affect reproducibility.

The included export log records the original run and a separate row-by-row check. The accompanying website uses an adapted player and a stricter post-export check. The original exporter compared aggregate counts only. Full-precision checkpoints and first-hit indices were compared before JSON rounding. The v3 CSV contains no complete point histories. The displayed points are regenerated with the benchmark seeds and rounded to four decimal places. No claim of byte-for-byte identity of the original full trajectories follows from those checks.

## Multiscale Graph Diffusion player revision

The initial scenario is seed 30001. Append `?seed=30067` to the hosted URL to open Faster Convergence directly. The Copy link control copies that address. In the standalone file it copies the seed. Use Left/Right for 25 evaluations, Shift+Left/Right for one evaluation. Playback uses a common count of revealed evaluations, with batch-based updates in the original algorithm.

The cyan histogram and the numerical batch readouts refer to the last completed Q batch. The amber readout at a restart shows the logged IQR after resampling. For seed 30001, the first restart is recorded at 1,000 evaluations: batch IQR = (0.0431, 0.0675), selected IQR = (0.0274, 0.0323). The hit at 1,367 is the first observation with f <= 0.001. For seed 30067 the hits are 126 and 1,408 for Q and CMA-ES respectively.

The ECDF now uses exact first-hit indices from the original CSV for all three methods. The landscape and sampled points use the same original JSON files as the earlier player. No additional runs are used. This benchmark demonstrates performance on the specified synthetic problem family and budget; the reported relative wall times are implementation- and hardware-dependent.
