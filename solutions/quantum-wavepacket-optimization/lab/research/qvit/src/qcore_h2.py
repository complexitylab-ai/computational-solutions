"""
QVIT-H2: damped Heller packet + decoherence-driven collapse (PROTOCOL.md, Amendment 3).

Shape modes: Heller chirp as in qcore_h, but the carried momentum is traceless (shape only).
Scale (breathing mode): decoherence and collapse. Phase momentum of the centre
    z_t = sqrt(N_eff) * Sigma^-1/2 (mu_{t+1} - mu_t)          (~ N(0, I) when selection is random)
    p   <- (1 - c_p) p + sqrt(c_p (2 - c_p)) z_t,  c_p = (N_eff + 2) / (d + N_eff + 5)
    coherence kappa = |p|^2 / d - 1    (zero mean for a random walk; > 0 coherent motion; < 0 decoherent)
    Sigma <- Sigma * exp(clip(c_p * kappa, -0.5, 0.5))         (coherent: expand; decoherent: collapse)
Functionally this is the role CSA plays in CMA-ES (consistency of successive steps); here it is formulated as the
coherence of the packet's phase momentum. Restarts IPOP-style; "full2" adds excitations Q1 and the energy-gap stop.
"""
import math
import os
import time
from datetime import datetime, timezone

import numpy as np

from complexitylab import runner
from complexitylab.analysis.measures import TARGETS
from complexitylab.benchmarks import bbob
from qiopt import experiment as E
import qcore as Q
import qcore_h as H

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = [os.path.join(HERE, f) for f in ("qcore_h2.py", "qcore_h.py", "qcore.py")]
VARIANTS = {"heller2": (False, False), "full2": (True, True), "full3": (True, False)}   # (excitations, energy-gap stop)


def task(variant, fid, d, inst, budget_multiplier=10000):
    maxevals = int(budget_multiplier * d)
    seed = E.seed_of(fid, d, inst)
    identity = {
        "algorithm": {"name": "qcore_h2.QVIT-H2 (Heller shape chirp + decoherence collapse)", "variant": variant,
                      "c_max": H.C_MAX, "pi_clip": H.PI_CLIP, "gap_fraction": H.GAP_FRACTION, "restarts": "IPOP-style"},
        "problem": {"suite": "bbob", "function": fid, "dimension": d, "instance": inst},
        "budget": {"max_evaluations": maxevals, "stop": "f - f_opt <= 1e-8",
                   "targets": "f_opt + 10^k, k = 2, 1.8, ..., -8"},
        "seed": seed,
        "code": {"sources": runner.sha256_files(SOURCES),
                 "benchmark_library": E.code_identity()["benchmark_library"],
                 "shared_computation_modules": E.code_identity()["shared_computation_modules"]},
        "environment": runner.environment(packages=("numpy", "numba", "llvmlite", "scipy")),
    }
    return {"identity": identity, "payload": (variant, fid, d, inst, maxevals, seed)}


def update(mu, Sigma, Pi, p, X, F, d):
    lam = X.shape[0]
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
    # shape: Heller chirp with traceless carried momentum
    L = H.sym_fun(Wm @ Sig_p @ Wm, lambda s: np.log(np.maximum(s, 1e-300)))
    g = min(1.0, 2.0 * math.sqrt(c))
    if Pi is None:
        carry = np.zeros((d, d))
    else:
        carry = H.sym_fun(Pi, lambda s: np.clip(s, -H.PI_CLIP, H.PI_CLIP))
        carry = carry - (np.trace(carry) / d) * np.eye(d)
    Pi_new = L + (1.0 - g) * carry
    Sig = Wp @ H.sym_fun(Pi_new, np.exp) @ Wp
    # scale: decoherence / collapse from the phase momentum of the centre
    c_p = (neff + 2.0) / (d + neff + 5.0)
    z = math.sqrt(neff) * (Wm @ (mu_new - mu))
    p = (1.0 - c_p) * p + math.sqrt(c_p * (2.0 - c_p)) * z
    kappa = float(p @ p) / d - 1.0
    Sig = Sig * math.exp(min(H.PI_CLIP, max(-H.PI_CLIP, c_p * kappa)))
    return mu_new, 0.5 * (Sig + Sig.T), Pi_new, p


def worker(payload):
    variant, fid, d, inst, maxevals, seed = payload
    full, gapstop = VARIANTS[variant]
    t0 = time.process_time()
    rng = np.random.default_rng(seed)
    xrng = np.random.default_rng([seed, 31])
    hit = np.full(TARGETS.shape[0], -1, dtype=np.int64)
    k, evals, best = 0, 0, math.inf
    xbest = None
    stats = np.array([1.0, 2.0, 1.0, 2.0])
    credit = 0.0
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
                    record(X[i], F[i])
                if n < lam:
                    break
                gen += 1
                fb = float(F.min())
                if fb < rbest:
                    rbest, rbest_gen = fb, gen
                hist.append(fb)
                mu, Sigma, Pi, p = update(mu, Sigma, Pi, p, X, F, d)
                if full:
                    credit += lam * Q.SHARE / (1.0 - Q.SHARE)
                    eig = None
                    while credit >= 1.0 and evals < maxevals and k < TARGETS.shape[0]:
                        credit -= 1.0
                        rn, rc = stats[0] / stats[1], stats[2] / stats[3]
                        tot = rn + rc
                        pn = Q.p_natural(0.0 if tot <= 0.0 else (rn - rc) / tot, Q.BETA, Q.GAMMA_TL)
                        natural = xrng.random() < pn
                        if natural and eig is None:
                            eig = np.linalg.eigh(Sigma)
                        xn = Q.excitation(xbest, d, xrng, natural, Sigma, eig)
                        fx = P(xn); evals += 1
                        s = 1.0 if record(xn, fx) else 0.0
                        jj = 0 if natural else 2
                        stats[jj] = Q.FORGET * stats[jj] + s; stats[jj + 1] = Q.FORGET * stats[jj + 1] + 1.0
                ev = np.linalg.eigvalsh(Sigma)
                if math.sqrt(max(ev[-1], 0.0)) < 2e-11:
                    reason = "tolx"; break
                if ev[0] <= 0.0 or ev[-1] / ev[0] > 1e14:
                    reason = "condition"; break
                if len(hist) > G and max(max(hist[-G:]) - min(hist[-G:]), float(F.max() - F.min())) < 1e-12:
                    reason = "tolfun"; break
                if gen - rbest_gen > tolstag:
                    reason = "stagnation"; break
                if gapstop and gen > G:
                    gap = rbest - best
                    if gap > 0.0 and float(F.max() - F.min()) < H.GAP_FRACTION * gap:
                        reason = "energy gap"; break
            packets.append({"lambda": lam, "generations": gen, "evaluations": evals - start, "stop": reason})
            lam *= 2
        err = best - P.fopt
    return ({"hits": hit, "final_error": float(err), "evaluations": int(evals)},
            {"cpu_seconds": time.process_time() - t0, "finished_utc": datetime.now(timezone.utc).isoformat(),
             "packets": packets})
