# Frozen files of series v3

[Back to the technical report](../README.md)

When series v3 was fixed, the protocol and the two scripts that define its arms and briefs were hashed with SHA-256
(`results/v3_prereg_sha256.txt`). The copies in `src/` are the publication versions; this folder holds the files with
the recorded hashes and documents every difference.

| File | SHA-256 | Recorded | Note |
|---|---|---|---|
| `PROTOCOL_V3.fixed-1755UTC.md` | `aaeb52cb6a2efce8…` | 17:55:53 UTC | protocol before the replication addendum |
| `fusion3.fixed-1755UTC.py` | `519efae96a7877af…` | 17:55:53 UTC | arms L, F, R; triples t1–t5 |
| `mk_v3.fixed-1755UTC.py` | `988935bd953ba1ae…` | 17:55:53 UTC | briefs |
| `PROTOCOL_V3.fixed-1848UTC.md` | `ddaf774e7b399182…` | 18:48:10 UTC | with the replication addendum; reproduced in `protocol.md` |
| `fusion3.fixed-1848UTC.py` | `3f97db2ce44581af…` | 18:48:10 UTC | t6–t10 ran on this file as is; t1–t5 ran on the same code without the t6–t10 label maps (see difference 2) |
| `mk_v3.as-run.py` | `fae1ea89795f93be…` | not recorded at the time | the version that wrote the branch briefs |

`python3 frozen/check_frozen.py` (from the research folder) recomputes the five recorded hashes.

The three 17:55 files are reconstructions: the working files were edited in place after the hash was taken, and
these copies were rebuilt by reversing the edits listed below. Each reconstruction reproduces the recorded hash
byte for byte. The 18:48 files and `mk_v3.as-run.py` are the working files as they stood at the end of the series;
the 18:48 code keeps the computational logic that ran t1–t5 and only adds the label maps for t6–t10.

## Differences, in order

1. **After 17:55, before the first v3 evaluation (17:58:14 UTC, `results/v3_t1_r1.jsonl`).**
   `fusion3.py`: a more robust reader of L's reply (`parse`: take the JSON block that starts with `{"designs"`
   instead of the text between the first `{` and the last `}`); no change to arms, budgets, A, the random partner or
   the feedback. `mk_v3.py`: the branch briefs allow the agent to Read its brief and feedback file and Write its reply
   (the file channel listed as deviation 1 in the technical report); the round-1 briefs were already written.
   See `fusion3.1755-to-1848.diff` and `mk_v3.1755-to-as-run.diff`.
2. **With the replication addendum (18:48 UTC), before any t6–t10 run.** `PROTOCOL_V3.md`: the addendum.
   `fusion3.py`: label maps for t6–t10. `mk_v3.py`: round-1 briefs for t6–t10. The round-1 briefs of t6–t10 were then
   given the file-channel wording (working log, `history/reports_ru/STATUS.md`). See `PROTOCOL_V3.1755-to-1848.diff`.
3. **For publication.** `src/fusion3.py` and `src/mk_v3.py` differ from the files that ran only in paths
   (`transcripts/`, `src/`) and a docstring. See `fusion3.1848-to-published.diff` and `mk_v3.as-run-to-published.diff`.
