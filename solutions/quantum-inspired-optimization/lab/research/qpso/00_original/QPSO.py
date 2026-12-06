# QPSO.py
"""
Quantum-Behaved Particle Swarm Optimization (QPSO): historical baseline of the Complexity Lab program.

Python implementation by Mikhail Gorelkin of QPSO with the mean best position (mbest), following
    Sun, J., Feng, B., Xu, W. (2004), Particle swarm optimization with particles having quantum behavior;
    Sun, J., Xu, W., Feng, B. (2004), A global search strategy of quantum-behaved particle swarm optimization.

This file is a software refactoring of the original script. The search dynamics are unchanged:
the update rule, the order of all random draws, the order of state updates and the floating-point
expressions are the same as in the original script (bitwise equality is checked by test_equivalence.py).

Software changes only:
  * the algorithm is a function, qpso(), so it can be imported (objective, bounds and parameters are arguments);
  * reproducibility: a seed selects a numpy RandomState, which produces the same stream as np.random.seed;
  * the per-iteration record of f(gbest) is stored correctly (in the original, data[run, n] was written
    after the iteration loop, so only the last iteration was recorded);
  * optional telemetry (record=True) of the swarm state after every iteration; it draws no random numbers;
  * gbest is stored as a copy instead of a view of a pbest row (provably the same values, see README);
  * the particle update is one function, propose(), shared by the optimizer and by demo.py.

Run as a script, it repeats the original experiment (objective f below, 100 particles, 50 iterations).
"""
import numpy as np


def f(X):
    # objective function of the original script
    x = X[0]
    y = X[1]
    return x**2 - x*y + y**2 + 2*x + 4*y + 3


def propose(x_i, pbest_i, gbest, mbest, alpha, rng):
    """One QPSO move of a particle, before the restriction to the search scope.

    Local attractor p = fi * pbest_i + (1 - fi) * gbest with fi ~ U(0,1) per coordinate, then
    x = p +/- alpha * |x_i - mbest| * ln(1/u) with u ~ U(0,1) per coordinate and ONE random sign
    for the whole particle (as in the original script). Random draws, in order: fi, u, sign.
    Returns an array of shape (1, dimension).
    """
    dimension = x_i.shape[-1]
    fi = rng.rand(dimension).reshape(1, -1)        # vector of random numbers with distribution U(0,1)
    p = fi*pbest_i + (1-fi)*gbest                  # local attractor of the particle
    u = rng.rand(dimension).reshape(1, -1)
    if rng.rand() < 0.5:
        return p + alpha*abs(x_i - mbest)*np.log(1./u)
    else:
        return p - alpha*abs(x_i - mbest)*np.log(1./u)


def restrict(v, xmin, xmax):
    """Restriction to the search scope [xmin, xmax], same three operations as in the original script."""
    M = (xmax - xmin)/2                            # half-width of the search scope
    v = v - (xmax + xmin)/2
    v = np.sign(v)*np.minimum(np.abs(v), M)
    v = v + (xmax + xmin)/2
    return v


class QPSOResult:
    """gbest, f_gbest, history (f_gbest after each iteration) and, if requested, the swarm states:
    initial (after initialization) and trace (after every iteration)."""

    def __init__(self, gbest, f_gbest, history, trace=None, initial=None):
        self.gbest = gbest
        self.f_gbest = f_gbest
        self.history = history
        self.trace = trace
        self.initial = initial

    def __repr__(self):
        return f"QPSOResult(f_gbest={self.f_gbest!r}, gbest={self.gbest!r})"


def qpso(func=f, popsize=100, maxiter=50, dimension=2, irange_l=-5, irange_r=5, xmin=-5, xmax=5,
         alpha=0.75, seed=None, record=False, verbose=False):
    """Run QPSO once.

    func      objective, called with a 1-D array of length `dimension`
    irange_*  lower/upper bound of the initialization scope
    xmin/xmax lower/upper bound of the search scope
    alpha     contraction-expansion coefficient (fixed, as in the original script)
    seed      int or None; RandomState(seed) gives the same stream as np.random.seed(seed)
    record    if True, result.initial holds the swarm after initialization (x, pbest, f_pbest, gbest, f_gbest)
              and result.trace holds, after every iteration, copies of
              x, pbest, f_pbest, mbest (used in that iteration), gbest, f_gbest
    """
    rng = np.random.RandomState(seed)
    # initialization of the particle swarm
    x = (irange_r - irange_l)*rng.rand(popsize, dimension) + irange_l   # particle positions
    pbest = x.copy()                                                     # pbest = current positions
    f_pbest = np.zeros(popsize)
    for i in range(popsize):
        f_pbest[i] = func(x[i, :])
    g = f_pbest.argmin()                                                 # particle with the gbest position
    gbest = pbest[g, :].copy()
    f_gbest = f_pbest[g]

    history = np.zeros(maxiter)
    trace = [] if record else None
    initial = dict(x=x.copy(), pbest=pbest.copy(), f_pbest=f_pbest.copy(), gbest=gbest.copy(),
                   f_gbest=f_gbest) if record else None
    for n in range(maxiter):
        mbest = sum(pbest)/popsize                                       # mean best position
        for i in range(popsize):
            x[i, :] = propose(x[i, :], pbest[i, :], gbest, mbest, alpha, rng)
            x[i, :] = restrict(x[i, :], xmin, xmax)
            f_x = func(x[i, :])
            if f_x < f_pbest[i]:
                pbest[i, :] = x[i, :]                                    # update pbest of the particle
                f_pbest[i] = f_x
            if f_pbest[i] < f_gbest:
                gbest = pbest[i, :].copy()                               # update gbest (asynchronously)
                f_gbest = f_pbest[i]
        history[n] = f_gbest
        if verbose:
            print('iteration = {0}, f_gbest = {1}'.format(n, f_gbest))
        if record:
            trace.append(dict(x=x.copy(), pbest=pbest.copy(), f_pbest=f_pbest.copy(), mbest=mbest.copy(),
                              gbest=gbest.copy(), f_gbest=f_gbest))
    return QPSOResult(gbest, f_gbest, history, trace, initial)


if __name__ == "__main__":
    # the experiment of the original script
    popsize = 100      # population size
    MAXITER = 50       # maximum number of iterations
    dimension = 2      # dimensionality of the problem
    runno = 1          # number of times the algorithm runs
    data = np.zeros((runno, MAXITER))   # fitness value of gbest at each iteration of each run
    for run in range(runno):
        res = qpso(f, popsize=popsize, maxiter=MAXITER, dimension=dimension, alpha=0.75, verbose=True)
        data[run, :] = res.history
    print("gbest =", res.gbest, " f_gbest =", res.f_gbest)
