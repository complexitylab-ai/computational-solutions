"""
QVIT: quantum-variational imaginary-time optimizer (see PROTOCOL.md).

State: Gaussian wave packet, |psi|^2 = N(mu, Sigma). One generation = one split-operator (Trotter) step of
imaginary-time evolution under H = -kappa grad^T M grad + f(x), projected on Gaussian states:

  potential step  exp(-dtau f) acts on the amplitude, so samples are reweighted with w_i ~ exp(-2 dtau f_i);
                  dtau is chosen so that the effective sample size equals 0.3*lambda (adaptive imaginary-time step).
  projection      McLachlan variational principle = natural gradient at the current state (real Gaussian states:
                  metric = Fisher information / 4):
                  mu <- sum w_i x_i,   Sigma <- (1 - c) Sigma + c sum w_i (x_i - mu_old)(x_i - mu_old)^T,
                  c = 2 N_eff / ((d + 2)^2 + N_eff). A convex combination with the positive definite Sigma keeps
                  Sigma positive definite although the sample term has rank <= lambda - 1.
  kinetic step    exact for Gaussian packets: Sigma <- Sigma + kappa dtau M. kappa follows the potential spread
                  (kappa ~ spread of f, dtau ~ 1/spread), so gamma = kappa dtau is constant, gamma = c/4, and
                  kappa -> 0 as the packet converges (adiabatic limit).
                  K0: no kinetic term; KI: M = (Tr Sigma / d) I (isotropic mass); KS: M = Sigma (mass tensor from
                  the packet geometry), i.e. Sigma <- (1 + gamma) Sigma.
Restarts (classical engineering, as in IPOP): new packet at U[-4, 4]^d with Sigma = 4 I, population doubled.
Optional excitations (stage 2): the Q1 mechanism of Step 3A (mixed state of delta wells, thermal two-level basis
choice), share 0.2 of the budget, base = best point of the run, widths and orbitals from Sigma.
"""
import math
import os
import time
from datetime import datetime, timezone

import numpy as np
from scipy.optimize import brentq

from complexitylab import runner
from complexitylab.analysis.measures import TARGETS
from complexitylab.benchmarks import bbob
from qiopt import experiment as E

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = [os.path.join(HERE, "qcore.py")]
KINETIC = {"K0": 0, "KI": 1, "KS": 2}
NEFF_FRACTION = 0.3
GAMMA_OVER_C = 0.25
# excitations (Q1 of Step 3A)
R_HALF = 5.0
M_CUM = (0.60, 0.88)
SHARE = 0.2
FORGET = 0.99
BETA = 2.0 * math.log(9.0)


def p_natural(delta, beta, gamma):
    om = math.sqrt(0.25 * delta * delta + gamma * gamma)
    return 0.5 if om == 0.0 else 0.5 + math.tanh(beta * om) * (0.5 * delta) / (2.0 * om)


GAMMA_TL = brentq(lambda g: p_natural(1.0, BETA, g) - 0.9, 1e-9, 5.0, xtol=1e-14)


def task(kinetic, excitations, fid, d, inst, budget_multiplier=10000):
    maxevals = int(budget_multiplier * d)
    seed = E.seed_of(fid, d, inst)
    identity = {
        "algorithm": {"name": "qcore.QVIT (imaginary-time Gaussian packet, split-operator)", "kinetic": kinetic,
                      "excitations": bool(excitations), "neff_fraction": NEFF_FRACTION, "gamma_over_c": GAMMA_OVER_C,
                      "restarts": "U[-4,4]^d, Sigma = 4 I, lambda = 4 + floor(3 ln d) doubled"},
        "problem": {"suite": "bbob", "function": fid, "dimension": d, "instance": inst},
        "budget": {"max_evaluations": maxevals, "stop": "f - f_opt <= 1e-8",
                   "targets": "f_opt + 10^k, k = 2, 1.8, ..., -8"},
        "seed": seed,
        "code": {"sources": runner.sha256_files(SOURCES),
                 "benchmark_library": E.code_identity()["benchmark_library"],
                 "shared_computation_modules": E.code_identity()["shared_computation_modules"]},
        "environment": runner.environment(packages=("numpy", "numba", "llvmlite", "scipy")),
    }
    return {"identity": identity, "payload": (kinetic, bool(excitations), fid, d, inst, maxevals, seed)}


def boltzmann_weights(F, target):
    """w ~ exp(-b (F - min F)/range); b by bisection on log scale so that 1/sum w^2 = target. Returns (w, neff)."""
    n = F.size
    Fs = F - F.min()
    rng_ = Fs.max()
    if not rng_ > 0.0:
        return np.full(n, 1.0 / n), float(n)
    Fn = Fs / rng_
    lo, hi = -10.0, 10.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        w = np.exp(-math.exp(mid) * Fn); w /= w.sum()
        if 1.0 / np.sum(w * w) > target:
            lo = mid
        else:
            hi = mid
    w = np.exp(-math.exp(hi) * Fn); w /= w.sum()
    return w, 1.0 / float(np.sum(w * w))


def generation_update(mu, Sigma, X, F, d, kinetic_id):
    """Potential step + McLachlan projection + kinetic step. Returns (mu, Sigma, c, neff)."""
    lam = X.shape[0]
    w, neff = boltzmann_weights(F, max(1.0 + 1e-9, NEFF_FRACTION * lam))
    c = 2.0 * neff / ((d + 2.0) ** 2 + neff)
    Y = X - mu
    S = (Y * w[:, None]).T @ Y
    mu_new = w @ X
    Sig = (1.0 - c) * Sigma + c * S
    g = GAMMA_OVER_C * c
    if kinetic_id == 1:
        Sig = Sig + g * (np.trace(Sig) / d) * np.eye(d)
    elif kinetic_id == 2:
        Sig = (1.0 + g) * Sig
    return mu_new, 0.5 * (Sig + Sig.T), c, neff


def excitation(xb, d, rng, natural, Sigma, eig):
    um = rng.random()
    m = min(1 if um < M_CUM[0] else (2 if um < M_CUM[1] else 3), d)
    modes = rng.choice(d, size=m, replace=False)
    x = xb.copy()
    for k in modes:
        if natural:
            w = math.sqrt(max(eig[0][k], 0.0)); e = eig[1][:, k]
        else:
            w = math.sqrt(max(Sigma[k, k], 0.0)); e = None
        w = max(w, 1e-300)
        lo, hi = (w, R_HALF) if w < R_HALF else (R_HALF, w)
        a = math.exp(rng.uniform(math.log(lo), math.log(hi)))
        u = 1.0 - rng.random()
        step = (1.0 if rng.random() < 0.5 else -1.0) * a * math.log(1.0 / u)
        if natural:
            x += step * e
        else:
            x[k] += step
    np.clip(x, -R_HALF, R_HALF, out=x)
    return x


def worker(payload):
    kinetic, exc, fid, d, inst, maxevals, seed = payload
    kid = KINETIC[kinetic]
    t0 = time.process_time()
    rng = np.random.default_rng(seed)
    xrng = np.random.default_rng([seed, 31])
    hit = np.full(TARGETS.shape[0], -1, dtype=np.int64)
    k, evals, best = 0, 0, math.inf
    xbest = None
    stats = np.array([1.0, 2.0, 1.0, 2.0])
    credit = 0.0
    n_exc = n_succ = restarts = 0
    lam = 4 + int(3 * math.log(d))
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
            hist = []
            G = 10 + int(math.ceil(30.0 * d / lam))
            tolstag = int(100 + 100 * d ** 1.5 / lam)
            rbest, rbest_gen, gen = math.inf, 0, 0
            restarts += 1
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
                mu, Sigma, c, neff = generation_update(mu, Sigma, X, F, d, kid)
                if exc:
                    credit += lam * SHARE / (1.0 - SHARE)
                    eig = None
                    while credit >= 1.0 and evals < maxevals and k < TARGETS.shape[0]:
                        credit -= 1.0
                        rn, rc = stats[0] / stats[1], stats[2] / stats[3]
                        tot = rn + rc
                        pn = p_natural(0.0 if tot <= 0.0 else (rn - rc) / tot, BETA, GAMMA_TL)
                        natural = xrng.random() < pn
                        if natural and eig is None:
                            eig = np.linalg.eigh(Sigma)
                        xn = excitation(xbest, d, xrng, natural, Sigma, eig)
                        fx = P(xn); evals += 1
                        s = 1.0 if record(xn, fx) else 0.0
                        j = 0 if natural else 2
                        stats[j] = FORGET * stats[j] + s; stats[j + 1] = FORGET * stats[j + 1] + 1.0
                        n_exc += 1; n_succ += int(s)
                # restart criteria (classical engineering)
                ev = np.linalg.eigvalsh(Sigma)
                if math.sqrt(max(ev[-1], 0.0)) < 2e-11:
                    break
                if ev[0] <= 0.0 or ev[-1] / ev[0] > 1e14:
                    break
                if len(hist) > G and max(max(hist[-G:]) - min(hist[-G:]), float(F.max() - F.min())) < 1e-12:
                    break
                if gen - rbest_gen > tolstag:
                    break
            lam *= 2
        err = best - P.fopt
    return ({"hits": hit, "final_error": float(err), "evaluations": int(evals)},
            {"cpu_seconds": time.process_time() - t0, "finished_utc": datetime.now(timezone.utc).isoformat(),
             "restarts": restarts, "excitations": n_exc, "excitation_successes": n_succ})
