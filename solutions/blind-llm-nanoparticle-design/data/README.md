# Data

[Back to Blind LLM Nanoparticle Design](../README.md)

All runs are stored in the repository (about 9 MB), in [`lab/research/blind-llm/results/`](../lab/research/blind-llm/results/); everything that the language model was given and replied is in [`lab/research/blind-llm/transcripts/`](../lab/research/blind-llm/transcripts/).

| Files in `results/` | Contents |
|---|---|
| `<shape>_<sur\|tpe>_<budget>_<seed>.json` | one algorithm run: every evaluated design (`hist`), the best design, best-so-far checkpoints |
| `<shape>_lseed10_50_<seed>.json` | algorithm runs started from the language model's first 10 designs |
| `pilot_<shape>[_tag].jsonl` | language model alone, one line per evaluation (TO, Ih, Dh pilot) |
| `fusion_<shape>_<tag>.jsonl`, `fusion2_Dh_<tag>.jsonl` | shared-history runs (v1) and the Dh pilot of the combination (v2); `who` marks the proposer |
| `v3_t<k>_<L\|F\|R>.jsonl`, `v3_t<k>_r1.jsonl` | series v3: triple *k*, arm L (alone), F (with surrogate) or R (with random designs); shared round 1 |
| `*_contract_r<N>.json` | the search region that the language model gave the partner in round *N* |
| `chgnet_*.json`, `chgnet_full_*.json` | CHGNet re-checks (strain and swap energies); `structure_*.extxyz`: relaxed and ideal structures with the orbit index of every atom |
| `<shape>_concepts.json`, `gate_result.json` | textbook designs without search; the headroom gate |
| `v3_prereg_sha256.txt` | SHA-256 of the series-v3 protocol and code at the moments they were fixed |

Each evaluation records the design (`x`, metal index per orbit: 0 Pt, 1 Ni, 2 Cu, 3 Pd, 4 Au), the Pt fraction, the surface Pt share, the strain, the swap energies `dE` per tested pair, feasibility and the objective.

## Checksums

[`SHA256SUMS`](SHA256SUMS) lists every stored run, transcript and frozen file. To verify, from this folder:

```
sha256sum -c SHA256SUMS
```

`results/summary_tables.json` and `results/figures/` are not listed: they are rebuilt by `experiments/reproduce.py`.
