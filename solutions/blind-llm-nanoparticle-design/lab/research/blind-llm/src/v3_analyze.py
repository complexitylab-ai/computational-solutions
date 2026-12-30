"""Pre-registered analysis of v3 (PROTOCOL_V3.md)."""
import json, numpy as np
from math import comb
fin = {}; who = {}
for t in range(1, 6):
    for a in "LFR":
        h = [json.loads(l) for l in open(f"results/v3_t{t}_{a}.jsonl")]
        assert len(h) == 50, (t, a, len(h))
        b = min(h, key=lambda r: r["obj"]); fin[t, a] = b["obj"]; who[t, a] = (b.get("who"), b["round"], b["name"])
rows = [(t, fin[t, "L"], fin[t, "F"], fin[t, "R"]) for t in range(1, 6)]
print("triple   L       F       R      g=L-F   h=R-F   best-by(F)")
for t, l, f, r in rows: print(f"t{t}   {l:.4f}  {f:.4f}  {r:.4f}  {l-f:+.4f} {r-f:+.4f}  {who[t,'F']}")
g = np.array([l - f for _, l, f, _ in rows]); h = np.array([r - f for _, _, f, r in rows])
def boot(x, B=20000, s=0):
    rng = np.random.default_rng(s); m = rng.choice(x, (B, len(x))).mean(1); return np.percentile(m, [5, 95])
def sign_p(k, n=5): return sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n
out = {}
for nm, x in (("H1 F vs L", g), ("H2 F vs R", h)):
    k = int((x > 0).sum()); go = x.mean() >= 0.02 and k >= 4
    print(f"{nm}: mean gain {x.mean():+.4f}, wins {k}/5, sign-test p {sign_p(k):.3f}, 90% boot CI {boot(x).round(4)} -> {'GO' if go else 'NO-GO'}")
    out[nm] = dict(gains=x.round(4).tolist(), mean=float(x.mean()), wins=k, p=sign_p(k), ci=boot(x).tolist(), go=bool(go))
for a in "LFR":
    v = [fin[t, a] for t in range(1, 6)]
    print(f"arm {a}: median {np.median(v):.4f}, range {min(v):.4f}-{max(v):.4f} (spread {max(v)-min(v):.4f}), sd {np.std(v, ddof=1):.4f}, runs < 0.677: {sum(x < 0.677 for x in v)}/5")
json.dump({"final": {f"t{t}{a}": fin[t, a] for (t, a) in fin}, "best_by": {f"t{t}{a}": who[t, a] for (t, a) in who}, "tests": out}, open("results/v3_summary.json", "w"), indent=1)
