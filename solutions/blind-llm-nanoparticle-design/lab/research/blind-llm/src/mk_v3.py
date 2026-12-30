"""Builds the v3 briefs (transcripts/prompts/v3_*.txt). Run from the research folder: python3 src/mk_v3.py r1 | branch <t>"""
import sys, subprocess
INTRO = ("You are a materials-design player in a blind optimization experiment. Do NOT use any tools (no code, no search, no files): "
         "reason only from the specification and the feedback you receive. Metal identities are hidden on purpose; do not guess them by name, "
         "infer their behaviour from the data. Each round, reply with a short reasoning note and the JSON block exactly as the specification requires.\n\nSPECIFICATION\n")
spec = subprocess.run(["python3", "src/pilot.py", "spec", "Dh"], capture_output=True, text=True).stdout
CORE = spec[:spec.find("Budget:")]
FB = ("objective, M0 fraction, surface M0 share, strain, feasibility, the number of tested and failed swap pairs, the minimum dE "
      "and the 3 weakest pairs with their dE")
R1 = (f"Budget: 50 evaluations in 5 rounds of 10 designs. After each round you receive, for every design: {FB}.\n"
      'Reply format for each round: a short note on your reasoning, then one JSON block:\n'
      '{"designs": [{"name": "...", "orbits": {"0": "M0", "1": "M3", ...}}, ...]}  (exactly 10 designs; every orbit 0..29 listed; repeated designs waste budget).\n\n'
      "Now propose round 1 (10 designs).")
L = (f"Budget: 50 evaluations in 5 rounds of 10 designs. Round 1 is already done; its results are below. After each round you receive, for every design: {FB}.\n"
     'Reply format for each round: a short note on your reasoning, then one JSON block:\n'
     '{"designs": [{"name": "...", "orbits": {"0": "M0", "1": "M3", ...}}, ...]}  (exactly 10 designs; every orbit 0..29 listed; unlisted orbits count as M0; repeated designs waste budget).')
FR = ("Budget: 50 evaluations in 5 rounds. Round 1 (your 10 designs) is already done; its results are below. In each of rounds 2, 3, 4, 5 you propose 6 designs; "
      "after yours, a partner algorithm A proposes 4 designs. A is a statistical surrogate (bootstrap ridge regression for strain and for every swap-pair dE, "
      "using features per orbit group and metal that you define) refitted on ALL results, which searches only inside the contract you give it. "
      f"After each round you receive, for every design of that round (A's designs with their non-M0 orbits): {FB}; plus A's summary: best feasible designs, "
      "best low-M0 near-misses (infeasible designs with less M0 than the best feasible one), regression coefficients, and the largest strain-model misses.\n"
      'Reply format for each round: a short reasoning note, then ONE JSON block:\n'
      '{"designs": [{"name": "...", "orbits": {"0": "M0", "1": "M3", ...}}, ...],\n'
      ' "contract": {"groups": [[orbit ids], ...], "allowed": {"<orbit id>": ["M0", "M3"], ...}, "pt_frac_max": 0.75, "interactions": [[group index, group index], ...]}}\n'
      "- designs: exactly 6; every orbit 0..29 listed (unlisted orbits count as M0); repeated designs waste budget.\n"
      "- groups: sets of orbits you believe behave alike; A's model uses, for each group, the fraction of its atoms of each metal (plus layer totals).\n"
      "- allowed: metals A may place on each orbit (orbits not listed: any metal). Surface orbits may always fall back to M0.\n"
      "- pt_frac_max: A may not propose designs whose M0 fraction exceeds this.\n"
      "- interactions: optional pairs of group indices whose joint effect A should model.\n"
      "Use A as you see fit: give it a region where precise combinatorial tuning pays off, and keep your own designs for hypotheses and structural jumps.")
if sys.argv[1] == "r1":
    for t in range(1, 11): open(f"transcripts/prompts/v3_t{t}_r1.txt", "w").write(INTRO + CORE + R1)
else:
    t = int(sys.argv[2]); res = open(f"transcripts/rounds4/t{t}_r1_results.txt").read()
    INTRO_B = INTRO.replace("Do NOT use any tools (no code, no search, no files): reason only from the specification and the feedback you receive.",
        "Use no tools except: Read, only on the files the orchestrator names, and Write, only to save your reply to the file it names. "
        "No code, no search, no other files. Reason only from the specification and the feedback you receive.")
    for arm, body, ask in (("L", L, "Now propose round 2 (10 designs)."), ("F", FR, "Now round 2: propose 6 designs and a contract."), ("R", FR, "Now round 2: propose 6 designs and a contract.")):
        open(f"transcripts/prompts/v3_t{t}_{arm}.txt", "w").write(INTRO_B + CORE + body + "\n\nROUND 1 (done), your designs and their results:\n" + res + "\n\n" + ask)
    print("written", t)
