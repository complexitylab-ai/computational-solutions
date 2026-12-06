"""
Research freeze — Complexity Lab standard (adopted 2026-12-04, Step 1.2c of the QPSO study).

Before the confirmatory (holdout) computations of a study, the state that defines the computations and their
analysis is frozen. A freeze document (JSON) contains:

  scope        the file patterns (relative to the lab root) that define the frozen state, and exclusions
  files        the SHA-256 of every file matched by the scope; the manifest must be COMPLETE: the files that match
               the scope now must be exactly the listed ones (no missing, no additional files)
  computation  the computational identity used in run keys: code hashes (including the benchmark library binary)
               and the computational environment
  context      informational facts at proposal time (e.g. the state of the run store)
  content_sha256  SHA-256 of the canonical JSON of the document without this field (self-consistency)

Life cycle
  propose  -> freeze_proposed.json. The team reviews it and approves the SHA-256 of that FILE.
  approve  -> accepts only a proposal whose file has exactly the approved SHA-256, is self-consistent and still
              matches the current state; copies it byte for byte to freeze.json and writes the approval document
              (freeze_approval.json). The approval document lies outside the scope, so recording the approval does
              not change the approved state (no circular dependency between a manifest and the protocol text).
  verify   -> before any confirmatory computation. Returns the list of problems; an empty list means the frozen
              state is in place. Any problem must refuse the computation.

The freeze protects against accidental changes and makes every intended change explicit (a new amendment and a new
freeze). It is not a cryptographic protection against deliberate forgery.
"""
import fnmatch
import glob
import hashlib
import json
import os
from datetime import datetime, timezone

FORMAT = "complexitylab-freeze/2"
APPROVAL_FORMAT = "complexitylab-freeze-approval/1"


# ------------------------------------------------------------------------------------------- helpers


def _canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def content_sha256(doc):
    return hashlib.sha256(_canonical({k: v for k, v in doc.items() if k != "content_sha256"}).encode()).hexdigest()


def _dump(doc):
    """Deterministic, readable file form (the approved SHA-256 is the SHA-256 of these bytes)."""
    return (json.dumps(doc, sort_keys=True, indent=1, ensure_ascii=True, allow_nan=False) + "\n").encode()


def _write_bytes(path, data):
    tmp = path + ".part"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def scan(root, scope):
    """{relative path: SHA-256} of every file matched by scope["patterns"] and not by scope["exclude"]."""
    files = {}
    for pat in scope["patterns"]:
        for p in glob.glob(os.path.join(root, pat), recursive=True):
            if not os.path.isfile(p):
                continue
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            if any(fnmatch.fnmatch(rel, ex) for ex in scope.get("exclude", ())):
                continue
            files[rel] = sha256_file(p)
    return dict(sorted(files.items()))


def _flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(_flatten(v, key + "."))
        else:
            out[key] = v
    return out


def _diff(frozen, current):
    a, b = _flatten(frozen), _flatten(current)
    return sorted(k for k in set(a) | set(b) if a.get(k, "<absent>") != b.get(k, "<absent>"))


# ------------------------------------------------------------------------------------------- life cycle


def propose(path, root, scope, computation, study, context=None):
    """Write the proposal; returns (file SHA-256, document)."""
    files = scan(root, scope)
    if not files:
        raise ValueError("the scope matches no files")
    doc = dict(format=FORMAT, study=study, created_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
               scope=scope, files=files, computation=computation, context=context or {})
    doc["content_sha256"] = content_sha256(doc)
    data = _dump(doc)
    _write_bytes(path, data)
    return hashlib.sha256(data).hexdigest(), doc


def check_document(doc, root, scope, computation=None):
    """Problems of a freeze document against the current state (files, scope; computation if given)."""
    problems = []
    if doc.get("format") != FORMAT:
        problems.append(f"unknown freeze format {doc.get('format')!r}")
    if doc.get("content_sha256") != content_sha256(doc):
        problems.append("content_sha256 does not match the document (edited or corrupted)")
    if doc.get("scope") != scope:
        problems.append("the frozen scope differs from the scope declared by the study")
    files = doc.get("files") or {}
    if not files:
        problems.append("the manifest lists no files")
    current = scan(root, scope)
    missing = sorted(set(files) - set(current))
    extra = sorted(set(current) - set(files))
    changed = sorted(f for f in set(files) & set(current) if files[f] != current[f])
    if missing:
        problems.append(f"frozen files missing now: {missing}")
    if extra:
        problems.append(f"files in the scope but not in the manifest (incomplete manifest): {extra}")
    if changed:
        problems.append(f"files changed since the freeze: {changed}")
    if computation is not None:
        if not doc.get("computation"):
            problems.append("the freeze records no computational identity")
        else:
            d = _diff(doc["computation"], computation)
            if d:
                problems.append(f"computational identity differs from the frozen one: {d}")
    return problems


def approve(proposal_path, freeze_path, approval_path, approved_sha256, approved_by, root, scope, computation,
            decision=""):
    """Approve exactly the reviewed proposal. Returns the approval document; raises ValueError on any problem."""
    if os.path.exists(freeze_path) or os.path.exists(approval_path):
        raise ValueError("a freeze is already in place; a new freeze needs a new amendment and explicit removal")
    if not approved_by.strip():
        raise ValueError("approved_by is required (who approved, which decision)")
    with open(proposal_path, "rb") as f:
        data = f.read()
    actual = hashlib.sha256(data).hexdigest()
    if actual != approved_sha256.lower():
        raise ValueError(f"the proposal has SHA-256 {actual}, not the approved {approved_sha256}")
    doc = json.loads(data)
    problems = check_document(doc, root, scope, computation)
    if problems:
        raise ValueError("the proposal no longer matches the current state: " + "; ".join(problems))
    _write_bytes(freeze_path, data)
    approval = dict(format=APPROVAL_FORMAT, freeze_file=os.path.basename(freeze_path), freeze_sha256=actual,
                    content_sha256=doc["content_sha256"], study=doc["study"],
                    approved_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    approved_by=approved_by, decision=decision)
    _write_bytes(approval_path, _dump(approval))
    return approval


def verify(freeze_path, approval_path, root, scope, computation=None):
    """Problems of the approved freeze against the current state; [] if the frozen state is in place.
    computation=None skips the comparison of the computational identity (analysis on another machine)."""
    if not os.path.exists(freeze_path):
        return [f"no approved freeze ({os.path.basename(freeze_path)} missing)"]
    if not os.path.exists(approval_path):
        return [f"no approval document ({os.path.basename(approval_path)} missing)"]
    try:
        with open(approval_path) as f:
            approval = json.load(f)
        with open(freeze_path, "rb") as f:
            data = f.read()
        doc = json.loads(data)
    except (OSError, ValueError) as e:
        return [f"unreadable freeze or approval: {e}"]
    problems = []
    if approval.get("format") != APPROVAL_FORMAT:
        problems.append(f"unknown approval format {approval.get('format')!r}")
    if approval.get("freeze_sha256") != hashlib.sha256(data).hexdigest():
        problems.append("freeze.json is not the approved file (SHA-256 differs from the approval document)")
    return problems + check_document(doc, root, scope, computation)


def load(freeze_path):
    with open(freeze_path) as f:
        return json.load(f)


__all__ = ["FORMAT", "APPROVAL_FORMAT", "scan", "propose", "approve", "verify", "check_document", "content_sha256",
           "sha256_file", "load"]
