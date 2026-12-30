"""Evaluate every reply file in rounds4 that has no results yet; print one line per run."""
import os, re, subprocess
done = []
for f in sorted(os.listdir("transcripts/rounds4")):
    m = re.fullmatch(r"t(\d+)_([LFR])_r(\d)\.json", f)
    if m and not os.path.exists(f"transcripts/rounds4/{f[:-5]}_results.txt"):
        out = subprocess.run(["python3", "src/v3_next.py", m[1], m[2]], capture_output=True, text=True).stdout.strip()
        print(out.splitlines()[0] if out else f"? {f}")
