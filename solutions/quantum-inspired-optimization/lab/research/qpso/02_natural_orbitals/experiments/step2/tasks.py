"""
Task lists of Step 2 (protocol revision 3, Section 5). Results are always looked up by run key (content address).

Add-on settings are dicts {name: value} with names from config.ADDON_SPECS (value None for 'E3-control-none').
The selections made by selection.py (alpha_v2.json, screening.json, gate.json, controls.json) define the later blocks.

The computational identity in a run key (code hashes, COCO binary, environment) is by default the one of this
machine; use_computation() fixes it to a recorded identity (from a selection file or freeze.json), so that run keys can
be rebuilt on any machine.
"""
import copy
import json
import os

from config import (ADDONS, ADDON_SPECS, ALPHA, ALPHA_V2, CMA_LINK_INSTANCE, CONFIRMATORY, CONTROLS, CONTROLS_OF, DIMS,
                    FUNCTIONS, GATE, SCREENING, SCREENING_FUNCTIONS, SLOT, TRAINING, V2_ALPHA_GRID, VALIDATION)
from natorb import experiment as X
from qiopt import experiment as QX

_FIXED = {}


def use_computation(computation):
    """Build run keys with a recorded computational identity {"qpso": {...}, "cma": {...}}; None: this machine."""
    _FIXED.clear()
    _FIXED.update(copy.deepcopy(computation or {}))


def _fixed(t, kind):
    if kind in _FIXED:
        t["identity"]["code"] = copy.deepcopy(_FIXED[kind]["code"])
        t["identity"]["environment"] = copy.deepcopy(_FIXED[kind]["environment"])
    return t


def current_computation():
    q, c = X.task("V4", ALPHA, 1, 5, 6)["identity"], QX.cma_task(1, 5, 6)["identity"]
    return copy.deepcopy({"qpso": {"code": q["code"], "environment": q["environment"]},
                          "cma": {"code": c["code"], "environment": c["environment"]}})


def kwargs_of(settings):
    kw, slots = {}, set()
    for name, v in sorted((settings or {}).items()):
        if SLOT[name] in slots:
            raise ValueError(f"two settings for slot {SLOT[name]}: {settings}")
        slots.add(SLOT[name])
        kw.update(ADDON_SPECS[name][0](v))
    return kw


def qpso(variant, alpha, f, d, inst, settings=None):
    t = _fixed(X.task(variant, alpha, f, d, inst, **kwargs_of(settings)), "qpso")
    t["payload"] = ("qpso", t["payload"])            # the payload is not part of the identity
    return t


def cma(f, d, inst):
    t = _fixed(QX.cma_task(f, d, inst), "cma")
    t["payload"] = ("cma", t["payload"])
    return t


def _load(path, what):
    if not os.path.exists(path):
        raise SystemExit(f"{os.path.basename(path)} missing: run selection.py {what} first")
    with open(path) as fh:
        return json.load(fh)


def by_dim(doc_part):
    """JSON object with dimension keys -> {int(d): value}."""
    return {int(k): v for k, v in doc_part.items()}


# ------------------------------------------------------------------------------------------------ stage task lists
def linkage_tasks():
    return ([qpso("V4", ALPHA, f, d, i) for d in DIMS for f in FUNCTIONS for i in TRAINING]
            + [qpso("historical", ALPHA, f, d, i) for d in DIMS for f in FUNCTIONS for i in TRAINING]
            + [cma(f, d, CMA_LINK_INSTANCE) for d in DIMS for f in FUNCTIONS])


def alpha_v2_tasks():
    return [qpso("V2", a, f, d, i) for d in DIMS for a in V2_ALPHA_GRID for f in FUNCTIONS for i in TRAINING]


def screening_tasks():
    out = [qpso("V4", ALPHA, f, d, i) for d in DIMS for f in SCREENING_FUNCTIONS for i in TRAINING]
    for name in ADDONS:
        for v in ADDON_SPECS[name][1]:
            out += [qpso("V4", ALPHA, f, d, i, {name: v}) for d in DIMS for f in SCREENING_FUNCTIONS for i in TRAINING]
    return out


def selected_settings():
    """{add-on: {d: value}} from screening.json."""
    doc = _load(SCREENING, "screening")
    return {name: by_dim(doc["selected"][name]) for name in ADDONS}


def gate_tasks():
    sel = selected_settings()
    out = [qpso("V4", ALPHA, f, d, i) for d in DIMS for f in SCREENING_FUNCTIONS for i in VALIDATION]
    for name in ADDONS:
        out += [qpso("V4", ALPHA, f, d, i, {name: sel[name][d]}) for d in DIMS for f in SCREENING_FUNCTIONS
                for i in VALIDATION]
    return out


def passed_addons():
    doc = _load(GATE, "gate")
    return [name for name in ADDONS if doc["decision"][name]["passed"]]


def controls_tasks():
    out = []
    for name in passed_addons():
        for c in CONTROLS_OF[name]:
            for v in ADDON_SPECS[c][1]:
                out += [qpso("V4", ALPHA, f, d, i, {c: v}) for d in DIMS for f in SCREENING_FUNCTIONS
                        for i in TRAINING]
    return out


def alpha_v2():
    return {d: v["alpha"] for d, v in by_dim(_load(ALPHA_V2, "alpha")["selected"]).items()}


def control_settings():
    """{control: {d: value}} for the controls of passed add-ons (controls.json)."""
    if not passed_addons():
        return {}
    doc = _load(CONTROLS, "controls")
    return {c: by_dim(v) for c, v in doc["selected"].items()}


def design():
    """Confirmatory configurations per dimension: {d: {label: ("qpso", variant, alpha, settings) | ("cma",)}}.
    Labels: V1-V4 (alpha 0.75), historical, IPOP-CMA-ES, V2-alpha-tuned (only if alpha_V2 != 0.75), final (V4 plus
    the passed add-ons; = V4 if none passed), final-without-<add-on> (leave-one-out) and final-<add-on>-as-<control>
    (the add-on replaced by its classical control)."""
    a2 = alpha_v2()
    sel = selected_settings()
    passed = passed_addons()
    ctl = control_settings()
    out = {}
    for d in DIMS:
        cfg = {v: ("qpso", v, ALPHA, {}) for v in ("V1", "V2", "V3", "V4")}
        cfg["historical"] = ("qpso", "historical", ALPHA, {})
        cfg["IPOP-CMA-ES"] = ("cma",)
        if a2[d] != ALPHA:
            cfg["V2-alpha-tuned"] = ("qpso", "V2", a2[d], {})
        final = {name: sel[name][d] for name in passed}
        cfg["final"] = ("qpso", "V4", ALPHA, final)
        for name in passed:
            cfg[f"final-without-{name}"] = ("qpso", "V4", ALPHA, {k: v for k, v in final.items() if k != name})
            for c in CONTROLS_OF[name]:
                s = {k: v for k, v in final.items() if k != name}
                s[c] = ctl[c][d]
                cfg[f"final-{name}-as-{c}"] = ("qpso", "V4", ALPHA, s)
        out[d] = cfg
    return out


def config_tasks(spec, d, functions, instances):
    if spec[0] == "cma":
        return [cma(f, d, i) for f in functions for i in instances]
    _, variant, alpha, settings = spec
    return [qpso(variant, alpha, f, d, i, settings) for f in functions for i in instances]


def confirmatory_tasks():
    out = []
    for d, cfg in design().items():
        for spec in cfg.values():
            out += config_tasks(spec, d, FUNCTIONS, CONFIRMATORY)
    return out


# (task list, kind, needs approved freeze, allowed instances)
BLOCKS = {
    "linkage": (linkage_tasks, False, set(TRAINING) | {CMA_LINK_INSTANCE}),
    "alpha-v2": (alpha_v2_tasks, False, set(TRAINING)),
    "screening": (screening_tasks, False, set(TRAINING)),
    "gate": (gate_tasks, False, set(VALIDATION)),
    "controls": (controls_tasks, False, set(TRAINING)),
    "confirmatory": (confirmatory_tasks, True, set(CONFIRMATORY)),
}
