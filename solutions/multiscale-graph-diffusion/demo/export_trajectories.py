import argparse
import json
import math
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cma
import numpy as np
from scipy.stats import binomtest


# =============================================================================
# 1. Frozen objective function (bit-for-bit identical to v3)
# =============================================================================

@dataclass
class MultimodalInstance:
    seed: int
    centers: np.ndarray
    sigmas: np.ndarray
    depths: np.ndarray
    omega: float = 16.0 * np.pi
    rho: float = 0.30
    phase: np.ndarray = field(default_factory=lambda: np.zeros(2))

    @property
    def x_star(self) -> np.ndarray:
        return self.centers[0]

    def evaluate_batch(self, X: np.ndarray) -> np.ndarray:
        X = np.atleast_2d(X)
        ripple = 1.0 + self.rho * (
            2.0
            - np.cos(self.omega * X[:, 0] + self.phase[0])
            - np.cos(self.omega * X[:, 1] + self.phase[1])
        )
        diff = X[:, None, :] - self.centers[None, :, :]
        sq_dist = np.sum(diff * diff, axis=2)
        gauss = self.depths[None, :] * np.exp(-sq_dist / (2.0 * self.sigmas[None, :] ** 2))
        prod_term = np.prod(1.0 - gauss, axis=1)
        return ripple * prod_term

    def to_dict(self) -> Dict:
        return {
            "seed": int(self.seed),
            "centers": [[round(float(c[0]), 6), round(float(c[1]), 6)] for c in self.centers],
            "sigmas": [round(float(s), 6) for s in self.sigmas],
            "depths": [round(float(d), 6) for d in self.depths],
            "omega": float(self.omega),
            "rho": float(self.rho),
            "phase": [round(float(self.phase[0]), 6), round(float(self.phase[1]), 6)],
        }


def generate_instance(seed: int, n_basins: int = 12, min_dist: float = 0.28) -> MultimodalInstance:
    rng = np.random.default_rng(seed)
    centers = []
    attempts = 0
    while len(centers) < n_basins and attempts < 10_000:
        cand = rng.uniform(-0.85, 0.85, size=2)
        if all(np.linalg.norm(cand - c) >= min_dist for c in centers):
            centers.append(cand)
        attempts += 1
    centers = np.array(centers, dtype=np.float64)

    sigmas = rng.uniform(0.09, 0.19, size=n_basins)
    depths = rng.uniform(0.68, 0.86, size=n_basins)
    depths[1:4] = rng.uniform(0.86, 0.93, size=3)
    depths[0] = 1.0

    phase = rng.uniform(0.0, 2.0 * np.pi, size=2)
    return MultimodalInstance(seed=seed, centers=centers, sigmas=sigmas, depths=depths, phase=phase)


def fmt_sig(v: float, digits: int = 5) -> float:
    if not math.isfinite(v):
        return 0.0
    return float(f"{v:.{digits}g}")


class EvalBudget:
    """Exact single-evaluation tracking; never alters RNG or evaluation order."""

    def __init__(
        self,
        instance: MultimodalInstance,
        budget: int,
        checkpoints: Tuple[int, ...] = (500, 1000, 1500, 2000),
    ):
        self.instance = instance
        self.budget = budget
        self.checkpoints = checkpoints
        self.count = 0
        self.best_f = np.inf
        self.best_x = np.zeros(2, dtype=np.float64)
        self.best_f_at: Dict[int, float] = {}
        self.hit_eval_e2: Optional[int] = None
        self.hit_eval_e3: Optional[int] = None
        self.best_curve: List[List[float]] = []

    @property
    def remaining(self) -> int:
        return max(0, self.budget - self.count)

    def eval_batch(self, X: np.ndarray) -> np.ndarray:
        X = np.atleast_2d(X)
        m = min(len(X), self.remaining)
        if m == 0:
            return np.empty(0, dtype=np.float64)

        vals = self.instance.evaluate_batch(X[:m])
        prev_count = self.count
        running_min = np.minimum(self.best_f, np.minimum.accumulate(vals))

        for cp in self.checkpoints:
            if prev_count < cp <= prev_count + m:
                self.best_f_at[cp] = float(running_min[cp - prev_count - 1])

        if self.hit_eval_e2 is None:
            idx = np.flatnonzero(vals <= 1e-2)
            if len(idx) > 0:
                self.hit_eval_e2 = prev_count + int(idx[0]) + 1

        if self.hit_eval_e3 is None:
            idx = np.flatnonzero(vals <= 1e-3)
            if len(idx) > 0:
                self.hit_eval_e3 = prev_count + int(idx[0]) + 1

        for j in range(m):
            vf = float(vals[j])
            if vf < self.best_f:
                self.best_f = vf
                self.best_x = X[j].copy()
                self.best_curve.append([prev_count + j + 1, fmt_sig(vf, 5)])

        self.count += m
        return vals


# =============================================================================
# 2. Q-Multi-Restart & Q-Multi (no restart) — exact v3 RNG stream + recording
# =============================================================================

def run_q_multiscale(
    instance: MultimodalInstance,
    budget: int = 2000,
    seed: int = 0,
    checkpoints: Tuple[int, ...] = (500, 1000, 1500, 2000),
    use_restart: bool = False,
    iqr_tol: float = 0.05,
    fun_tol: float = 2e-4,
    stall_gens: int = 2,
    record: bool = False,
) -> Dict:
    rng = np.random.default_rng(seed)
    ev = EvalBudget(instance, budget, checkpoints=checkpoints)

    pop_size = 100
    lam = 12.0
    grid_size = 512
    strides = np.array((1, 4, 16, 64, 128), dtype=np.int64)
    n_scales = len(strides)
    m_horiz = 3
    degree = 4 * m_horiz + 2

    def idx_to_coords(ix: np.ndarray, iy: np.ndarray) -> np.ndarray:
        x = -1.0 + 2.0 * ix / (grid_size - 1)
        y = -1.0 + 2.0 * iy / (grid_size - 1)
        return np.column_stack((x, y))

    restarts = 0
    frames: List[Dict] = []
    restart_events: List[Dict] = []

    while ev.remaining > 0:
        ix = rng.integers(0, grid_size, size=pop_size)
        iy = rng.integers(0, grid_size, size=pop_size)
        s = rng.integers(0, n_scales, size=pop_size)

        coords = idx_to_coords(ix, iy)
        n_init = min(pop_size, ev.remaining)
        eps = ev.eval_batch(coords[:n_init])
        if n_init < pop_size or ev.remaining == 0:
            if record and n_init > 0:
                sc_counts = [int(np.sum(s[:n_init] == k)) for k in range(n_scales)]
                frames.append({
                    "evals": ev.count,
                    "restart": restarts,
                    "is_init": True,
                    "x": [round(float(v), 4) for v in coords[:n_init, 0]],
                    "y": [round(float(v), 4) for v in coords[:n_init, 1]],
                    "s": [int(v) for v in s[:n_init]],
                    "scales": sc_counts,
                    "iqr_x": round(float(np.subtract(*np.percentile(coords[:n_init, 0], [75, 25]))), 4),
                    "iqr_y": round(float(np.subtract(*np.percentile(coords[:n_init, 1], [75, 25]))), 4),
                    "best_f": fmt_sig(ev.best_f, 5),
                    "best_x": [round(float(ev.best_x[0]), 4), round(float(ev.best_x[1]), 4)],
                })
            break

        q75, q25 = np.percentile(eps, [75, 25])
        W = max(float(q75 - q25), 1e-12)
        dtau = 8.0 / W

        if record:
            sc_counts = [int(np.sum(s == k)) for k in range(n_scales)]
            frames.append({
                "evals": ev.count,
                "restart": restarts,
                "is_init": True,
                "dtau": fmt_sig(dtau, 4),
                "x": [round(float(v), 4) for v in coords[:, 0]],
                "y": [round(float(v), 4) for v in coords[:, 1]],
                "s": [int(v) for v in s],
                "scales": sc_counts,
                "iqr_x": round(float(np.subtract(*np.percentile(coords[:, 0], [75, 25]))), 4),
                "iqr_y": round(float(np.subtract(*np.percentile(coords[:, 1], [75, 25]))), 4),
                "best_f": fmt_sig(ev.best_f, 5),
                "best_x": [round(float(ev.best_x[0]), 4), round(float(ev.best_x[1]), 4)],
            })

        run_best_f = float(np.min(eps))
        stall_count = 0

        while ev.remaining > 0:
            w = np.exp(-dtau * (eps - np.min(eps)))
            probs = w / np.sum(w)
            u0 = rng.uniform(0.0, 1.0 / pop_size)
            positions = u0 + np.arange(pop_size) / pop_size
            cumsum = np.cumsum(probs)
            cumsum[-1] = 1.0
            anc = np.searchsorted(cumsum, positions)

            ix = ix[anc].copy()
            iy = iy[anc].copy()
            s = s[anc].copy()

            if use_restart and stall_count >= stall_gens:
                coords_res = idx_to_coords(ix, iy)
                iqr_x = float(np.subtract(*np.percentile(coords_res[:, 0], [75, 25])))
                iqr_y = float(np.subtract(*np.percentile(coords_res[:, 1], [75, 25])))
                if max(iqr_x, iqr_y) < iqr_tol:
                    if record:
                        restart_events.append({
                            "evals": ev.count,
                            "restart_num": restarts + 1,
                            "center": [
                                round(float(np.median(coords_res[:, 0])), 4),
                                round(float(np.median(coords_res[:, 1])), 4),
                            ],
                            "iqr": [round(iqr_x, 4), round(iqr_y, 4)],
                        })
                    restarts += 1
                    break

            n_steps = rng.poisson(lam, size=pop_size)
            max_steps = int(n_steps.max())

            for step in range(max_steps):
                active = step < n_steps
                if not np.any(active):
                    break
                moves = rng.integers(0, degree, size=pop_size)
                r = strides[s]

                m0 = active & (moves < m_horiz)
                m1 = active & (moves >= m_horiz) & (moves < 2 * m_horiz)
                m2 = active & (moves >= 2 * m_horiz) & (moves < 3 * m_horiz)
                m3 = active & (moves >= 3 * m_horiz) & (moves < 4 * m_horiz)
                m_up = active & (moves == 4 * m_horiz)
                m_dn = active & (moves == 4 * m_horiz + 1)

                s = np.where(m_up & (s + 1 < n_scales), s + 1, s)
                s = np.where(m_dn & (s - 1 >= 0), s - 1, s)

                ix = np.where(m0 & (ix + r < grid_size), ix + r, ix)
                ix = np.where(m1 & (ix - r >= 0), ix - r, ix)
                iy = np.where(m2 & (iy + r < grid_size), iy + r, iy)
                iy = np.where(m3 & (iy - r >= 0), iy - r, iy)

            coords = idx_to_coords(ix, iy)
            n_eval = min(pop_size, ev.remaining)
            vals = ev.eval_batch(coords[:n_eval])

            if record and n_eval > 0:
                sc_counts = [int(np.sum(s[:n_eval] == k)) for k in range(n_scales)]
                frames.append({
                    "evals": ev.count,
                    "restart": restarts,
                    "is_init": False,
                    "dtau": fmt_sig(dtau, 4),
                    "x": [round(float(v), 4) for v in coords[:n_eval, 0]],
                    "y": [round(float(v), 4) for v in coords[:n_eval, 1]],
                    "s": [int(v) for v in s[:n_eval]],
                    "scales": sc_counts,
                    "iqr_x": round(float(np.subtract(*np.percentile(coords[:n_eval, 0], [75, 25]))), 4),
                    "iqr_y": round(float(np.subtract(*np.percentile(coords[:n_eval, 1], [75, 25]))), 4),
                    "best_f": fmt_sig(ev.best_f, 5),
                    "best_x": [round(float(ev.best_x[0]), 4), round(float(ev.best_x[1]), 4)],
                })

            if n_eval < pop_size:
                break
            eps = vals

            gen_best = float(np.min(eps))
            if run_best_f - gen_best >= fun_tol:
                run_best_f = gen_best
                stall_count = 0
            else:
                if gen_best < run_best_f:
                    run_best_f = gen_best
                stall_count += 1

    if ev.best_curve and ev.best_curve[-1][0] < ev.count:
        ev.best_curve.append([ev.count, fmt_sig(ev.best_f, 5)])

    return {
        "best_f": ev.best_f,
        "best_x": ev.best_x.tolist(),
        "dist_to_star": float(np.linalg.norm(ev.best_x - instance.x_star)),
        "evals_used": ev.count,
        "best_f_at": ev.best_f_at,
        "hit_eval_e2": ev.hit_eval_e2,
        "hit_eval_e3": ev.hit_eval_e3,
        "restarts": restarts,
        "best_curve": ev.best_curve,
        "frames": frames if record else None,
        "restart_events": restart_events if record else None,
    }


# =============================================================================
# 3. IPOP-CMA-ES — exact v3 RNG stream + covariance ellipse recording
# =============================================================================

def ellipse_from_cov(C: np.ndarray, sigma: float) -> Tuple[float, float, float, float]:
    sym_C = 0.5 * (C + C.T)
    eigvals, eigvecs = np.linalg.eigh(sym_C)
    lam_min = max(float(eigvals[0]), 1e-16)
    lam_max = max(float(eigvals[1]), 1e-16)
    a = float(sigma * math.sqrt(lam_max))
    b = float(sigma * math.sqrt(lam_min))
    angle = float(math.atan2(eigvecs[1, 1], eigvecs[0, 1]))
    cond = float(lam_max / lam_min)
    return a, b, angle, cond


def run_ipop_cmaes(
    instance: MultimodalInstance,
    budget: int = 2000,
    seed: int = 0,
    checkpoints: Tuple[int, ...] = (500, 1000, 1500, 2000),
    record: bool = False,
) -> Dict:
    rng = np.random.default_rng(seed)
    ev = EvalBudget(instance, budget, checkpoints=checkpoints)
    popsize = 6
    restart_idx = 0
    frames: List[Dict] = []
    restart_events: List[Dict] = []

    while ev.remaining > 0:
        x0 = rng.uniform(-0.8, 0.8, size=2)
        cma_seed = int(rng.integers(1, 2**31 - 1))
        opts = {
            "bounds": [-1.0, 1.0],
            "popsize": popsize,
            "tolfun": 1e-5,
            "tolx": 1e-4,
            "verbose": -9,
            "seed": cma_seed,
        }
        es = cma.CMAEvolutionStrategy(x0.tolist(), 0.5, opts)

        while ev.remaining > 0 and not es.stop():
            # Snapshot sampling distribution BEFORE tell() so ellipse matches sampled X
            if record:
                mean_cur = np.asarray(es.mean, dtype=np.float64)
                sigma_cur = float(es.sigma)
                C_cur = np.asarray(es.C, dtype=np.float64)
                a, b, angle, cond = ellipse_from_cov(C_cur, sigma_cur)

            solutions = es.ask()
            X = np.asarray(solutions, dtype=np.float64)

            if len(X) > ev.remaining:
                m = ev.remaining
                ev.eval_batch(X[:m])
                if record and m > 0:
                    frames.append({
                        "evals": ev.count,
                        "restart": restart_idx,
                        "pop": popsize,
                        "m": [round(float(mean_cur[0]), 4), round(float(mean_cur[1]), 4)],
                        "s": fmt_sig(sigma_cur, 4),
                        "a": fmt_sig(a, 4),
                        "b": fmt_sig(b, 4),
                        "ang": round(angle, 4),
                        "cond": fmt_sig(cond, 4),
                        "x": [round(float(v), 4) for v in X[:m, 0]],
                        "y": [round(float(v), 4) for v in X[:m, 1]],
                        "best_f": fmt_sig(ev.best_f, 5),
                        "best_x": [round(float(ev.best_x[0]), 4), round(float(ev.best_x[1]), 4)],
                    })
                break

            vals = ev.eval_batch(X)
            if record:
                frames.append({
                    "evals": ev.count,
                    "restart": restart_idx,
                    "pop": popsize,
                    "m": [round(float(mean_cur[0]), 4), round(float(mean_cur[1]), 4)],
                    "s": fmt_sig(sigma_cur, 4),
                    "a": fmt_sig(a, 4),
                    "b": fmt_sig(b, 4),
                    "ang": round(angle, 4),
                    "cond": fmt_sig(cond, 4),
                    "x": [round(float(v), 4) for v in X[:, 0]],
                    "y": [round(float(v), 4) for v in X[:, 1]],
                    "best_f": fmt_sig(ev.best_f, 5),
                    "best_x": [round(float(ev.best_x[0]), 4), round(float(ev.best_x[1]), 4)],
                })

            es.tell(solutions, vals.tolist())

        if record and ev.remaining > 0:
            end_m = np.asarray(es.mean, dtype=np.float64)
            restart_events.append({
                "evals": ev.count,
                "restart_num": restart_idx + 1,
                "next_pop": popsize * 2,
                "end_mean": [round(float(end_m[0]), 4), round(float(end_m[1]), 4)],
            })

        popsize *= 2
        restart_idx += 1

    if ev.best_curve and ev.best_curve[-1][0] < ev.count:
        ev.best_curve.append([ev.count, fmt_sig(ev.best_f, 5)])

    return {
        "best_f": ev.best_f,
        "best_x": ev.best_x.tolist(),
        "dist_to_star": float(np.linalg.norm(ev.best_x - instance.x_star)),
        "evals_used": ev.count,
        "best_f_at": ev.best_f_at,
        "hit_eval_e2": ev.hit_eval_e2,
        "hit_eval_e3": ev.hit_eval_e3,
        "restarts": restart_idx - 1,
        "best_curve": ev.best_curve,
        "frames": frames if record else None,
        "restart_events": restart_events if record else None,
    }


# =============================================================================
# 4. Statistics, verification against v3, scenario selection, JSON export
# =============================================================================

def exact_mcnemar(a: np.ndarray, b: np.ndarray) -> Tuple[float, int, int]:
    n10 = int(np.sum(a & ~b))
    n01 = int(np.sum(~a & b))
    if n10 + n01 == 0:
        return 1.0, 0, 0
    pval = float(binomtest(min(n10, n01), n10 + n01, 0.5).pvalue)
    return pval, n10, n01


def compute_ert(hit_evals: List[Optional[int]], budget: int) -> float:
    n_succ = sum(h is not None for h in hit_evals)
    if n_succ == 0:
        return float("inf")
    total = sum(h if h is not None else budget for h in hit_evals)
    return total / n_succ


def classify_outcome(q_hit: Optional[int], cma_hit: Optional[int]) -> str:
    if q_hit is not None and cma_hit is None:
        return "only_q"
    if q_hit is None and cma_hit is not None:
        return "only_cma"
    if q_hit is None and cma_hit is None:
        return "neither"
    if q_hit <= cma_hit:
        return "both_q_faster"
    return "both_cma_faster"


def select_curated_scenarios(catalog: List[Dict]) -> List[Dict]:
    """Deterministically selects 4 representative real seeds from the 100 runs."""
    used = set()

    # 1. Parallel Exploration vs. Single Spotlight: only_q, clean 0-restart capture around 600-1000 evals
    cand1 = [c for c in catalog if c["outcome"] == "only_q" and c["q_restarts"] == 0 and 450 <= c["q_hit_eval"] <= 1100]
    if not cand1:
        cand1 = [c for c in catalog if c["outcome"] == "only_q"]
    s1 = min(cand1, key=lambda c: (abs(c["q_hit_eval"] - 750), -c["cma_restarts"]))
    used.add(s1["seed"])

    # 2. Collapse & Restart Escape: only_q (preferred) with q_restarts >= 1 and hit after first restart
    cand2 = [
        c for c in catalog
        if c["seed"] not in used and c["outcome"] == "only_q" and c["q_restarts"] >= 1 and c["q_hit_eval"] >= 900
    ]
    if not cand2:
        cand2 = [c for c in catalog if c["seed"] not in used and c["q_hit_eval"] is not None and c["q_restarts"] >= 1]
    s2 = min(cand2, key=lambda c: (abs(c["q_hit_eval"] - 1350), -c["q_restarts"]))
    used.add(s2["seed"])

    # 3. Head-to-Head Faster Convergence: both_q_faster with wide speed margin
    cand3 = [c for c in catalog if c["seed"] not in used and c["outcome"] == "both_q_faster"]
    s3 = max(cand3, key=lambda c: (c["cma_hit_eval"] - c["q_hit_eval"]) - 0.3 * abs(c["q_hit_eval"] - 650))
    used.add(s3["seed"])

    # 4. Counterexample: CMA-ES Wins (from the 5 solo CMA wins)
    cand4 = [c for c in catalog if c["seed"] not in used and c["outcome"] == "only_cma"]
    s4 = min(cand4, key=lambda c: abs(c["cma_hit_eval"] - 850))
    used.add(s4["seed"])

    return [
        {
            "id": "parallel_search",
            "label": "Parallel Search",
            "seed": s1["seed"],
            "caption": (
                f"Seed #{s1['seed']}: Multiscale particles cover multiple basins simultaneously and condense onto the "
                f"global optimum at {s1['q_hit_eval']} evals, while IPOP-CMA-ES spends {s1['cma_restarts']} restarts in deceptive basins."
            ),
        },
        {
            "id": "collapse_restart",
            "label": "Collapse & Restart",
            "seed": s2["seed"],
            "caption": (
                f"Seed #{s2['seed']}: Q initially converges into a local trap, detects population collapse (IQR criterion), "
                f"restarts, and locates the global optimum at {s2['q_hit_eval']} evals."
            ),
        },
        {
            "id": "faster_convergence",
            "label": "Faster Convergence",
            "seed": s3["seed"],
            "caption": (
                f"Seed #{s3['seed']}: Both algorithms solve the problem—Q crosses the 10⁻³ target at {s3['q_hit_eval']} evals "
                f"vs. {s3['cma_hit_eval']} evals for IPOP-CMA-ES."
            ),
        },
        {
            "id": "cma_wins",
            "label": "CMA-ES Wins",
            "seed": s4["seed"],
            "caption": (
                f"Seed #{s4['seed']} (honest counterexample): One of 5/100 solo IPOP-CMA-ES wins (reached target at "
                f"{s4['cma_hit_eval']} evals). Across all 100 runs, CMA-ES finished first in 33 cases (5 solo + 28 faster ties)."
            ),
        },
    ]


def export_all(out_dir: Path, strict_verify: bool = True) -> None:
    n_instances = 100
    budget = 2000
    checkpoints = (500, 1000, 1500, 2000)

    runs_dir = out_dir / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    instances = [generate_instance(seed=30000 + i) for i in range(n_instances)]

    t0 = time.perf_counter()
    q_rst_results = [
        run_q_multiscale(inst, budget=budget, seed=40000 + i, checkpoints=checkpoints, use_restart=True, record=True)
        for i, inst in enumerate(instances)
    ]
    t_q_rst = time.perf_counter() - t0

    t0 = time.perf_counter()
    q_norst_results = [
        run_q_multiscale(inst, budget=budget, seed=40000 + i, checkpoints=checkpoints, use_restart=False, record=False)
        for i, inst in enumerate(instances)
    ]
    t_q_norst = time.perf_counter() - t0

    t0 = time.perf_counter()
    cma_results = [
        run_ipop_cmaes(inst, budget=budget, seed=40000 + i, checkpoints=checkpoints, record=True)
        for i, inst in enumerate(instances)
    ]
    t_cma = time.perf_counter() - t0

    # Build per-instance JSON files and catalog
    catalog: List[Dict] = []
    outcome_counts = {
        "only_q": 0,
        "both_q_faster": 0,
        "both_cma_faster": 0,
        "only_cma": 0,
        "neither": 0,
    }

    for i, inst in enumerate(instances):
        qr = q_rst_results[i]
        cr = cma_results[i]
        assert qr["evals_used"] == budget and cr["evals_used"] == budget

        outcome = classify_outcome(qr["hit_eval_e3"], cr["hit_eval_e3"])
        outcome_counts[outcome] += 1

        catalog.append({
            "seed": inst.seed,
            "outcome": outcome,
            "q_hit_eval": qr["hit_eval_e3"],
            "cma_hit_eval": cr["hit_eval_e3"],
            "q_best_f": fmt_sig(qr["best_f"], 4),
            "cma_best_f": fmt_sig(cr["best_f"], 4),
            "q_dist": round(qr["dist_to_star"], 4),
            "cma_dist": round(cr["dist_to_star"], 4),
            "q_restarts": qr["restarts"],
            "cma_restarts": cr["restarts"],
        })

        run_payload = {
            "seed": inst.seed,
            "run_seed": 40000 + i,
            "budget": budget,
            "target_f": 1e-3,
            "outcome": outcome,
            "instance": inst.to_dict(),
            "q": {
                "hit_eval": qr["hit_eval_e3"],
                "best_f": fmt_sig(qr["best_f"], 5),
                "dist_to_star": round(qr["dist_to_star"], 4),
                "restarts": qr["restarts"],
                "best_curve": qr["best_curve"],
                "restart_events": qr["restart_events"],
                "frames": qr["frames"],
            },
            "cma": {
                "hit_eval": cr["hit_eval_e3"],
                "best_f": fmt_sig(cr["best_f"], 5),
                "dist_to_star": round(cr["dist_to_star"], 4),
                "restarts": cr["restarts"],
                "best_curve": cr["best_curve"],
                "restart_events": cr["restart_events"],
                "frames": cr["frames"],
            },
        }

        with open(runs_dir / f"seed_{inst.seed}.json", "w", encoding="utf-8") as f:
            json.dump(run_payload, f, separators=(",", ":"))

    # ECDF curves (every 25 evals from 0 to 2000)
    ecdf_evals = list(range(0, budget + 1, 25))

    def build_ecdf(res_list: List[Dict]) -> List[float]:
        hits = [r["hit_eval_e3"] for r in res_list]
        return [round(100.0 * sum(1 for h in hits if h is not None and h <= e) / n_instances, 1) for e in ecdf_evals]

    ert_q = compute_ert([r["hit_eval_e3"] for r in q_rst_results], budget)
    ert_q_no = compute_ert([r["hit_eval_e3"] for r in q_norst_results], budget)
    ert_cma = compute_ert([r["hit_eval_e3"] for r in cma_results], budget)
    ert_reduction_pct = 100.0 * (1.0 - ert_q / ert_cma)

    # McNemar exact tests at checkpoints
    mcnemar_vs_cma = {}
    mcnemar_vs_norst = {}
    rates_q = {}
    rates_q_no = {}
    rates_cma = {}

    for cp in checkpoints:
        qa = np.array([r["best_f_at"][cp] <= 1e-3 for r in q_rst_results])
        qna = np.array([r["best_f_at"][cp] <= 1e-3 for r in q_norst_results])
        ca = np.array([r["best_f_at"][cp] <= 1e-3 for r in cma_results])

        rates_q[str(cp)] = round(100.0 * float(np.mean(qa)), 1)
        rates_q_no[str(cp)] = round(100.0 * float(np.mean(qna)), 1)
        rates_cma[str(cp)] = round(100.0 * float(np.mean(ca)), 1)

        p1, wq1, wc1 = exact_mcnemar(qa, ca)
        p2, wq2, wc2 = exact_mcnemar(qa, qna)
        mcnemar_vs_cma[str(cp)] = {"only_q": wq1, "only_other": wc1, "p": fmt_sig(p1, 4)}
        mcnemar_vs_norst[str(cp)] = {"only_q": wq2, "only_other": wc2, "p": fmt_sig(p2, 4)}

    scenarios = select_curated_scenarios(catalog)

    summary = {
        "n_instances": n_instances,
        "budget": budget,
        "target_f": 1e-3,
        "seed_range": [30000, 30099],
        "metrics": {
            "q_restart": {
                "rates": rates_q,
                "ert": round(ert_q, 1),
                "hit_d05": round(100.0 * float(np.mean([r["dist_to_star"] <= 0.05 for r in q_rst_results])), 1),
                "avg_restarts": round(float(np.mean([r["restarts"] for r in q_rst_results])), 2),
                "runtime_sec": round(t_q_rst, 2),
            },
            "q_no_restart": {
                "rates": rates_q_no,
                "ert": round(ert_q_no, 1),
                "hit_d05": round(100.0 * float(np.mean([r["dist_to_star"] <= 0.05 for r in q_norst_results])), 1),
                "avg_restarts": 0.0,
                "runtime_sec": round(t_q_norst, 2),
            },
            "ipop_cma": {
                "rates": rates_cma,
                "ert": round(ert_cma, 1),
                "hit_d05": round(100.0 * float(np.mean([r["dist_to_star"] <= 0.05 for r in cma_results])), 1),
                "avg_restarts": round(float(np.mean([r["restarts"] for r in cma_results])), 2),
                "runtime_sec": round(t_cma, 2),
            },
            "ert_reduction_pct": round(ert_reduction_pct, 1),
            "runtime_speedup": round(t_cma / max(t_q_rst, 1e-6), 2),
        },
        "outcomes": outcome_counts,
        "mcnemar": {
            "vs_ipop_cma": mcnemar_vs_cma,
            "vs_q_no_restart": mcnemar_vs_norst,
        },
        "ecdf": {
            "evals": ecdf_evals,
            "q_restart": build_ecdf(q_rst_results),
            "q_no_restart": build_ecdf(q_norst_results),
            "ipop_cma": build_ecdf(cma_results),
        },
        "scenarios": scenarios,
        "catalog": catalog,
    }

    with open(out_dir / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, separators=(",", ":"))

    # In addition to the aggregate checks, compare all runs before display rounding.
    import csv
    reference = Path(__file__).resolve().parent / "reference" / "runs_v3.csv"
    with reference.open(encoding="utf-8", newline="") as inp:
        expected = {(r["method"], int(r["instance_seed"])): r for r in csv.DictReader(inp)}
    if len(expected) != 300:
        raise RuntimeError("Expected exactly 300 reference rows")
    methods = [("Q-Multi-Restart",q_rst_results),("Q-Multi (no rst)",q_norst_results),("IPOP-CMA (6)",cma_results)]
    for name,batch in methods:
        for i,result in enumerate(batch):
            row = expected[name, instances[i].seed]
            matches = (
                int(row["run_seed"]) == 40000 + i
                and int(row["evals"]) == result["evals_used"] == budget
                and int(row["restarts"]) == result["restarts"]
                and float(row["dist_best_to_opt"]).hex() == result["dist_to_star"].hex()
                and all(str(result["hit_eval_e" + z] or "") == row["first_f_le_1e_" + z] for z in ("2", "3"))
                and all(float(row["best_f_" + str(k)]).hex() == result["best_f_at"][k].hex() for k in checkpoints)
            )
            if not matches:
                message = f"Reference mismatch for {name}, seed {instances[i].seed}"
                if strict_verify:
                    raise RuntimeError(message)
                print("[WARNING]", message)

    # Verification printout against v3 benchmark
    total_bytes = sum(p.stat().st_size for p in runs_dir.glob("*.json")) + (out_dir / "summary.json").stat().st_size
    print(f"\nExport complete -> {out_dir.resolve()} ({total_bytes / 1e6:.2f} MB across 101 JSON files)")
    print(f"Runtime (with recording): Q-Multi-Restart={t_q_rst:.2f}s | Q-NoRst={t_q_norst:.2f}s | IPOP-CMA={t_cma:.2f}s")
    print(f"Success rates f<=1e-3 (500/1000/1500/2000):")
    print(f"  Q-Multi-Restart : {rates_q['500']}% / {rates_q['1000']}% / {rates_q['1500']}% / {rates_q['2000']}%  | ERT={ert_q:.0f}")
    print(f"  Q-Multi (no rst): {rates_q_no['500']}% / {rates_q_no['1000']}% / {rates_q_no['1500']}% / {rates_q_no['2000']}%  | ERT={ert_q_no:.0f}")
    print(f"  IPOP-CMA (6)    : {rates_cma['500']}% / {rates_cma['1000']}% / {rates_cma['1500']}% / {rates_cma['2000']}%  | ERT={ert_cma:.0f}")
    print(f"ERT reduction: {ert_reduction_pct:.1f}%")
    print(f"Outcomes (N=100): {outcome_counts}")
    print("Curated scenarios:")
    for sc in scenarios:
        print(f"  - {sc['id']:<18} -> Seed #{sc['seed']}")

    expected = {
        "q_2000": 80.0,
        "q_norst_2000": 58.0,
        "cma_2000": 52.0,
        "outcomes": {"only_q": 33, "both_q_faster": 19, "both_cma_faster": 28, "only_cma": 5, "neither": 15},
    }
    matches = (
        rates_q["2000"] == expected["q_2000"]
        and rates_q_no["2000"] == expected["q_norst_2000"]
        and rates_cma["2000"] == expected["cma_2000"]
        and outcome_counts == expected["outcomes"]
    )
    if matches:
        print("\n[VERIFICATION PASSED] Aggregate success rates and outcome counts match the v3 benchmark.")
    else:
        msg = "[VERIFICATION MISMATCH] Exported metrics differ from v3 reference!"
        print(f"\n{msg}")
        if strict_verify:
            raise RuntimeError(msg)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export verified v3 trajectories for interactive visualization.")
    parser.add_argument("--out", type=str, default="data", help="Output directory (default: data)")
    parser.add_argument("--no-strict-verify", action="store_true", help="Do not fail if minor library differences occur")
    args = parser.parse_args()
    export_all(Path(args.out), strict_verify=not args.no_strict_verify)
