"""
Resumable experiment runner — computation standard of Complexity Lab (adopted 2026-12-04).

Requirements
  atomic persistence    a finished run is written completely in one SQLite transaction, or not at all
  checkpointing         re-running a block continues from the first unfinished run
  idempotency           re-running a block never creates duplicates (primary key = run key)
  deterministic replay  an interrupted and resumed computation gives the same scientific results as an
                        uninterrupted one (compare with scientific_digest(); timings and timestamps are excluded)
  portable snapshots    after each block a self-contained copy of the database is made with the SQLite backup API
                        (never by copying an open database file), together with its SHA-256

Run identity (content addressing)
  The identity of a run is a JSON object with: algorithm and parameters; problem and instance; budget and stopping
  rule; random seed; code (hash of the algorithm sources, of the shared package, of the benchmark library); and
  computational environment (Python and package versions, platform, C library). run_key = SHA-256 of its canonical
  JSON. Study and block labels are NOT part of the identity, so an identical configuration requested by two series
  is computed once and found by its key. Any change of code or environment gives new keys: results computed with
  different code are never mixed.

Typical use
    store = RunStore("data/.../study.sqlite")
    stats = execute(store, tasks, worker, study="...", block="...", processes=2, time_limit=3000)
    store.snapshot("data/.../snapshots")
  where tasks = [{"identity": {...}, "payload": ...}, ...] and worker(payload) -> (result: dict, meta: dict)
  is a module-level function (it runs in worker processes).
"""
import hashlib
import json
import math
import os
import platform
import sqlite3
import sys
import time
from datetime import datetime, timezone
from importlib import metadata
from multiprocessing import Pool

import numpy as np

# ------------------------------------------------------------------------------------------- identity helpers


def canonical(obj):
    """Canonical JSON (sorted keys, no spaces). Floats in identities use Python's shortest repr."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def run_key(identity):
    return hashlib.sha256(canonical(identity).encode()).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_files(paths, root=None):
    """Hash of several files: names (relative to root) and contents, in sorted order."""
    h = hashlib.sha256()
    for p in sorted(paths):
        name = os.path.relpath(p, root) if root else os.path.basename(p)
        h.update(name.replace(os.sep, "/").encode() + b"\0" + sha256_file(p).encode() + b"\n")
    return h.hexdigest()


def sha256_package(directory):
    """Hash of all .py files below a package directory."""
    files = [os.path.join(dp, f) for dp, _, fs in os.walk(directory) for f in fs
             if f.endswith(".py") and "__pycache__" not in dp]
    return sha256_files(files, root=directory)


def environment(packages=("numpy", "numba", "llvmlite", "scipy")):
    env = {"python": platform.python_version(), "implementation": platform.python_implementation(),
           "system": platform.system(), "machine": platform.machine(), "libc": " ".join(platform.libc_ver())}
    for p in packages:
        try:
            env[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            env[p] = None
    return env


# ------------------------------------------------------------------------------------------- result encoding


def _encode(x):
    if isinstance(x, (float, np.floating)):
        x = float(x)
        return {"f": x.hex()} if math.isfinite(x) or math.isinf(x) else {"f": "nan"}
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, np.ndarray):
        return [_encode(v) for v in x.tolist()]
    if isinstance(x, (list, tuple)):
        return [_encode(v) for v in x]
    if isinstance(x, dict):
        return {str(k): _encode(v) for k, v in x.items()}
    return x


def _decode(x):
    if isinstance(x, dict):
        if set(x) == {"f"}:
            return float("nan") if x["f"] == "nan" else float.fromhex(x["f"])
        return {k: _decode(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_decode(v) for v in x]
    return x


def encode_result(result):
    """Exact, deterministic text form (floats as hexadecimal)."""
    return canonical(_encode(result))


def decode_result(text):
    return _decode(json.loads(text))


# ------------------------------------------------------------------------------------------- store

_SCHEMA = """CREATE TABLE IF NOT EXISTS runs (
    run_key  TEXT PRIMARY KEY,
    identity TEXT NOT NULL,
    result   TEXT NOT NULL,
    meta     TEXT NOT NULL,
    study    TEXT,
    block    TEXT)"""


class RunStore:
    """SQLite store of finished runs, keyed by run_key."""

    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self.con = sqlite3.connect(path, timeout=60)
        self.con.execute("PRAGMA journal_mode=DELETE")
        self.con.execute("PRAGMA synchronous=FULL")
        with self.con:
            self.con.execute(_SCHEMA)

    def close(self):
        self.con.close()

    def done_keys(self):
        return {r[0] for r in self.con.execute("SELECT run_key FROM runs")}

    def count(self):
        return self.con.execute("SELECT COUNT(*) FROM runs").fetchone()[0]

    def put(self, key, identity_json, result_json, meta_json, study=None, block=None):
        """Atomic insert; an existing key is left unchanged (idempotency)."""
        with self.con:
            self.con.execute("INSERT OR IGNORE INTO runs VALUES (?, ?, ?, ?, ?, ?)",
                             (key, identity_json, result_json, meta_json, study, block))

    def get(self, key):
        r = self.con.execute("SELECT result FROM runs WHERE run_key = ?", (key,)).fetchone()
        return None if r is None else decode_result(r[0])

    def get_many(self, keys):
        out = {}
        keys = list(keys)
        for i in range(0, len(keys), 500):
            part = keys[i:i + 500]
            q = "SELECT run_key, result FROM runs WHERE run_key IN (%s)" % ",".join("?" * len(part))
            for k, r in self.con.execute(q, part):
                out[k] = decode_result(r)
        return out

    def meta(self, key):
        r = self.con.execute("SELECT meta FROM runs WHERE run_key = ?", (key,)).fetchone()
        return None if r is None else json.loads(r[0])

    def scientific_digest(self, keys=None):
        """SHA-256 over (run_key, result) in key order; meta (timings, timestamps) excluded."""
        h = hashlib.sha256()
        rows = self.con.execute("SELECT run_key, result FROM runs ORDER BY run_key")
        n = 0
        for k, r in rows:
            if keys is None or k in keys:
                h.update(k.encode() + b"\0" + r.encode() + b"\n")
                n += 1
        return h.hexdigest(), n

    def integrity_ok(self):
        return self.con.execute("PRAGMA integrity_check").fetchone()[0] == "ok"

    def snapshot(self, directory, label=None):
        """Self-contained copy through the SQLite backup API, plus a .sha256 file. Returns (path, sha256)."""
        os.makedirs(directory, exist_ok=True)
        stem = os.path.splitext(os.path.basename(self.path))[0]
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        name = f"{stem}_{label + '_' if label else ''}{stamp}.sqlite"
        tmp = os.path.join(directory, name + ".part")
        dst = sqlite3.connect(tmp)
        with dst:
            self.con.backup(dst)
        dst.close()
        final = os.path.join(directory, name)
        os.replace(tmp, final)
        digest = sha256_file(final)
        with open(final + ".sha256", "w") as f:
            f.write(f"{digest}  {name}\n")
        return final, digest


# ------------------------------------------------------------------------------------------- execution


def _call(args):
    worker, key, payload = args
    result, meta = worker(payload)
    return key, encode_result(result), json.dumps(meta, sort_keys=True)


def execute(store, tasks, worker, study=None, block=None, processes=2, time_limit=None, initializer=None,
            log=None):
    """Compute the tasks whose run keys are not yet in the store. Returns a summary dict.

    time_limit (seconds): no new results are accepted after it; unfinished runs are recomputed next time."""
    t0 = time.time()
    keyed, seen = [], set()
    for t in tasks:
        ident = canonical(t["identity"])
        k = hashlib.sha256(ident.encode()).hexdigest()
        if k not in seen:
            seen.add(k)
            keyed.append((k, ident, t["payload"]))
    done = store.done_keys()
    pending = [(k, i, p) for k, i, p in keyed if k not in done]
    summary = dict(requested=len(tasks), unique=len(keyed), already_done=len(keyed) - len(pending), computed=0,
                   stopped_by_time_limit=False)
    if not pending:
        summary["seconds"] = round(time.time() - t0, 1)
        return summary
    ident_of = {k: i for k, i, _ in pending}
    jobs = [(worker, k, p) for k, _, p in pending]

    def accept(key, res, meta):
        store.put(key, ident_of[key], res, meta, study, block)
        summary["computed"] += 1
        if log and summary["computed"] % 500 == 0:
            log(f"  {summary['computed']}/{len(pending)} runs, {time.time() - t0:.0f}s")

    if processes == 0:
        for job in jobs:
            if time_limit is not None and time.time() - t0 > time_limit:
                summary["stopped_by_time_limit"] = True
                break
            accept(*_call(job))
    else:
        pool = Pool(processes, initializer=initializer)
        try:
            for key, res, meta in pool.imap_unordered(_call, jobs, chunksize=1):
                accept(key, res, meta)
                if time_limit is not None and time.time() - t0 > time_limit:
                    summary["stopped_by_time_limit"] = True
                    break
        finally:
            pool.terminate()
            pool.join()
    summary["remaining"] = len(pending) - summary["computed"]
    summary["seconds"] = round(time.time() - t0, 1)
    return summary
