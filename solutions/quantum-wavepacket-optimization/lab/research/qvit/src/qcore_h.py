"""
QVIT-H: damped Heller packet (PROTOCOL.md, Amendment 2).

Real Gaussian packet = pure imaginary time = overdamped (no memory). A thawed (complex) Gaussian carries the conjugate
momenta of its centre and of its width matrix (chirp). Damped complex-time evolution (i + gamma) H gives second-order,
damped dynamics. In the discrete scheme the imaginary-time (McLachlan) increment acts as the force:
  width (breathing + shape modes): L_t = logm(Sigma^-1/2 Sigma_proj Sigma^-1/2) is the whitened log-increment of the
      K0 projection; the chirp accumulates it, Pi_t = L_t + (1 - g) * clip(Pi_{t-1}), Sigma <- Sigma^1/2 expm(Pi_t) Sigma^1/2.
      Damping g = min(1, 2 sqrt(c)): critical damping of a mode with stiffness c (the projection rate); clip of the
      carried momentum to eigenvalues in [-0.5, 0.5] for safety. expm keeps Sigma positive definite.
  centre: the mean update has rate 1, so its critical damping 2 sqrt(1) >= 1 means no inertia (overdamped): mu <- sum w x.
Variants: "k0fix" (no momentum; QVIT-K0 with c <= 0.9), "heller" (momentum), both without excitations and with
IPOP-style restarts; "full" = heller + excitations Q1 + energy-gap stop (a packet worse than the run's best point
whose energy spread F.max - F.min is below 1% of that gap, after G generations, is stopped).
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

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = [os.path.join(HERE, "qcore_h.py"), os.path.join(HERE, "qcore.py")]
C_MAX = 0.9
PI_CLIP = 0.5
GAP_FRACTION = 0.01
VARIANTS = {"k0fix": (False, False), "heller": (True, False), "full": (True, True)}   # (momentum, excitations+gap)


def task(variant, fid, d, inst, budget_multiplier=10000):
    maxevals = int(budget_multiplier * d)
    seed = E.seed_of(fid, d, inst)
    identity = {
        "algorithm": {"name": "qcore_h.QVIT-H (damped Heller packet)", "variant": variant, "c_max": C_MAX,
                      "pi_clip": PI_CLIP, "gap_fraction": GAP_FRACTION, "neff_fraction": Q.NEFF_FRACTION,
                      "restarts": "IPOP-style"},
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


def sym_fun(A, fn):
    v, V = np.linalg.eigh(0.5 * (A + A.T))
    return (V * fn(v)) @ V.T


def update(mu, Sigma, Pi, X, F, d, momentum):
    lam = X.shape[0]
    w, neff = Q.boltzmann_weights(F, max(1.0 + 1e-9, Q.NEFF_FRACTION * lam))
    c = min(C_MAX, 2.0 * neff / ((d + 2.0) ** 2 + neff))
    Y = X - mu
    S = (Y * w[:, None]).T @ Y
    Sig_p = 0.5 * (((1.0 - c) * Sigma + c * S) + ((1.0 - c) * Sigma + c * S).T)
    mu_new = w @ X
    if not momentum:
        return mu_new, Sig_p, Pi
    v, V = np.linalg.eigh(Sigma)
    v = np.maximum(v, 1e-300)
    Wm = (V / np.sqrt(v)) @ V.T
    Wp = (V * np.sqrt(v)) @ V.T
    L = sym_fun(Wm @ Sig_p @ Wm, lambda s: np.log(np.maximum(s, 1e-300)))
    g = min(1.0, 2.0 * math.sqrt(c))
    carry = sym_fun(Pi, lambda s: np.clip(s, -PI_CLIP, PI_CLIP)) if Pi is not None else 0.0
    Pi_new = L + (1.0 - g) * carry
    Sig = Wp @ sym_fun(Pi_new, np.exp) @ Wp
    return mu_new, 0.5 * (Sig + Sig.T), Pi_new


def worker(payload):
    variant, fid, d, inst, maxevals, seed = payload
    momentum, full = VARIANTS[variant]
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
            Pi = None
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
                mu, Sigma, Pi = update(mu, Sigma, Pi, X, F, d, momentum)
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
                if full and gen > G:
                    gap = rbest - best
                    if gap > 0.0 and float(F.max() - F.min()) < GAP_FRACTION * gap:
                        reason = "energy gap"; break
            packets.append({"lambda": lam, "generations": gen, "evaluations": evals - start, "stop": reason})
            lam *= 2
        err = best - P.fopt
    return ({"hits": hit, "final_error": float(err), "evaluations": int(evals)},
            {"cpu_seconds": time.process_time() - t0, "finished_utc": datetime.now(timezone.utc).isoformat(),
             "packets": packets})
