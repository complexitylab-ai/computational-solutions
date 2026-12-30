"""Run from the research folder: python3 src/v3_next.py <t> <arm>: evaluate the newest unevaluated reply of that run; prints status line and next message."""
import sys, os, subprocess, json
t, arm = sys.argv[1], sys.argv[2]
n = max(int(f.split("_r")[1].split(".")[0]) for f in os.listdir("transcripts/rounds4") if f.startswith(f"t{t}_{arm}_r") and f.endswith(".json"))
fn = f"transcripts/rounds4/t{t}_{arm}_r{n}.json"
if os.path.exists(f"transcripts/rounds4/t{t}_{arm}_r{n}_results.txt"): print("already evaluated", fn); sys.exit()
p = subprocess.run(["python3", "src/fusion3.py", "step", t, arm, fn], capture_output=True, text=True)
if p.returncode: print("ERROR", p.stderr[-800:]); sys.exit(1)
h = [json.loads(l) for l in open(f"results/v3_t{t}_{arm}.jsonl")]
best = min(x["obj"] for x in h); print(f"t{t}{arm} r{n} done: {len(h)} evals, best {best:.4f}", p.stderr.strip()[-200:])
if n < 5:
    print(f"MSG: Round {n} results are in {os.path.abspath("transcripts/rounds4")}/t{t}_{arm}_r{n}_results.txt. Read that file only, then write your complete round-{n+1} reply (reasoning note + JSON block) to {os.path.abspath("transcripts/rounds4")}/t{t}_{arm}_r{n+1}.json with the Write tool. No other files, no code. Then reply: written.")
