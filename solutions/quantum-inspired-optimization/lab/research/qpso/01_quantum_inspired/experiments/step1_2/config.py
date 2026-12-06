"""
Step 1.2 configuration (protocol, Amendments 1 and 2). Everything here is part of the frozen state (Amendment 3).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.path.abspath(os.path.join(ROOT, "..", "..", "..", "..", "data", "qpso"))
STORE = os.path.join(DATA, "runs", "step1.sqlite")
SNAPSHOTS = os.path.join(DATA, "runs", "snapshots")
RESULTS = os.path.join(ROOT, "results", "step1_2")
TUNED_ALPHA = os.path.join(RESULTS, "tuned_alpha.json")       # output of tune.py, part of the freeze
LAB = os.path.abspath(os.path.join(ROOT, "..", "..", ".."))

# Freeze (Amendment 3). freeze.json and freeze_approval.json are written only by `make_freeze.py --approve` after the
# team has approved the SHA-256 of freeze_proposed.json. None of the three files is in the scope.
FREEZE_PROPOSED = os.path.join(HERE, "freeze_proposed.json")
FREEZE = os.path.join(HERE, "freeze.json")
FREEZE_APPROVAL = os.path.join(HERE, "freeze_approval.json")
FREEZE_SCOPE = {
    "patterns": ["requirements-lock.txt",
                 "shared/pyproject.toml",
                 "shared/src/complexitylab/**/*.py",
                 "shared/tests/*.py",
                 "research/qpso/01_quantum_inspired/src/qiopt/*.py",
                 "research/qpso/01_quantum_inspired/experiments/step1_2/*.py",
                 "research/qpso/01_quantum_inspired/tests/*.py",
                 "research/qpso/01_quantum_inspired/results/step1_2/tuned_alpha.json",
                 "research/qpso/01_quantum_inspired/protocol.md"],
    "exclude": ["*/__pycache__/*"],
}

KERNELS = ["laplace", "gauss", "airy", "logistic", "square", "t3", "cauchy"]
LAPLACE = 0
BASES = {0: "historical", 1: "noqpso"}
DIMS = (5, 20)
FUNCTIONS = list(range(1, 25))
TRAINING = [6, 7, 8, 9, 10]
HOLDOUT = list(range(81, 96))
HISTORICAL = [1, 2, 3, 4, 5] + list(range(71, 81))
SERIES_A_ALPHAS = (0.5, 0.75, 1.0)
TUNING_GRID = (0.3, 0.4, 0.5, 0.6, 0.75, 0.9, 1.05, 1.2, 1.35)     # Amendment 2 (was 0.4 ... 1.2)
INITIAL_TUNING_GRID = (0.4, 0.5, 0.6, 0.75, 0.9, 1.05, 1.2)       # Amendment 1, for the report only
N_TARGETS = 51
