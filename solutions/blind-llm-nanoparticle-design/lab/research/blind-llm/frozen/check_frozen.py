"""Check the frozen files against the SHA-256 values recorded when series v3 was fixed (results/v3_prereg_sha256.txt).
Run from the research folder:  python3 frozen/check_frozen.py"""
import hashlib
rec = [l.split() for l in open("results/v3_prereg_sha256.txt") if len(l.split()) == 2 and len(l.split()[0]) == 64]
first, second = rec[:3], rec[3:]
files = {("PROTOCOL_V3.md", 1): "PROTOCOL_V3.fixed-1755UTC.md", ("fusion3.py", 1): "fusion3.fixed-1755UTC.py", ("mk_v3.py", 1): "mk_v3.fixed-1755UTC.py",
         ("PROTOCOL_V3.md", 2): "PROTOCOL_V3.fixed-1848UTC.md", ("fusion3.py", 2): "fusion3.fixed-1848UTC.py"}
for k, (h, name) in [((n, 1), (h, n)) for h, n in first] + [((n, 2), (h, n)) for h, n in second]:
    got = hashlib.sha256(open("frozen/" + files[k], "rb").read()).hexdigest()
    assert got == h, (files[k], got, h); print(f"ok  {files[k]}  {h[:16]}…  (recorded {'17:55' if k[1] == 1 else '18:48'} UTC)")
print("frozen files match the recorded hashes")
