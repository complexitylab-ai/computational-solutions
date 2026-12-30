"""Apply the GATE.md rule to the results present in results/ (partial results are reported as partial)."""
import json, glob, numpy as np
out = {}
for shape in ["Ih", "Dh", "TO"]:
    c = json.load(open(f"results/{shape}_concepts.json")); floor = c["meta"]["floor"]
    best_concept = min(v["obj"] for v in c["concepts"].values())
    runs = {m: [json.load(open(f)) for f in sorted(glob.glob(f"results/{shape}_{m}_50_*.json"))] for m in ["sur", "tpe"]}
    refs = [json.load(open(f)) for f in sorted(glob.glob(f"results/{shape}_ref_300_*.json"))]
    allbest = [r["best"]["obj"] for m in runs for r in runs[m]] + [r["best"]["obj"] for r in refs]
    if not allbest: continue
    ref = min([v for v in allbest if v < 1] or [np.nan])
    row = {"floor": floor, "reference_best": ref, "n_ref_runs": len(refs), "best_concept": best_concept}
    for m, rr in runs.items():
        v = np.array([r["best"]["obj"] for r in rr])
        if len(v): row[m] = {"n": len(v), "median": float(np.median(v)), "infeasible": int((v >= 1).sum()), "per_seed": np.round(np.sort(v), 4).tolist(),
                             "median_at_30": float(np.median([r["curve"]["30"] for r in rr]))}
    ms = {m: row[m]["median"] for m in ["sur", "tpe"] if m in row}
    if ms:
        strong = min(ms, key=ms.get); s = row[strong]; thr = max(0.04, 0.1 * (1 - floor))
        a = s["infeasible"] >= 3; b = (s["median"] - ref) >= thr if np.isfinite(ref) else False
        concept_ok = best_concept >= s["median"]
        row["gate"] = {"strong_A": strong, "a_infeasible>=3": a, "b_median_gap": float(s["median"] - ref), "b_threshold": thr,
                       "b_pass": bool(b), "concepts_not_better": bool(concept_ok), "shape_passes": bool((a or b) and concept_ok),
                       "complete": s["n"] == 10 and len(refs) == 2}
    out[shape] = row
    print(shape, json.dumps(row, indent=None, default=float))
passes = sum(1 for r in out.values() if r.get("gate", {}).get("shape_passes"))
complete = all(r.get("gate", {}).get("complete") for r in out.values()) and len(out) == 3
print(f"shapes passing: {passes}/3; task {'PASSES' if passes >= 2 else 'does not pass'}{'' if complete else ' (PARTIAL results)'}")
json.dump(out, open("gate_result.json", "w"), indent=1, default=float)
