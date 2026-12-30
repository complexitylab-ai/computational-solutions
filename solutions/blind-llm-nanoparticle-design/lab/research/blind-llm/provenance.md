# Provenance

[Back to the technical report](README.md)

Origin and status of every result, from the working log (`history/reports_ru/STATUS.md`) and the files in `results/`.
Dates are 2026; times are UTC where they were recorded.

## Status of the experiments

| Experiment | Shapes | Runs | Status |
|---|---|---|---|
| Textbook designs without search, analytic Pt floors | TO, Ih, Dh | — | fixed references |
| A-surrogate and A-TPE at 50 evaluations | TO, Ih, Dh | 10 seeds each | gate arms, rule fixed in advance |
| Blind L alone | TO, Ih | 2 each | exploratory |
| A with larger budgets (TPE 300, surrogate 150 / 300, TPE 500) | TO, Ih, Dh | 1–2 each | descriptive references |
| L and A sharing a history, 5 + 5 per round (v1) | TO, Ih | 1 and 2 | exploratory |
| A started from L's first round (L → A) | TO, Ih | 3 and 5 seeds | exploratory |
| Blind L alone, pilot | Dh | 3 | exploratory (controls of the v2 pilot) |
| Pilot v2 of the combination | Dh | 3 pairs | pre-registered pilot (rule in `protocol.md`, section 2): NO-GO |
| Series v3: L alone, L + A-surrogate, L + random (t1–t5) | Dh | 15 | confirmatory (`protocol.md`, section 3): NO-GO |
| Replication of series v3 (t6–t10) | Dh | 15 | confirmatory, added before its runs (addendum): NO-GO |
| CHGNet re-checks | TO, Ih, Dh | 26 designs | descriptive; the v3 re-checks were listed as secondary in the protocol |
| Non-blind L probe on TO (`results/lprobe_TO.jsonl`) | TO | 1 | not used in any result |

## Timeline

| When | Event |
|---|---|
| Dec 29 | Headroom gate written before any search; textbook designs and analytic floors |
| Dec 29, evening | A arms at 50 evaluations; gate passes on TO and Ih (Dh not passed); blind L on TO and Ih |
| Dec 29–30, night | second blind L runs, v1 shared history, L → A hand-off, TPE-300 and surrogate-150 references, Dh blind L runs 1–2, first CHGNet checks |
| Dec 30, morning | Protocol v2 fixed before any v2 run; pilot v2 (3 pairs; pair 3 with its own L-alone control); NO-GO |
| Dec 30 | Full CHGNet checks of the two best Dh designs (all active pairs) |
| Dec 30, 17:55 | Protocol v3 fixed and hashed (`results/v3_prereg_sha256.txt`); series t1–t5 run; analysis: NO-GO |
| Dec 30, 18:48 | Addendum for the replication t6–t10 fixed and hashed before its runs; replication run; pooled analysis: NO-GO |
| Dec 30 | Surrogate-300 and TPE-500 references on Dh; CHGNet re-checks of all v3 winners and of the 3 best surrogate seeds |
