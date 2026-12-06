# Data

The run databases and raw data are attached to the GitHub Release [`quantum-inspired-optimization-v1.0`](https://github.com/complexitylab-ai/computational-solutions/releases/tag/quantum-inspired-optimization-v1.0). Download them and place them at the paths below, relative to this folder.

| File | Contents | Place at |
|---|---|---|
| `step1.sqlite` | all runs of the kernel study (78,480 runs) | `qpso/runs/step1.sqlite` |
| `step2.sqlite` | all runs of the natural-orbital study (10,728 runs) | `qpso/runs/step2.sqlite` |
| `bbob_qpso_d5.npy`, `bbob_qpso_d20.npy`, `bbob_cma_d5.npy`, `bbob_cma_d20.npy` | raw results of an earlier ablation, required by a frozen test of the kernel study | `qpso/raw/2026-12-02_bbob_ablation/` |

## Checksums

```
1a0fc8a68dd289ec8eb85f846a47e3d7cb32a73f0f24ed477fd1b4bd3be7ae5d  qpso/runs/step1.sqlite
8d0264e29bcf7308155b12a0e500be57dfdcd2b2d8bc24913b79b28e40657aea  qpso/runs/step2.sqlite
e6d6078f75e10b750c56e3d7edba62e6af820edfd3df892a580b5e6f39852a20  qpso/raw/2026-12-02_bbob_ablation/bbob_qpso_d5.npy
dc21a40a780a5fde96bf767d60ebd4a7981c3ab2a62695df6167de47f0f10129  qpso/raw/2026-12-02_bbob_ablation/bbob_qpso_d20.npy
dcf818d61d245d93bbbe402bdd757fc5bc89bfdd9d077c20212ed534503552c2  qpso/raw/2026-12-02_bbob_ablation/bbob_cma_d5.npy
802674a19a30d06b645bdf86619768caaf44acc8a4571049220e60150c94d411  qpso/raw/2026-12-02_bbob_ablation/bbob_cma_d20.npy
```

The same list is in [`SHA256SUMS`](SHA256SUMS). To verify, from this folder:

```
sha256sum -c SHA256SUMS
```

The legacy .npy files contain pickled Python objects. Load only trusted copies verified against the published checksums.
