"""
QPSO in the natural-orbital basis with quantum-inspired add-ons (Step 2, protocol revision 3; numba, official BBOB
functions through complexitylab).

Variants (protocol, Section 2). All use the δ-well kernel J(u) = log(1/u), arithmetic mbest, asynchronous gbest,
clipping as in Step 0 and a fixed alpha.

  LAYOUT_HISTORICAL = 0   canonical axes, ONE sign per particle; random block per particle fi (d), u (d), sign (1).
                          Bit-for-bit the Step 1 code path qiopt.qpso_family (base 'historical', kernel 'laplace').
                          N = 40: variant V1; N = 100: the historical QPSO of Step 0 (reference).
  LAYOUT_ORBITAL = 1      sign per coordinate; random block per particle basis choice (1), fi (d), u (d), sign (d)
                          (the NO-QPSO block of Step 1, so V2, V3 and V4 share common random numbers), with
      BASIS_CANONICAL = 0   V2: always the canonical axes (the basis-choice number is drawn and not used)
      BASIS_NATURAL = 1     V3: always the natural orbitals
      BASIS_ADAPTIVE = 2    V4 (NO-QPSO): natural orbitals with probability q, else canonical; q from success rates
                            with forgetting, clipped to [qmin, 1 - qmin]. Without add-ons bit-for-bit the Step 1
                            code path qiopt.qpso_family (base 'noqpso', kernel 'laplace').

Natural orbitals: eigenvectors B of S = sum_i (pbest_i - mbest)(pbest_i - mbest)^T, recomputed each iteration.

Add-ons (only with LAYOUT_ORBITAL). Their random numbers are drawn inside the iteration, and only when the add-on is
enabled, so a variant without add-ons keeps the stream of Step 1. An add-on and its classical control draw exactly
the same random numbers (common random numbers within a pair).

  E1 (e1 = 1 quantum, 2 classical control), probability p_e per move. The move uses the basis chosen for it (as
     in a regular move); attractor p_k as usual; new position z_k = p_k + L_k w_k with L_k = alpha |(x - mbest)_k|
     (times kappa if E3 is on). Draws: decision u; level n = 1 + floor(3 u); chi = chisquare(d + 2n); g = d standard
     normals. Quantum: w = sigma sqrt(chi) g / |g| (radius sigma chi_{d+2n}, uniform direction) - the uniform
     average over the d-dimensional isotropic-oscillator states with l = n, n_r = 0. Control: w = sigma
     sqrt((d + 2n)/d) g (isotropic Gaussian, same E[r^2] = sigma^2 (d + 2n)); chi is drawn and not used.
     sigma = ln 2 / 0.6745.
  E2 (e2 = 1 natural orbitals, 2 classical control: canonical axes), probability p_f per move. Only m orbitals
     (coordinates for the control) are updated by the δ-well rule, with the block's fi, u and sign of these
     orbitals; the others keep the particle's pbest. m = 1, 2, 3 with probabilities 0.60, 0.28, 0.12; the m
     orbitals are uniform without replacement (partial Fisher-Yates). The basis of an E2 move is fixed by e2, not
     by the adaptive choice.
  E3 (e3 = 1 kinetic R = hbar_t^2 / kappa^2, 2 entropy R = -T_t ln kappa, 3 R = 0), parameter e3_par = hbar_0 or
     T_0, decreasing linearly to 0 with the used evaluations. All jumps of a particle are multiplied by its half's
     width (kappa c or kappa / c, c = 1.3; random halves each iteration, Fisher-Yates over the particles). After
     a complete iteration: f~ = (f - median) / IQR of the iteration's N new values (IQR -> population standard
     deviation if IQR <= 1e-12 (1 + |median|); no update if that is also below the threshold); energy of a half =
     R(its width) + mean f~ of its particles; kappa is multiplied by c^(1/2) towards the half with the lower
     energy (no change on a tie) and clipped to [0.1, 10]. No extra evaluations.

  Precedence when several add-ons are on: E2 decision first; if E2 does not fire, the E1 decision; E3 scales every
  jump. Only regular moves (neither E1 nor E2) update the success statistics of the adaptive basis choice.

Budget, stopping and target bookkeeping exactly as in Step 1: all evaluations count, iterations run while a full
iteration fits in the budget, a run stops when f - f_opt <= 1e-8; hits = evaluation at which each of the 51
targets f_opt + 10^[2..-8] was first reached (-1 if never).
"""
import math

import numpy as np
from numba import njit

from complexitylab.analysis.measures import TARGETS, record_hits
from complexitylab.benchmarks.bbob import feval

LAYOUT_HISTORICAL = 0
LAYOUT_ORBITAL = 1
BASIS_CANONICAL = 0
BASIS_NATURAL = 1
BASIS_ADAPTIVE = 2
SIGMA_E1 = math.log(2.0) / 0.6745
C_E3 = 1.3
KAPPA_MIN, KAPPA_MAX = 0.1, 10.0
M_CUM = (0.60, 0.88)                    # m = 1, 2, 3 with probabilities 0.60, 0.28, 0.12
N_DIAG = 5                              # diagnostics: E1 moves, E2 moves, final kappa, min kappa, max kappa


@njit(error_model="numpy")
def _restrict(v, lo, hi):
    """Same three operations as QPSO.restrict (sign * min(|v|, M) around the centre); as in Step 1."""
    c = (hi + lo) / 2
    M = (hi - lo) / 2
    v = v - c
    if v != v:
        return v
    s = 1.0 if v > 0 else (-1.0 if v < 0 else 0.0)
    v = s * min(abs(v), M)
    return v + c


def block_size(layout, d):
    return 2 * d + 1 if layout == LAYOUT_HISTORICAL else 3 * d + 1


@njit(error_model="numpy")
def e2_draw(d, idx):
    """E2: number m of excited orbitals and, in idx[:m], m distinct orbitals (uniform, partial Fisher-Yates).
    Draws 1 + m uniforms. Returns m."""
    um = np.random.random()
    m = 1 if um < M_CUM[0] else (2 if um < M_CUM[1] else 3)
    if m > d:
        m = d
    for k in range(d):
        idx[k] = k
    for k in range(m):
        jj = k + int(np.random.random() * (d - k))
        if jj > d - 1:
            jj = d - 1
        t = idx[k]; idx[k] = idx[jj]; idx[jj] = t
    return m


@njit(error_model="numpy")
def e1_draw(e1, d, g, w):
    """E1: jump vector w (in units of the per-orbital ground-state scale). Draws: level n (1 uniform), chisquare
    (d + 2n), d standard normals into g - the same draws for the quantum version (e1 = 1) and the classical control
    (e1 = 2). Returns n."""
    n = 1 + int(np.random.random() * 3)
    if n > 3:
        n = 3
    chi = np.random.chisquare(d + 2 * n)
    for k in range(d):
        g[k] = np.random.standard_normal()
    if e1 == 1:
        gn = 0.0
        for k in range(d):
            gn += g[k] * g[k]
        sc = SIGMA_E1 * math.sqrt(chi) / math.sqrt(gn)
    else:
        sc = SIGMA_E1 * math.sqrt((d + 2 * n) / d)
    for k in range(d):
        w[k] = sc * g[k]
    return n


@njit(error_model="numpy")
def iterate(prob, fopt, x, pbest, f_pbest, gbest, fg, mbest, R, alpha, layout, basis, lo, hi, stats, qmin, forget,
            targets, hit, cnt, e1, p_e, e2, p_f, e3, kapv, fnew, diag):
    """One iteration with the random block R (state arrays modified in place). kapv: per-particle width factor
    (used only if e3 != 0); fnew: f of the new positions (output); diag: diagnostics (output).
    Returns False when the last target was reached (run finished)."""
    N, d = x.shape
    y = np.zeros(1)
    for j in range(d):                             # mbest = sum(pbest)/popsize, rows added in order
        s = 0.0
        for i in range(N):
            s += pbest[i, j]
        mbest[j] = s / N
    natural = layout == LAYOUT_ORBITAL and (basis != BASIS_CANONICAL or e2 == 1)
    B = np.empty((d, d))
    zg = np.empty(d)
    zm = np.empty(d)
    if natural:
        S = np.zeros((d, d))
        for i in range(N):
            dv = pbest[i] - mbest
            S += np.outer(dv, dv)
        ev, Bf = np.linalg.eigh(S)
        B = np.ascontiguousarray(Bf)
        zg = np.dot(gbest, B)
        zm = np.dot(mbest, B)
    zx = np.empty(d); zp = np.empty(d); zn = np.empty(d)
    idx = np.empty(d, dtype=np.int64)
    g = np.empty(d); w = np.empty(d)
    blk = 2 * d + 1 if layout == LAYOUT_HISTORICAL else 3 * d + 1
    for i in range(N):
        r = i * blk
        mode = 0                                   # 0 regular, 1 E2 (few orbitals), 2 E1 (excited state)
        m = 0
        if layout == LAYOUT_HISTORICAL:
            plus = R[r + 2 * d] < 0.5
            for j in range(d):
                fi = R[r + j]
                p = fi * pbest[i, j] + (1 - fi) * gbest[j]
                step = alpha * abs(x[i, j] - mbest[j]) * math.log(1.0 / R[r + d + j])
                v = p + step if plus else p - step
                x[i, j] = _restrict(v, lo, hi)
            use_pca = False
        else:
            kf = kapv[i] if e3 != 0 else 1.0
            # ---- add-on decisions (random numbers only for enabled add-ons)
            if e2 != 0:
                if np.random.random() < p_f:
                    mode = 1
                    m = e2_draw(d, idx)
            if mode == 0 and e1 != 0:
                if np.random.random() < p_e:
                    mode = 2
                    e1_draw(e1, d, g, w)
            # ---- basis of the move
            if mode == 1:
                use_pca = e2 == 1
            elif basis == BASIS_ADAPTIVE:
                rn = stats[0] / stats[1]; rc = stats[2] / stats[3]
                q = (rn + 1e-12) / (rn + rc + 2e-12)
                q = min(max(q, qmin), 1.0 - qmin)
                use_pca = R[r] < q
            else:
                use_pca = basis == BASIS_NATURAL
            # ---- the move
            if use_pca:
                zx[:] = np.dot(x[i], B)
                zp[:] = np.dot(pbest[i], B)
                if mode == 0:
                    for j in range(d):
                        fi = R[r + 1 + j]
                        p = fi * zp[j] + (1 - fi) * zg[j]
                        step = alpha * abs(zx[j] - zm[j]) * math.log(1.0 / R[r + 1 + d + j])
                        if e3 != 0:
                            step = step * kf
                        zn[j] = p + step if R[r + 1 + 2 * d + j] < 0.5 else p - step
                elif mode == 1:
                    zn[:] = zp
                    for k in range(m):
                        j = idx[k]
                        fi = R[r + 1 + j]
                        p = fi * zp[j] + (1 - fi) * zg[j]
                        step = alpha * abs(zx[j] - zm[j]) * math.log(1.0 / R[r + 1 + d + j])
                        if e3 != 0:
                            step = step * kf
                        zn[j] = p + step if R[r + 1 + 2 * d + j] < 0.5 else p - step
                else:
                    for j in range(d):
                        fi = R[r + 1 + j]
                        p = fi * zp[j] + (1 - fi) * zg[j]
                        L = alpha * abs(zx[j] - zm[j])
                        if e3 != 0:
                            L = L * kf
                        zn[j] = p + L * w[j]
                xn = np.dot(B, zn)
                for j in range(d):
                    x[i, j] = _restrict(xn[j], lo, hi)
            else:
                if mode == 0:
                    for j in range(d):
                        fi = R[r + 1 + j]
                        p = fi * pbest[i, j] + (1 - fi) * gbest[j]
                        step = alpha * abs(x[i, j] - mbest[j]) * math.log(1.0 / R[r + 1 + d + j])
                        if e3 != 0:
                            step = step * kf
                        v = p + step if R[r + 1 + 2 * d + j] < 0.5 else p - step
                        x[i, j] = _restrict(v, lo, hi)
                elif mode == 1:
                    for j in range(d):
                        zn[j] = pbest[i, j]
                    for k in range(m):
                        j = idx[k]
                        fi = R[r + 1 + j]
                        p = fi * pbest[i, j] + (1 - fi) * gbest[j]
                        step = alpha * abs(x[i, j] - mbest[j]) * math.log(1.0 / R[r + 1 + d + j])
                        if e3 != 0:
                            step = step * kf
                        zn[j] = p + step if R[r + 1 + 2 * d + j] < 0.5 else p - step
                    for j in range(d):
                        x[i, j] = _restrict(zn[j], lo, hi)
                else:
                    for j in range(d):
                        fi = R[r + 1 + j]
                        p = fi * pbest[i, j] + (1 - fi) * gbest[j]
                        L = alpha * abs(x[i, j] - mbest[j])
                        if e3 != 0:
                            L = L * kf
                        x[i, j] = _restrict(p + L * w[j], lo, hi)
            if mode == 1:
                diag[1] += 1.0
            elif mode == 2:
                diag[0] += 1.0
        f_x = feval(prob, x[i], y)
        fnew[i] = f_x
        cnt[0] += 1
        succ = 1.0 if f_x < f_pbest[i] else 0.0
        if f_x < f_pbest[i]:
            pbest[i, :] = x[i, :]
            f_pbest[i] = f_x
        if f_pbest[i] < fg[0]:
            gbest[:] = pbest[i, :]
            fg[0] = f_pbest[i]
            if natural:
                zg[:] = np.dot(gbest, B)
            cnt[1] = record_hits(fg[0] - fopt, cnt[0], targets, hit, cnt[1])
        if layout == LAYOUT_ORBITAL and basis == BASIS_ADAPTIVE and mode == 0:
            if use_pca:
                stats[0] = forget * stats[0] + succ; stats[1] = forget * stats[1] + 1.0
            else:
                stats[2] = forget * stats[2] + succ; stats[3] = forget * stats[3] + 1.0
        if cnt[1] >= targets.shape[0]:
            return False
    return True


@njit(error_model="numpy")
def kappa_update(kap, fnew, half, e3, par, used, maxevals):
    """E3: new global width after a complete iteration (see the module docstring)."""
    N = fnew.shape[0]
    med = np.median(fnew)
    s = np.percentile(fnew, 75.0) - np.percentile(fnew, 25.0)
    thr = 1e-12 * (1.0 + abs(med))
    if s <= thr:
        s = np.std(fnew)
        if s <= thr:
            return kap
    su = 0.0; nu = 0; sd = 0.0; nd = 0
    for i in range(N):
        v = (fnew[i] - med) / s
        if half[i] == 0:
            su += v; nu += 1
        else:
            sd += v; nd += 1
    frac = 1.0 - used / maxevals
    if frac < 0.0:
        frac = 0.0
    ku = kap * C_E3
    kd = kap / C_E3
    if e3 == 1:
        h = par * frac
        Ru = h * h / (ku * ku); Rd = h * h / (kd * kd)
    elif e3 == 2:
        T = par * frac
        Ru = -T * math.log(ku); Rd = -T * math.log(kd)
    else:
        Ru = 0.0; Rd = 0.0
    Eu = Ru + su / nu
    Ed = Rd + sd / nd
    if Eu < Ed:
        kap = kap * math.sqrt(C_E3)
    elif Ed < Eu:
        kap = kap / math.sqrt(C_E3)
    return min(max(kap, KAPPA_MIN), KAPPA_MAX)


@njit(error_model="numpy")
def run(prob, fopt, lo, hi, d, N, maxevals, seed, alpha, layout, basis, qmin, forget, e1, p_e, e2, p_f, e3, e3_par):
    """One run; returns (hits[51], final f - f_opt, evaluations used, diagnostics[N_DIAG])."""
    np.random.seed(seed)
    targets = TARGETS
    hit = np.full(targets.shape[0], -1, dtype=np.int64)
    cnt = np.zeros(2, dtype=np.int64)
    y = np.zeros(1)
    x = np.empty((N, d))
    for i in range(N):
        for j in range(d):
            x[i, j] = (hi - lo) * np.random.random() + lo
    pbest = x.copy()
    f_pbest = np.empty(N)
    best = np.inf
    for i in range(N):
        f_pbest[i] = feval(prob, x[i], y)
        cnt[0] += 1
        if f_pbest[i] < best:
            best = f_pbest[i]
            cnt[1] = record_hits(best - fopt, cnt[0], targets, hit, cnt[1])
    gi = np.argmin(f_pbest)
    gbest = pbest[gi, :].copy()
    fg = np.array([f_pbest[gi]])
    blk = 2 * d + 1 if layout == LAYOUT_HISTORICAL else 3 * d + 1
    R = np.empty(N * blk)
    mbest = np.empty(d)
    stats = np.array([1.0, 2.0, 1.0, 2.0])
    kap = 1.0
    kapv = np.ones(N)
    half = np.zeros(N, dtype=np.int64)
    perm = np.empty(N, dtype=np.int64)
    fnew = np.empty(N)
    diag = np.zeros(N_DIAG)
    diag[2] = kap; diag[3] = kap; diag[4] = kap
    while cnt[0] + N <= maxevals and cnt[1] < targets.shape[0]:
        for t in range(R.shape[0]):
            R[t] = np.random.random()
        if e3 != 0:
            for i in range(N):
                perm[i] = i
            for i in range(N - 1, 0, -1):
                jj = int(np.random.random() * (i + 1))
                if jj > i:
                    jj = i
                t2 = perm[i]; perm[i] = perm[jj]; perm[jj] = t2
            for k in range(N):
                half[perm[k]] = 0 if k < N // 2 else 1
            for i in range(N):
                kapv[i] = kap * C_E3 if half[i] == 0 else kap / C_E3
        if not iterate(prob, fopt, x, pbest, f_pbest, gbest, fg, mbest, R, alpha, layout, basis, lo, hi, stats,
                       qmin, forget, targets, hit, cnt, e1, p_e, e2, p_f, e3, kapv, fnew, diag):
            break
        if e3 != 0:
            kap = kappa_update(kap, fnew, half, e3, e3_par, cnt[0], maxevals)
            diag[2] = kap
            diag[3] = min(diag[3], kap)
            diag[4] = max(diag[4], kap)
    return hit, fg[0] - fopt, cnt[0], diag
