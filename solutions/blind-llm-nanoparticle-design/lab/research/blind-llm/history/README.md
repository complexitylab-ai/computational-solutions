# Research history

[Back to the technical report](../README.md)

How the study developed, including the routes that did not work. The original working log, in Russian, is
[`reports_ru/STATUS.md`](reports_ru/STATUS.md).

## The track

| Step | Question | Outcome |
|---|---|---|
| Headroom gate | Is there room between strong A at 50 evaluations and the best known designs? | yes on TO and Ih, not on Dh by the gate's rule |
| Blind L, TO and Ih | Can L, without metal names, beat strong A at the same budget? | TO 0.622 twice (A best 0.690, TPE at 300 evaluations 0.688); Ih 0.4858 twice (floor 0.4854; 3 of 10 surrogate seeds equal) |
| Blind L, Dh | Does it scale to 30 orbits? | three runs 0.660, 0.739, 0.544: good but unstable |
| Pilot v2 | Does a role split help: L gives A a search region, A refines inside it? | all 3 runs better than every A seed, but the pre-set test against L alone fails (one pair lost by 0.030) |
| Series v3 | Same question with equal feedback format, permuted labels and a random-partner control, 10 triples | no significant gain over L alone (+0.009, 7 of 10); A's designs are feasible far more often than random ones |
| CHGNet | Do the designs hold up in a second model? | the best and the most often found designs do; the best surrogate designs do not |

## Routes that did not work

- **Shared history, 5 + 5 designs per round (v1).** On TO 0.688 against 0.622 for L alone. On Ih one run followed
  A's safe, Pt-rich designs (0.783); in the other all progress came from L.
- **L → A hand-off.** A started from L's first 10 designs: TO 0.774–0.779, Ih 0.783 for all 5 seeds, no better than A
  alone, because L's first designs were all infeasible full-core probes.
- **Pilot v2 as a protocol.** It lowered the spread of L's results on Dh, but the confirmatory series showed that, with
  the same compact feedback for every arm, L alone is about as stable.
