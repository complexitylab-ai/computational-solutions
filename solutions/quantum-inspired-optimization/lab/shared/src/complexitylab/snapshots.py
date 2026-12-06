"""
Verify a store snapshot and restore the working store from it (computation standard, point 6).

    python -m complexitylab.snapshots verify  <snapshot.sqlite>
    python -m complexitylab.snapshots restore <snapshot.sqlite> <store.sqlite> [--force]

verify   checks the snapshot against its .sha256 file and with SQLite's integrity check; prints the number of runs
         and the scientific digest (SHA-256 over run keys and results; timings excluded).
restore  verifies the snapshot, then makes the working store an exact copy of it through the SQLite backup API
         (never a plain file copy). An existing store is first saved next to it as
         <store>.before_restore_<UTC time>.sqlite. If the existing store holds runs that the snapshot does not, the
         restore is refused unless --force is given (those runs would otherwise disappear from the working store).
         Afterwards the restored store is checked: same runs, same scientific digest as the snapshot.
"""
import argparse
import os
import sqlite3
import sys
from datetime import datetime, timezone

from .runner import RunStore, sha256_file


def _open_ro(path):
    """A RunStore view on an existing database, opened read-only (nothing is written to it)."""
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    s = RunStore.__new__(RunStore)
    s.path = path
    s.con = sqlite3.connect(f"file:{os.path.abspath(path)}?mode=ro", uri=True)
    return s


def verify(snapshot):
    """Returns dict(runs, digest, sha256); raises ValueError if the snapshot is not intact."""
    side = snapshot + ".sha256"
    if not os.path.exists(side):
        raise ValueError(f"{os.path.basename(side)} missing: the snapshot cannot be verified")
    with open(side) as f:
        expected = f.read().split()[0].lower()
    actual = sha256_file(snapshot)
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch: file {actual}, recorded {expected}")
    s = _open_ro(snapshot)
    try:
        if not s.integrity_ok():
            raise ValueError("SQLite integrity check failed")
        digest, n = s.scientific_digest()
    finally:
        s.close()
    return dict(runs=n, digest=digest, sha256=actual)


def restore(snapshot, store, force=False):
    """Make `store` an exact copy of the verified `snapshot`. Returns a summary dict."""
    info = verify(snapshot)
    saved = None
    if os.path.exists(store):
        old = _open_ro(store)
        snap = _open_ro(snapshot)
        try:
            only_old = old.done_keys() - snap.done_keys()
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            saved = f"{os.path.splitext(store)[0]}.before_restore_{stamp}.sqlite"
            if only_old and not force:
                raise ValueError(f"the working store holds {len(only_old)} runs that the snapshot does not; "
                                 "refused (use --force to replace it anyway; it is saved first)")
            dst = sqlite3.connect(saved)
            with dst:
                old.con.backup(dst)
            dst.close()
        finally:
            old.close()
            snap.close()
    os.makedirs(os.path.dirname(os.path.abspath(store)), exist_ok=True)
    tmp = store + ".part"
    if os.path.exists(tmp):
        os.remove(tmp)
    src = _open_ro(snapshot)
    dst = sqlite3.connect(tmp)
    with dst:
        src.con.backup(dst)
    dst.close()
    src.close()
    os.replace(tmp, store)
    chk = _open_ro(store)
    try:
        digest, n = chk.scientific_digest()
        ok = chk.integrity_ok()
    finally:
        chk.close()
    if not ok or n != info["runs"] or digest != info["digest"]:
        raise ValueError("the restored store differs from the snapshot")
    return dict(store=store, runs=n, digest=digest, previous_store_saved_as=saved)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verify")
    v.add_argument("snapshot")
    r = sub.add_parser("restore")
    r.add_argument("snapshot")
    r.add_argument("store")
    r.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "verify":
            i = verify(a.snapshot)
            print(f"OK  {os.path.basename(a.snapshot)}: {i['runs']} runs, SHA-256 {i['sha256']}, "
                  f"scientific digest {i['digest']}")
        else:
            i = restore(a.snapshot, a.store, a.force)
            print(f"OK  restored {i['store']}: {i['runs']} runs, scientific digest {i['digest']}")
            if i["previous_store_saved_as"]:
                print(f"    previous store saved as {i['previous_store_saved_as']}")
    except (ValueError, FileNotFoundError) as e:
        print(f"FAILED: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
