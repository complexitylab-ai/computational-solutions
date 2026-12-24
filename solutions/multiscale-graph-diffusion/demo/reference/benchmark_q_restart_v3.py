import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import cma
import numpy as np
from scipy.stats import binomtest


# =============================================================================
# 1. Целевая функция (без изменений относительно прогонов v1 и v2)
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


class EvalBudget:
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

        local_min_idx = int(np.argmin(vals))
        if vals[local_min_idx] < self.best_f:
            self.best_f = float(vals[local_min_idx])
            self.best_x = X[local_min_idx].copy()

        self.count += m
        return vals


# =============================================================================
# 2. Q-Multi 512 (замороженное ядро + опциональный рестарт по коллапсу)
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

    while ev.remaining > 0:
        # Инициализация нового прогона
        ix = rng.integers(0, grid_size, size=pop_size)
        iy = rng.integers(0, grid_size, size=pop_size)
        s = rng.integers(0, n_scales, size=pop_size)

        coords = idx_to_coords(ix, iy)
        n_init = min(pop_size, ev.remaining)
        eps = ev.eval_batch(coords[:n_init])
        if n_init < pop_size or ev.remaining == 0:
            break

        q75, q25 = np.percentile(eps, [75, 25])
        W = max(float(q75 - q25), 1e-12)
        dtau = 8.0 / W

        run_best_f = float(np.min(eps))
        stall_count = 0

        while ev.remaining > 0:
            # Систематический ресемплинг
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

            # Проверка коллапса выжившей популяции (аналог tolx + tolfun в CMA-ES)
            if use_restart and stall_count >= stall_gens:
                coords_res = idx_to_coords(ix, iy)
                iqr_x = float(np.subtract(*np.percentile(coords_res[:, 0], [75, 25])))
                iqr_y = float(np.subtract(*np.percentile(coords_res[:, 1], [75, 25])))
                if max(iqr_x, iqr_y) < iqr_tol:
                    restarts += 1
                    break

            # Безусловная диффузия на регулярном мультиплексном графе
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

    return {
        "best_f": ev.best_f,
        "dist_to_star": float(np.linalg.norm(ev.best_x - instance.x_star)),
        "evals_used": ev.count,
        "best_f_at": ev.best_f_at,
        "hit_eval_e2": ev.hit_eval_e2,
        "hit_eval_e3": ev.hit_eval_e3,
        "restarts": restarts,
    }


# =============================================================================
# 3. IPOP-CMA-ES (сильнейший контроль: init_popsize=6, sigma0=0.5)
# =============================================================================

def run_ipop_cmaes(
    instance: MultimodalInstance,
    budget: int = 2000,
    seed: int = 0,
    checkpoints: Tuple[int, ...] = (500, 1000, 1500, 2000),
) -> Dict:
    rng = np.random.default_rng(seed)
    ev = EvalBudget(instance, budget, checkpoints=checkpoints)
    popsize = 6
    restart_idx = 0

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
            solutions = es.ask()
            X = np.asarray(solutions, dtype=np.float64)
            if len(X) > ev.remaining:
                ev.eval_batch(X[: ev.remaining])
                break
            vals = ev.eval_batch(X)
            es.tell(solutions, vals.tolist())

        popsize *= 2
        restart_idx += 1

    return {
        "best_f": ev.best_f,
        "dist_to_star": float(np.linalg.norm(ev.best_x - instance.x_star)),
        "evals_used": ev.count,
        "best_f_at": ev.best_f_at,
        "hit_eval_e2": ev.hit_eval_e2,
        "hit_eval_e3": ev.hit_eval_e3,
        "restarts": restart_idx - 1,
    }


# =============================================================================
# 4. Out-of-sample проверка (N=100 свежих экземпляров, seed 30000..30099)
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


def main(n_instances: int = 100, budget: int = 2000) -> None:
    checkpoints = (500, 1000, 1500, 2000)
    instances = [generate_instance(seed=30000 + i) for i in range(n_instances)]

    methods = {
        "Q-Multi-Restart": lambda inst, s: run_q_multiscale(
            inst, budget=budget, seed=s, checkpoints=checkpoints, use_restart=True
        ),
        "Q-Multi (no rst)": lambda inst, s: run_q_multiscale(
            inst, budget=budget, seed=s, checkpoints=checkpoints, use_restart=False
        ),
        "IPOP-CMA (6)": lambda inst, s: run_ipop_cmaes(
            inst, budget=budget, seed=s, checkpoints=checkpoints
        ),
    }

    results: Dict[str, List[Dict]] = {}
    timings: Dict[str, float] = {}

    for name, fn in methods.items():
        t0 = time.perf_counter()
        results[name] = [fn(inst, 40000 + i) for i, inst in enumerate(instances)]
        timings[name] = time.perf_counter() - t0
        assert all(r["evals_used"] == budget for r in results[name])

    print(f"\n=== Контрольный тест v3 (N={n_instances} out-of-sample, бюджет={budget}) ===\n")

    hdr = (
        f"{'Метод':<18} | {'500':>6} | {'1000':>6} | {'1500':>6} | {'2000':>6} | "
        f"{'ERT(1e-3)':>9} | {'Hit d<=.05':>10} | {'Рестарты':>8} | {'Время(с)':>8}"
    )
    print("Доля успехов (f <= 1e-3):")
    print(hdr)
    print("-" * len(hdr))
    for name, res in results.items():
        rates = [100.0 * np.mean([r["best_f_at"][cp] <= 1e-3 for r in res]) for cp in checkpoints]
        ert3 = compute_ert([r["hit_eval_e3"] for r in res], budget)
        hit_d = 100.0 * np.mean([r["dist_to_star"] <= 0.05 for r in res])
        avg_r = float(np.mean([r["restarts"] for r in res]))
        print(
            f"{name:<18} | {rates[0]:5.1f}% | {rates[1]:5.1f}% | {rates[2]:5.1f}% | {rates[3]:5.1f}% | "
            f"{ert3:9.0f} | {hit_d:9.1f}% | {avg_r:8.2f} | {timings[name]:8.2f}"
        )

    print("\nДоля успехов (f <= 1e-2):")
    hdr2 = f"{'Метод':<18} | {'500':>6} | {'1000':>6} | {'1500':>6} | {'2000':>6} | {'ERT(1e-2)':>9}"
    print(hdr2)
    print("-" * len(hdr2))
    for name, res in results.items():
        rates = [100.0 * np.mean([r["best_f_at"][cp] <= 1e-2 for r in res]) for cp in checkpoints]
        ert2 = compute_ert([r["hit_eval_e2"] for r in res], budget)
        print(
            f"{name:<18} | {rates[0]:5.1f}% | {rates[1]:5.1f}% | {rates[2]:5.1f}% | {rates[3]:5.1f}% | {ert2:9.0f}"
        )

    print("\nТочный тест Макнемара для f <= 1e-3 (Q-Multi-Restart против контролей):")
    q_res = results["Q-Multi-Restart"]
    for ctrl in ["IPOP-CMA (6)", "Q-Multi (no rst)"]:
        c_res = results[ctrl]
        parts = []
        for cp in checkpoints:
            qa = np.array([r["best_f_at"][cp] <= 1e-3 for r in q_res])
            ca = np.array([r["best_f_at"][cp] <= 1e-3 for r in c_res])
            p, w_q, w_c = exact_mcnemar(qa, ca)
            parts.append(f"B={cp}: +{w_q}/-{w_c} (p={p:.3g})")
        print(f"  vs {ctrl:<18} | " + " | ".join(parts))


if __name__ == "__main__":
    main(n_instances=100, budget=2000)
