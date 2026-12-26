# Data

[Back to Quantum Wave-Packet Optimization](../README.md)

The run databases are attached to the GitHub Release [`quantum-wavepacket-optimization-v1.0`](https://github.com/complexitylab-ai/computational-solutions/releases/tag/quantum-wavepacket-optimization-v1.0). Download them and place them at the paths below, relative to this folder.

| File | Contents | Runs | Place at |
|---|---|---:|---|
| `blind9.sqlite` | held-out comparison: QVIT-H9 and IPOP-CMA-ES, 24 functions, d = 5 and 20, instances 171–185, two seeds per instance | 2,880 | `runs/blind9.sqlite` |
| `abl.sqlite` | Gallagher diagnostics: f21 and f22, d = 5 and 20, development instances 11–30, full H9, four variants and IPOP-CMA-ES | 480 | `runs/abl.sqlite` |

Each database has one table, `runs`. For each run, `identity` records the algorithm, problem, budget, seed, code checksums and computational environment; `result` holds `hits`, the evaluation count at which each of the 51 targets f<sub>opt</sub> + 10<sup>k</sup>, k = 2, 1.8, …, −8, was first reached (−1 if never), together with the final error and the number of evaluations; `meta` holds the CPU time and completion time, and for QVIT runs the per-restart details.

## Checksums

```
6859952433c3b35e29ee5c9dbc0785831493ae30d230dddb1fe7bca774b6bd1c  runs/blind9.sqlite
e5ea0be203ccc9e8a2f6ffb592d83da8b6b8eb2bb65d88387f14fb0ede7984c4  runs/abl.sqlite
```

The same list is in [`SHA256SUMS`](SHA256SUMS). To verify, from this folder:

```
sha256sum -c SHA256SUMS
```

[`reproduce.py`](../lab/research/qvit/experiments/reproduce.py) also checks them before rebuilding the results.
