"""
QVIT-H9 = QVIT-H7 + ensemble-dependent decoherence (PROTOCOL.md, Amendment 9): the collapse/expansion rate of the
scale is divided by D = 1 + 2 max(0, sqrt(N_eff / d) - 1) (self-averaging of the coherence measurement in a large
ensemble; functionally the role of the CSA damping term). Unchanged for N_eff <= d.
Base: QVIT-H2 "full3" (fixed share 0.2) + median-stagnation restart criterion.
Median stagnation (as pycma tolstagnation): with history length Hn = 120 + ceil(30 d / lambda) of per-generation best
values, the packet stops if the median of the last 20% is not lower than the median of the first 20% of that window.
Two-level system (packet channel, excited channel): success rates r_pk, r_ex = forgotten fractions of evaluations of
each channel that improve the run's best point (forgetting 0.99 per evaluation of that channel, start 1/2 as V4);
energies E_c = -r_c / (r_pk + r_ex); thermal population p_ex = rho_22 of exp(-beta H) with the same beta, Gamma as the
basis selector (range [0.1, 0.9]); excitation share = 0.45 * p_ex in [0.045, 0.405] (0.225 at equal rates).
"""
import math, os, time
from datetime import datetime, timezone
import numpy as np
from complexitylab import runner
from complexitylab.analysis.measures import TARGETS
from complexitylab.benchmarks import bbob
from qiopt import experiment as E
import qcore as Q
import qcore_h as H
import qcore_h2 as H2

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = [os.path.join(HERE, f) for f in ("qcore_abl.py", "qcore_h2.py", "qcore_h.py", "qcore.py")]
SHARE_MAX = 0.45
VARIANTS = {"V0": (False, True, True, True), "V1_rank": (True, True, True, True), "V2_nochirp": (False, False, True, True),
            "V3_nomedian": (False, True, False, True), "V4_noexc": (False, True, True, False)}   # (rank weights, chirp, median stop, excitations)


def update9(mu, Sigma, Pi, p, X, F, d, rank_w=False, chirp=True):
    """H2.update with the scale step divided by the ensemble damping D."""
    lam = X.shape[0]
    if rank_w:                                   # positive log-rank weights (CMA-ES style) instead of Boltzmann
        mu_ = lam // 2
        wr = math.log((lam + 1) / 2.0) - np.log(np.arange(1, mu_ + 1)); wr /= wr.sum()
        w = np.zeros(lam); w[np.argsort(F, kind="stable")[:mu_]] = wr
        neff = 1.0 / float(np.sum(wr * wr))
    else:
        w, neff = Q.boltzmann_weights(F, max(1.0 + 1e-9, Q.NEFF_FRACTION * lam))
    c = min(H.C_MAX, 2.0 * neff / ((d + 2.0) ** 2 + neff))
    Y = X - mu
    S = (Y * w[:, None]).T @ Y
    Sig_p = (1.0 - c) * Sigma + c * S
    Sig_p = 0.5 * (Sig_p + Sig_p.T)
    mu_new = w @ X
    v, V = np.linalg.eigh(Sigma)
    v = np.maximum(v, 1e-300)
    Wm = (V / np.sqrt(v)) @ V.T
    Wp = (V * np.sqrt(v)) @ V.T
    L = H.sym_fun(Wm @ Sig_p @ Wm, lambda s: np.log(np.maximum(s, 1e-300)))
    g = min(1.0, 2.0 * math.sqrt(c)) if chirp else 1.0
    if Pi is None:
        carry = np.zeros((d, d))
    else:
        carry = H.sym_fun(Pi, lambda s: np.clip(s, -H.PI_CLIP, H.PI_CLIP))
        carry = carry - (np.trace(carry) / d) * np.eye(d)
    Pi_new = L + (1.0 - g) * carry
    Sig = Wp @ H.sym_fun(Pi_new, np.exp) @ Wp
    c_p = (neff + 2.0) / (d + neff + 5.0)
    z = math.sqrt(neff) * (Wm @ (mu_new - mu))
    p = (1.0 - c_p) * p + math.sqrt(c_p * (2.0 - c_p)) * z
    kappa = float(p @ p) / d - 1.0
    D = 1.0 + 2.0 * max(0.0, math.sqrt(neff / d) - 1.0)
    Sig = Sig * math.exp(min(H.PI_CLIP, max(-H.PI_CLIP, c_p * kappa / D)))
    return mu_new, 0.5 * (Sig + Sig.T), Pi_new, p


def task(fid, d, inst, budget_multiplier=10000, variant='V0'):
    maxevals = int(budget_multiplier * d)
    seed = E.seed_of(fid, d, inst)
    identity = {
        "algorithm": {"name": "qcore_abl (H9 ablation)", "variant": variant, "share": Q.SHARE,
                      "restarts": "IPOP-style"},
        "problem": {"suite": "bbob", "function": fid, "dimension": d, "instance": inst},
        "budget": {"max_evaluations": maxevals, "stop": "f - f_opt <= 1e-8", "targets": "f_opt + 10^k, k = 2, 1.8, ..., -8"},
        "seed": seed,
        "code": {"sources": runner.sha256_files(SOURCES), "benchmark_library": E.code_identity()["benchmark_library"],
                 "shared_computation_modules": E.code_identity()["shared_computation_modules"]},
        "environment": runner.environment(packages=("numpy", "numba", "llvmlite", "scipy")),
    }
    return {"identity": identity, "payload": (fid, d, inst, maxevals, seed, variant)}


def worker(payload):
    fid, d, inst, maxevals, seed, variant = payload
    rank_w, chirp, median, exc = VARIANTS[variant]
    t0 = time.process_time()
    rng = np.random.default_rng(seed)
    xrng = np.random.default_rng([seed, 31])
    hit = np.full(TARGETS.shape[0], -1, dtype=np.int64)
    k, evals, best = 0, 0, math.inf
    xbest = None
    stats = np.array([1.0, 2.0, 1.0, 2.0])          # basis selector (as Q1)
    chan = np.array([1.0, 2.0, 1.0, 2.0])           # packet successes, packet count, excited successes, excited count
    credit = 0.0
    share_sum, share_n = 0.0, 0
    lam = 4 + int(3 * math.log(d))
    packets = []
    with bbob.Problem(fid, d, inst) as P:

        def record(x, fx):
            nonlocal best, xbest, k
            if fx < best:
                best = fx
                xbest = np.array(x, dtype=float)
                while k < TARGETS.shape[0] and best - P.fopt <= TARGETS[k]:
                    hit[k] = evals
                    k += 1
                return True
            return False

        while evals < maxevals and k < TARGETS.shape[0]:
            mu = rng.uniform(-4, 4, d)
            srng = np.random.default_rng(int(rng.integers(1, 2 ** 31 - 1)))
            Sigma = 4.0 * np.eye(d)
            Pi, p = None, np.zeros(d)
            hist = []
            G = 10 + int(math.ceil(30.0 * d / lam))
            tolstag = int(100 + 100 * d ** 1.5 / lam)
            rbest, rbest_gen, gen = math.inf, 0, 0
            start, reason = evals, "budget"
            while evals < maxevals and k < TARGETS.shape[0]:
                vals, vecs = np.linalg.eigh(Sigma)
                vals = np.maximum(vals, 1e-300)
                X = mu + (srng.standard_normal((lam, d)) * np.sqrt(vals)) @ vecs.T
                F = np.empty(lam)
                n = 0
                for i in range(lam):
                    if evals >= maxevals or k >= TARGETS.shape[0]:
                        break
                    F[i] = P(X[i]); evals += 1; n += 1
                    s = 1.0 if record(X[i], F[i]) else 0.0
                    chan[0] = Q.FORGET * chan[0] + s; chan[1] = Q.FORGET * chan[1] + 1.0
                if n < lam:
                    break
                gen += 1
                fb = float(F.min())
                if fb < rbest:
                    rbest, rbest_gen = fb, gen
                hist.append(fb)
                mu, Sigma, Pi, p = update9(mu, Sigma, Pi, p, X, F, d, rank_w, chirp)
                rp, re = chan[0] / chan[1], chan[2] / chan[3]
                tot = rp + re
                p_ex = Q.p_natural(0.0 if tot <= 0.0 else (re - rp) / tot, Q.BETA, Q.GAMMA_TL)
                share = Q.SHARE if exc else 0.0
                share_sum += share; share_n += 1
                credit += lam * share / (1.0 - share)
                eig = None
                while credit >= 1.0 and evals < maxevals and k < TARGETS.shape[0]:
                    credit -= 1.0
                    rn, rc = stats[0] / stats[1], stats[2] / stats[3]
                    t2 = rn + rc
                    pn = Q.p_natural(0.0 if t2 <= 0.0 else (rn - rc) / t2, Q.BETA, Q.GAMMA_TL)
                    natural = xrng.random() < pn
                    if natural and eig is None:
                        eig = np.linalg.eigh(Sigma)
                    xn = Q.excitation(xbest, d, xrng, natural, Sigma, eig)
                    fx = P(xn); evals += 1
                    s = 1.0 if record(xn, fx) else 0.0
                    jj = 0 if natural else 2
                    stats[jj] = Q.FORGET * stats[jj] + s; stats[jj + 1] = Q.FORGET * stats[jj + 1] + 1.0
                    chan[2] = Q.FORGET * chan[2] + s; chan[3] = Q.FORGET * chan[3] + 1.0
                ev = np.linalg.eigvalsh(Sigma)
                if math.sqrt(max(ev[-1], 0.0)) < 2e-11:
                    reason = "tolx"; break
                if ev[0] <= 0.0 or ev[-1] / ev[0] > 1e14:
                    reason = "condition"; break
                if len(hist) > G and max(max(hist[-G:]) - min(hist[-G:]), float(F.max() - F.min())) < 1e-12:
                    reason = "tolfun"; break
                if gen - rbest_gen > tolstag:
                    reason = "stagnation"; break
                Hn = 120 + int(math.ceil(30.0 * d / lam))
                if median and len(hist) > Hn:
                    w5 = max(1, Hn // 5)
                    if np.median(hist[-w5:]) >= np.median(hist[-Hn:-Hn + w5]):
                        reason = "median stagnation"; break
            packets.append({"lambda": lam, "generations": gen, "evaluations": evals - start, "stop": reason})
            lam *= 2
        err = best - P.fopt
    return ({"hits": hit, "final_error": float(err), "evaluations": int(evals)},
            {"cpu_seconds": time.process_time() - t0, "finished_utc": datetime.now(timezone.utc).isoformat(),
             "packets": packets, "mean_share": share_sum / max(share_n, 1)})
