"""
Build the COCO C library used by complexitylab.benchmarks.bbob.

    python -m complexitylab.benchmarks.build_coco [--version 2.8.4] [--cc gcc]

Downloads the source distribution of coco-experiment from PyPI (or uses --sdist PATH), extracts coco.c
and compiles it into complexitylab/benchmarks/_lib/ as libcoco.so (Linux), libcoco.dylib (macOS) or
coco.dll (Windows, e.g. with MinGW-w64 gcc). The same C source is used by the cocoex Python package of the
same version, so function values are identical (verified by tests/test_bbob.py).

Status: tested on Linux x86_64 with gcc. The Windows build is not yet tested.
"""
import argparse
import io
import json
import os
import platform
import subprocess
import sys
import tarfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LIBDIR = os.path.join(HERE, "_lib")


def lib_filename():
    s = platform.system()
    return {"Windows": "coco.dll", "Darwin": "libcoco.dylib"}.get(s, "libcoco.so")


def fetch_sdist(version):
    meta = json.load(urllib.request.urlopen(f"https://pypi.org/pypi/coco-experiment/{version}/json"))
    url = [u["url"] for u in meta["urls"] if u["packagetype"] == "sdist"][0]
    return urllib.request.urlopen(url).read()


def extract_coco_c(sdist_bytes, outdir):
    with tarfile.open(fileobj=io.BytesIO(sdist_bytes), mode="r:gz") as tf:
        for m in tf.getmembers():
            if m.name.endswith("src/cocoex/coco.c") or m.name.endswith("src/cocoex/coco.h"):
                data = tf.extractfile(m).read()
                with open(os.path.join(outdir, os.path.basename(m.name)), "wb") as f:
                    f.write(data)
    return os.path.join(outdir, "coco.c")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="2.8.4")
    ap.add_argument("--sdist", help="local coco_experiment-<version>.tar.gz instead of downloading")
    ap.add_argument("--cc", default="gcc")
    a = ap.parse_args()
    os.makedirs(LIBDIR, exist_ok=True)
    data = open(a.sdist, "rb").read() if a.sdist else fetch_sdist(a.version)
    src = extract_coco_c(data, LIBDIR)
    out = os.path.join(LIBDIR, lib_filename())
    cmd = [a.cc, "-O2", "-shared", "-o", out, src, "-lm"]
    if platform.system() != "Windows":
        cmd.insert(2, "-fPIC")
    print(" ".join(cmd))
    subprocess.check_call(cmd)
    with open(os.path.join(LIBDIR, "VERSION"), "w") as f:
        f.write(f"coco-experiment {a.version}\n")
    print("built", out)


if __name__ == "__main__":
    sys.exit(main())
