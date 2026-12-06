"""
Step 2 configuration (protocol revision 3). Everything here is part of the frozen state.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))                 # research/qpso/02_natural_orbitals
STEP1_ROOT = os.path.abspath(os.path.join(ROOT, "..", "01_quantum_inspired"))
sys.path.insert(0, os.path.join(STEP1_ROOT, "src"))                     # qiopt: IPOP-CMA-ES task/worker of Step 1
sys.path.insert(0, os.path.join(ROOT, "src"))
LAB = os.path.abspath(os.path.join(ROOT, "..", "..", ".."))
DATA = os.path.abspath(os.path.join(LAB, "..", "data", "qpso"))
STORE = os.path.join(DATA, "runs", "step2.sqlite")
STEP1_STORE = os.path.join(DATA, "runs", "step1.sqlite")
SNAPSHOTS = os.path.join(DATA, "runs", "snapshots")
RESULTS = os.path.join(ROOT, "results", "step2")
LINKAGE = os.path.join(RESULTS, "linkage.json")
ALPHA_V2 = os.path.join(RESULTS, "alpha_v2.json")
SCREENING = os.path.join(RESULTS, "screening.json")
GATE = os.path.join(RESULTS, "gate.json")
CONTROLS = os.path.join(RESULTS, "controls.json")
STUDY = "qpso-step2"

# Freeze. freeze.json and freeze_approval.json are written only by `make_freeze.py --approve` after the team has
# approved the SHA-256 of freeze_proposed.json. None of the three files is in the scope.
FREEZE_PROPOSED = os.path.join(HERE, "freeze_proposed.json")
FREEZE = os.path.join(HERE, "freeze.json")
FREEZE_APPROVAL = os.path.join(HERE, "freeze_approval.json")
FREEZE_SCOPE = {
    "patterns": ["requirements-lock.txt",
                 "shared/pyproject.toml",
                 "shared/src/complexitylab/**/*.py",
                 "shared/tests/*.py",
                 "research/qpso/01_quantum_inspired/src/qiopt/*.py",
                 "research/qpso/02_natural_orbitals/src/natorb/*.py",
                 "research/qpso/02_natural_orbitals/experiments/step2/*.py",
                 "research/qpso/02_natural_orbitals/tests/*.py",
                 "research/qpso/02_natural_orbitals/results/step2/*.json",
                 "research/qpso/02_natural_orbitals/protocol.md"],
    "exclude": ["*/__pycache__/*"],
}

# ---------------------------------------------------------------------------------------------- problems (Section 3)
DIMS = (5, 20)
FUNCTIONS = list(range(1, 25))
GROUPS = {1: [1, 2, 3, 4, 5], 2: [6, 7, 8, 9], 3: [10, 11, 12, 13, 14], 4: [15, 16, 17, 18, 19],
          5: [20, 21, 22, 23, 24]}
SCREENING_FUNCTIONS = [3, 4, 7, 8, 9, 10, 11, 13, 15, 19, 23, 24]
TRAINING = [6, 7, 8, 9, 10]
VALIDATION = list(range(141, 156))
CONFIRMATORY = list(range(111, 126))
CMA_LINK_INSTANCE = 81                                                   # Step 1.2 holdout instance (linkage only)
N_TARGETS = 51

# ---------------------------------------------------------------------------------------------- alpha (Section 4)
ALPHA = 0.75
V2_ALPHA_GRID = (0.5, 0.6, 0.75, 0.9, 1.05)

# ---------------------------------------------------------------------------------------------- add-ons (Section 2)
# Each entry: keyword arguments of natorb.experiment.task for a parameter value (None for no parameter).
ADDON_SPECS = {
    "E1": (lambda v: dict(e1=1, p_e=v), (0.05, 0.1, 0.2)),
    "E1-control": (lambda v: dict(e1=2, p_e=v), (0.05, 0.1, 0.2)),
    "E2": (lambda v: dict(e2=1, p_f=v), (0.1, 0.2, 0.3)),
    "E2-control": (lambda v: dict(e2=2, p_f=v), (0.1, 0.2, 0.3)),
    "E3": (lambda v: dict(e3=1, e3_par=v), (0.1, 0.3, 1.0)),
    "E3-control-entropy": (lambda v: dict(e3=2, e3_par=v), (0.1, 0.3, 1.0)),
    "E3-control-none": (lambda v: dict(e3=3), (None,)),
}
ADDONS = ("E1", "E2", "E3")
CONTROLS_OF = {"E1": ("E1-control",), "E2": ("E2-control",), "E3": ("E3-control-entropy", "E3-control-none")}
SLOT = {"E1": "E1", "E1-control": "E1", "E2": "E2", "E2-control": "E2", "E3": "E3", "E3-control-entropy": "E3",
        "E3-control-none": "E3"}

# ---------------------------------------------------------------------------------------------- gate (Section 5)
GATE_MIN_IMPROVEMENT = 0.02          # 2 percentage points of the score, mean over the 12 functions
GATE_MAX_HARM = -0.02                # observed mean change in the other dimension must not be below this
GATE_FWER = 0.05                     # Holm over the gate family (3 add-ons x 2 dimensions), one-sided
CONFIRMATORY_FWER = 0.05
F3_DRAWS = 1_000_000                 # Monte Carlo draws of the function-stratified sign-flip test (F3)
F3_SEED = 20261204
