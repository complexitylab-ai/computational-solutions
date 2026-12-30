# What each player sees (information parity) and how evaluations are counted

[Back to the technical report](README.md)

## Label maps (never shown to L)
Pilot runs (TO, Ih, the Dh pilot and protocol v2) used one fixed map:

| label shown to L | real metal |
|---|---|
| M0 | Pt (the active metal; L is told only that M0 should cover the surface) |
| M1 | Cu |
| M2 | Au |
| M3 | Ni |
| M4 | Pd |

This map is fixed in `pilot.py`, `fusion.py` and `fusion2.py` (`ANON`). In the confirmatory series v3, M0 = Pt
always and M1–M4 were permuted for every triple; the ten maps are in `protocol.md` (section 3) and in
`src/fusion3.py` (`PERM`).

## Evaluator (identical for every player)
- asap3 EMT, FIRE relaxation (fmax 0.02 eV/Å, ≤ 800 steps; non-convergence logged: 0 cases).
- Per design it returns: objective, Pt fraction, surface Pt share, surface strain vs a pure-Pt particle of the same shape,
  and dE of every swap test that the rules trigger, plus feasibility. One design = one evaluation, whoever proposes it.
- One evaluation is one relaxation of the particle plus one relaxation per triggered swap test (up to 27 on Dh), so
  the number of relaxations per evaluation depends on the design. Median relaxations per Dh run of 50 evaluations:
  L alone 1,106; L + A-surrogate 1,030; L + random 1,068; A-surrogate 513; A-TPE 996. The longer A runs used 2,237
  (surrogate, 300 evaluations) and about 7,600 (TPE, 500 evaluations).
- Surface rule (≥ 90 % Pt on the surface) is repaired deterministically before evaluation (`repair`), for every player.

## L (language model, fresh subagent, no tools, no code)
- Sees the neutral specification (`spec_<shape>.txt`): number of atoms; for each symmetry orbit its layer
  (surface / subsurface / deeper), coordination number, atom count and neighbouring orbits; the list of swap-test pairs;
  the rules and the objective; the budget.
- After each round: the evaluator outputs above for its designs (full list of dE per tested pair, or the compact form:
  number of tested/failed pairs, minimum dE and the 3 weakest pairs; the compact form is marked where used).
- Does not see metal names, radii, energies, or any code. Prompts: `transcripts/L_PROMPT.md`, `transcripts/prompts/`, round files.
- In v2 (Dh only) L additionally receives A's summary (best feasible designs, low-Pt near misses, regression
  coefficients on L's own orbit groups, largest strain-model misses) and A's designs with their orbit assignments.

Information boundary: L's brief lists, for every orbit, its layer, coordination number, size and neighbouring orbits.
A-sur uses the orbit identity, the layer and the surface coordination class, but not the neighbour graph; A-TPE uses
only the categorical choice per orbit. The comparison is between whole methods of solving the task, not between search
mechanisms with identical inputs.

## A (algorithms)
- **A-sur** (`pt3run.py: run_sur`): features = one-hot (orbit × element) + element share per layer + element share per
  surface coordination class; bootstrap ridge ensembles (K = 8) for strain and for each swap channel; probability of
  feasibility from ensemble mean and spread; simulated annealing on the surrogate (1200 steps, 4 starts); 10 random
  valid initial designs, then one design per evaluation. No physics templates.
- **A-tpe**: Optuna TPE, one categorical variable per orbit, same repair.
- A uses the same orbit decomposition (orbit, layer, coordination) but not the explicit neighbour graph; L gets the
  neighbour graph as text. Both get exactly the same evaluator outputs.
- In v2, A's features are built on L's orbit groups (fraction of each metal per group, optional group×group terms,
  plus layer totals); A searches only inside L's contract (allowed metals per orbit, Pt-fraction ceiling) and never
  repeats a design.

## Budget accounting
50 evaluations per run for every arm unless stated (references: 150 or 300). Every evaluation is counted, including
initial designs, L's probes and A's proposals. "Best-so-far at k" = best objective among the first k evaluations.

## Orchestrator remarks that L received (besides the evaluator output)
- Dh run 1 (control of v2 pair 1), with the round-1 results: "the orbit sizes do sum to 318 atoms; surface orbits hold
  182" — the second half is wrong (the surface holds 172). The v2 branch of this pair did not receive the remark.
- Dh run 2 (control of v2 pair 2), with the round-2 results: confirmation that L's own count (172) was right.
- Dh v2 pair 3, round 4: "reply with the reasoning note and the JSON block as plain text" (after an API formatting
  error of the subagent; its round-4 output was intact and used).
- Ih blind run 2 and Ih A<->L run 2 were stopped early (at 20 and 40 evaluations) because they had reached the
  analytic floor within 0.0004; their best-so-far values are reported at the point where they stopped.

## Confirmatory series v3 (protocol.md, section 3)
- Labels M1–M4 are permuted per triple (M0 = Pt always); the map is in `protocol.md` (section 3) and in `src/fusion3.py` (PERM).
- Round 1 of each triple: one fresh L agent, no tools, the neutral specification (`transcripts/prompts/v3_t*_r1.txt`, identical
  for all triples). The designs of triples 2–5 were transcribed by the orchestrator with `src/r1_transcribe.py`
  (all ten designs of each are regular core / subsurface / deep-layer patterns; triple 1 was saved verbatim).
- Branches (arms L, F, R): a fresh L agent per run. Channel change against v2: the brief, the per-round feedback and the
  reply are files. The agent may use Read only on the file it is pointed to and Write only on its reply file; no code.
  The notifications show 2 tool calls per round for every agent and round, except t5 arm F round 4 (3 calls).
- Arm R is blinded: its brief, feedback wording and summary are identical to arm F, including the sentence that A is a
  statistical surrogate; in R the 4 partner designs per round are drawn uniformly at random inside L's contract.
- No orchestrator remarks were sent to any v3 agent besides the file pointers (`transcripts/rounds4/agents.json` lists agent ids).
