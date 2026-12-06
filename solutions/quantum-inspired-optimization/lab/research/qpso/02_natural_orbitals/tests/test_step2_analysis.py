"""
Tests of the Step 2 selection and analysis code (experiments/step2).

  1. one-sided exact sign-flip test = brute-force enumeration;
  2. stratified Monte Carlo sign-flip test agrees with the exact enumeration on small problems;
  3. selection rule (targets -> AUC -> smaller value) and gate pass rule;
  4. analyze_counts on synthetic data: structure, signs of effects, Holm, report rendering;
  5. the confirmatory design follows the selection files; S1 only where alpha_V2 != 0.75;
  6. guards: no block except 'confirmatory' uses 111-125; the confirmatory block and the analysis are refused
     without the approved freeze.

Run: python tests/test_step2_analysis.py
"""
import itertools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "experiments", "step2"))
import config  # noqa: E402,F401
import analysis_lib as AL  # noqa: E402
import analyze  # noqa: E402
import tasks  # noqa: E402
from config import ALPHA, CONFIRMATORY, DIMS, FUNCTIONS  # noqa: E402


def test_onesided_exact():
    rng = np.random.default_rng(1)
    for F in (1, 3, 6, 9):
        for _ in range(20):
            a = rng.integers(0, 51, size=(F, 3)); b = rng.integers(0, 51, size=(F, 3))
            D = (b - a).sum(axis=1); T = D.sum()
            brute = np.mean([np.dot(s, D) >= T for s in itertools.product((-1, 1), repeat=F)])
            assert abs(AL.signflip_exact_greater(a, b) - brute) < 1e-15, (F, D)
    a = np.zeros((12, 15), dtype=int); b = a + 1
    assert AL.signflip_exact_greater(a, b) == 1 / 4096
    assert AL.signflip_exact_greater(b, a) == 1.0


def test_stratified_mc():
    rng = np.random.default_rng(2)
    for _ in range(5):
        a = rng.integers(0, 51, size=(2, 4)); b = rng.integers(0, 51, size=(2, 4))
        d = (b - a).ravel(); T = abs(d.sum())
        exact = np.mean([abs(np.dot(s, d)) >= T for s in itertools.product((-1, 1), repeat=d.size)])
        mc = AL.stratified_signflip_mc(a, b, 200000, 7)
        assert abs(mc - exact) < 0.005, (mc, exact)
    assert AL.stratified_signflip_mc(np.zeros((2, 3)), np.zeros((2, 3)), 1000, 1) == 1.0


def test_selection_and_gate_rules():
    rows = [dict(value=0.3, targets=10, auc=1.0), dict(value=0.1, targets=10, auc=1.0),
            dict(value=0.2, targets=9, auc=5.0)]
    assert AL.select_best(rows)["value"] == 0.1
    rows[0]["auc"] = 1.5
    assert AL.select_best(rows)["value"] == 0.3
    assert AL.select_best([dict(value=None, targets=1, auc=0.0)])["value"] is None
    T = {("E", 5): dict(mean_diff=0.03, significant=True), ("E", 20): dict(mean_diff=-0.019, significant=False)}
    assert AL.gate_decision(T, "E", (5, 20), 0.02, -0.02) == (True, 5)
    T[("E", 20)]["mean_diff"] = -0.021
    assert AL.gate_decision(T, "E", (5, 20), 0.02, -0.02) == (False, None)
    T[("E", 20)] = dict(mean_diff=0.05, significant=True)
    assert AL.gate_decision(T, "E", (5, 20), 0.02, -0.02)[0]
    T = {("E", 5): dict(mean_diff=0.019, significant=True), ("E", 20): dict(mean_diff=0.0, significant=False)}
    assert AL.gate_decision(T, "E", (5, 20), 0.02, -0.02) == (False, None)
    T = {("E", 5): dict(mean_diff=0.03, significant=False), ("E", 20): dict(mean_diff=0.0, significant=False)}
    assert AL.gate_decision(T, "E", (5, 20), 0.02, -0.02) == (False, None)


def _synthetic():
    rng = np.random.default_rng(3)
    base = rng.integers(5, 40, size=(24, 15))
    shift = {"V1": -3, "V2": 0, "V3": 4, "V4": 6, "historical": -5, "IPOP-CMA-ES": 9, "V2-alpha-tuned": 1,
             "final": 8, "final-without-E2": 6, "final-E2-as-E2-control": 7}
    C = {}
    for d in DIMS:
        C[d] = {}
        for lab, s in shift.items():
            if lab == "V2-alpha-tuned" and d == 20:
                continue
            noise = rng.integers(-1, 2, size=base.shape)
            c = np.clip(base + s + noise, 0, 51).astype(np.int64)
            C[d][lab] = (c, c / 51.0 * 0.5)
    return C


def test_analyze_counts_synthetic():
    C = _synthetic()
    doc = analyze.analyze_counts(C, ["E2"], draws=20000)
    for d in DIMS:
        f1 = {r["label"]: r for r in doc["F1"][d]}
        assert f1["V4 vs V2"]["mean_diff"] > 0.1 and f1["V4 vs V2"]["significant"]
        assert f1["V3 vs V2"]["mean_diff"] > 0.05 and f1["V3 vs V2"]["significant"]
        assert doc["F2"][d][0]["mean_diff"] > 0.2 and doc["F2"][d][0]["significant"]
        assert doc["F4"][d][0]["label"] == "final vs final-without-E2" and doc["F4"][d][0]["mean_diff"] > 0
        assert doc["F5"][d][0]["control"] == "E2-control"
        labels = [r["label"] for r in doc["secondary"][d]]
        assert ("V4 vs V2-alpha-tuned" in labels) == (d == 5)
    assert len(doc["F3"]) == 10 and all(r["mean_diff"] > 0 for r in doc["F3"])
    text = analyze.report(__import__("json").loads(__import__("complexitylab.runner", fromlist=["x"]).canonical(doc)))
    assert "F1" in text and "Mean scores" in text and "| final |" in text
    doc0 = analyze.analyze_counts(C, [], draws=2000)
    assert doc0["F4"] == {} and doc0["F5"] == {}


def test_design_follows_selection_files():
    a2 = tasks.alpha_v2()
    sel = tasks.selected_settings()
    passed = tasks.passed_addons()
    dsg = tasks.design()
    for d in DIMS:
        cfg = dsg[d]
        assert ("V2-alpha-tuned" in cfg) == (a2[d] != ALPHA)
        assert cfg["final"][3] == {n: sel[n][d] for n in passed}
        for k in ("V1", "V2", "V3", "V4", "historical"):
            assert cfg[k][2] == ALPHA and cfg[k][3] == {}
    test_design_follows_selection_files.report = f"alpha_V2 {a2}; passed {passed}"


def test_guards():
    for name, (make, needs_freeze, allowed) in tasks.BLOCKS.items():
        if name == "confirmatory":
            assert needs_freeze and allowed == set(CONFIRMATORY)
            continue
        assert not needs_freeze and not (allowed & set(CONFIRMATORY))
        try:
            ts = make()
        except SystemExit:
            continue
        assert not ({t["identity"]["problem"]["instance"] for t in ts} & set(CONFIRMATORY)), name
    import freeze_guard
    import run_block
    if freeze_guard.problems(with_computation=False):          # not frozen (the state before the approval)
        try:
            run_block.check_freeze()
            raise AssertionError("confirmatory block not refused")
        except SystemExit:
            pass
        old = sys.argv
        try:
            sys.argv = ["analyze.py"]
            analyze.main()
            raise AssertionError("analysis not refused")
        except SystemExit:
            pass
        finally:
            sys.argv = old
    assert set(FUNCTIONS) == set(range(1, 25))


if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS ", name, getattr(fn, "report", ""))
            except AssertionError as e:
                failed += 1
                print("FAIL ", name, "->", e)
    print("ALL PASSED" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)
