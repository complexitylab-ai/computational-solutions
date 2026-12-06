# test_equivalence.py
"""
Bitwise equivalence of the refactored QPSO.py with the original script.

The original script is embedded below verbatim (line endings normalized to LF) together with its SHA-256,
so the test is self-contained and does not depend on version-control history.

For several seeds the original script is executed with np.random.seed(seed); its print() call at the end
of every iteration is intercepted to take a snapshot of the swarm. The refactored qpso() is run with the
same seed and record=True. After EVERY iteration the following must be bitwise identical:
x (positions), pbest, f_pbest, mbest, gbest, f_gbest.

Two configurations are checked:
  A. the original script exactly as written (objective f, 100 particles, 50 iterations, scope [-5, 5]);
  B. the same script with only parameter values replaced (20 particles, 30 iterations, non-centred scope
     [-3, 7] that exercises the restriction arithmetic, shifted Rastrigin objective).

Bitwise equality is expected within one computing environment (same NumPy build and CPU).
Run:  python test_equivalence.py      (or: pytest test_equivalence.py)
"""
import hashlib
import platform
import sys

import numpy as np

import QPSO

ORIGINAL_SHA256_LF = "6ec2b14c1553491149294348b4f15fa2eb6f84a17c8294c7026d942c6ac416ce"
ORIGINAL_SHA256_CRLF = "7774871d935b4a7e69856dc2d0ab5c1220c05b9ce137ba8f244df07901ef8543"  # file as delivered (CRLF)

ORIGINAL_SOURCE = """# QPSO.py
import numpy as np
import copy

def f(X):
    # objective function
    x=X[0]
    y=X[1]
    return x**2 - x*y + y**2 + 2*x + 4*y + 3

popsize=100 # 200 # population size
MAXITER=50 # 3000 # maximum number of iterations
dimension=2 # dimensionality of the problem
irange_l=-5 # lower bound of initialization scope
irange_r=5 # upper bound of initialization scope
xmax=5 # upper bound of the search scope
xmin=-5 # lower bound of the search scope
M=(xmax-xmin)/2 # the middle point of the search cope on each dimension
alpha=0.75 # a fixed value is used. it can be changed
runno=1 # 50 # number of times the algorithm runs

data=np.zeros((runno, MAXITER)) # the matrix recording the fitness value of gbest position at each iteration
best_iter=np.zeros(MAXITER)

# running for runno times
for run in range(runno):
    # initialization of the particle swarm
    x=copy.deepcopy((irange_r-irange_l)*np.random.rand(popsize,dimension)+irange_l) # initialize the particle position
    pbest=copy.deepcopy(x) # set the pbest position as the current position of the particle
    gbest=np.zeros(dimension).reshape(1,-1) # initialize the gbest position vector
    f_pbest=np.zeros(popsize)
    for i in range(popsize):
        f_pbest[i]=f(x[i,:]) # set the fitness value of the pbest position to be that of the current position
    g=f_pbest.argmin() # find index of the particle with gbest position
    gbest=pbest[g,:] # determine the gbest position
    f_gbest=f_pbest[g] # determine the fitness value of the gbest position

    # the following is the loop of the QPSO s search process
    for n in range(MAXITER):
        # alpha=(1.0-0.5)*(MAXITER-n)/MAXITER+0.5 # determine the value of alpha
        mbest=sum(pbest)/popsize # calculate the mbest position
        for i in range(popsize): # the following is the update of the particle s position
            fi=np.random.rand(dimension).reshape(1,-1) # generate a vector of random numbers with distribution U(0,1)
            p=fi*pbest[i,:]+(1-fi)*gbest # determine the vector local focus of the particle
            u=np.random.rand(dimension).reshape(1,-1)
            if np.random.rand() < 0.5:
                x[i,:]=p+alpha*abs(x[i,:]-mbest)*np.log(1./u)
            else:
                x[i,:]=p-alpha*abs(x[i,:]-mbest)*np.log(1./u)
            x[i,:]=x[i,:]-(xmax+xmin)/2 # these tree lines are to restrict the position in search scopes
            x[i,:]=np.sign(x[i,:])*np.minimum(np.abs(x[i,:]), M)
            x[i,:]=x[i,:]+(xmax+xmin)/2
            f_x=f(x[i,:])
            if f_x<f_pbest[i]:
                pbest[i,:]=x[i,:] # update the pbest position of the particle
                f_pbest[i]=f_x  # update the fitness value of the particle s pbest position
            if f_pbest[i]<f_gbest:
                gbest=pbest[i,:] # update the gbest position
                f_gbest=f_pbest[i] # update the fitness value of the gbest position

            # print(n, i, gbest, f(gbest), f_gbest)

        # show iteration information
        print('iteration = {0}, f_gbest = {1}'.format(n, f_gbest))
        best_iter[n]=f_gbest

    data[run, n]=f_gbest # record the fitness value of the gbest at each iteration at this run
"""

SEEDS = [0, 1, 2, 42, 2026]
KEYS = ["x", "pbest", "f_pbest", "mbest", "gbest", "f_gbest"]

# configuration B: (original line, replacement line); every original line must occur exactly once
CONFIG_B_EDITS = [
    ("popsize=100 # 200 # population size", "popsize=20"),
    ("MAXITER=50 # 3000 # maximum number of iterations", "MAXITER=30"),
    ("irange_l=-5 # lower bound of initialization scope", "irange_l=-3"),
    ("irange_r=5 # upper bound of initialization scope", "irange_r=7"),
    ("xmax=5 # upper bound of the search scope", "xmax=7"),
    ("xmin=-5 # lower bound of the search scope", "xmin=-3"),
    ("    return x**2 - x*y + y**2 + 2*x + 4*y + 3",
     "    return 20 + (x-1.5)**2 - 10*np.cos(2*np.pi*(x-1.5)) + (y+2.2)**2 - 10*np.cos(2*np.pi*(y+2.2))"),
]


def rastrigin_shifted(X):
    x = X[0]
    y = X[1]
    return 20 + (x-1.5)**2 - 10*np.cos(2*np.pi*(x-1.5)) + (y+2.2)**2 - 10*np.cos(2*np.pi*(y+2.2))


def source_config_b():
    s = ORIGINAL_SOURCE
    for old, new in CONFIG_B_EDITS:
        assert s.count(old) == 1, "line not found exactly once: " + old
        s = s.replace(old, new)
    return s


def run_original(source, seed):
    """Execute the original script; snapshot the swarm whenever it calls print() (end of each iteration)."""
    snaps = []
    ns = {"__name__": "qpso_original"}

    def capture(*args, **kwargs):
        snaps.append(dict(x=ns["x"].copy(), pbest=ns["pbest"].copy(), f_pbest=ns["f_pbest"].copy(),
                          mbest=np.array(ns["mbest"]), gbest=np.array(ns["gbest"]), f_gbest=ns["f_gbest"]))

    ns["print"] = capture
    np.random.seed(seed)
    exec(compile(source, "QPSO_original.py", "exec"), ns)
    return snaps


def same_bits(a, b):
    a = np.ascontiguousarray(np.asarray(a, dtype=np.float64))
    b = np.ascontiguousarray(np.asarray(b, dtype=np.float64))
    return a.shape == b.shape and a.tobytes() == b.tobytes()


def compare(source, kwargs, seed):
    orig = run_original(source, seed)
    ref = QPSO.qpso(seed=seed, record=True, **kwargs)
    assert len(orig) == len(ref.trace) == kwargs["maxiter"], "different number of iterations"
    for n, (a, b) in enumerate(zip(orig, ref.trace)):
        for k in KEYS:
            assert same_bits(a[k], b[k]), f"seed {seed}: '{k}' differs after iteration {n}"
    # the corrected per-iteration record equals the original f_gbest sequence
    assert same_bits([s["f_gbest"] for s in orig], ref.history), f"seed {seed}: history differs"
    # telemetry draws no random numbers and does not change the run
    plain = QPSO.qpso(seed=seed, record=False, **kwargs)
    assert same_bits(plain.history, ref.history) and same_bits(plain.gbest, ref.gbest), \
        f"seed {seed}: record=True changed the run"


KW_A = dict(func=QPSO.f, popsize=100, maxiter=50, dimension=2, irange_l=-5, irange_r=5, xmin=-5, xmax=5, alpha=0.75)
KW_B = dict(func=rastrigin_shifted, popsize=20, maxiter=30, dimension=2, irange_l=-3, irange_r=7, xmin=-3, xmax=7,
            alpha=0.75)


def test_embedded_source_is_original():
    assert hashlib.sha256(ORIGINAL_SOURCE.encode("ascii")).hexdigest() == ORIGINAL_SHA256_LF


def test_config_a():
    for seed in SEEDS:
        compare(ORIGINAL_SOURCE, KW_A, seed)


def test_config_b():
    src = source_config_b()
    for seed in SEEDS:
        compare(src, KW_B, seed)


if __name__ == "__main__":
    print(f"Python {platform.python_version()}, NumPy {np.__version__}, {platform.machine()}, {platform.system()}")
    failed = 0
    for name, fn in [("embedded source matches SHA-256 of the original", test_embedded_source_is_original),
                     (f"configuration A (original script), seeds {SEEDS}", test_config_a),
                     (f"configuration B (parameters replaced), seeds {SEEDS}", test_config_b)]:
        try:
            fn()
            print("PASS ", name)
        except AssertionError as e:
            failed += 1
            print("FAIL ", name, "->", e)
    print("ALL PASSED: search dynamics are bitwise identical" if not failed else f"{failed} CHECK(S) FAILED")
    sys.exit(1 if failed else 0)
