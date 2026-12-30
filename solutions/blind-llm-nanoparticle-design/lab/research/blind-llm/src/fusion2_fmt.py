def line_compact(name, r):
    d = r["dE"]; w = sorted(d.items(), key=lambda kv: kv[1])[:3]; nf = sum(v <= 0.05 for v in d.values())
    md = f"{min(d.values()):+.3f}" if d else "none"
    return (f"{name}: obj {r['obj']:.4f} | M0 fraction {r['pt_frac']:.3f} | surface M0 {r['surf_pt']:.2f} | "
            f"strain {r['strain']*100:+.2f}% | feasible {r['feasible']} | tested pairs {len(d)}, failed {nf} | min dE {md} | "
            f"weakest {{{', '.join(f'{k!r}: {v:.3f}' for k, v in w)}}}")
