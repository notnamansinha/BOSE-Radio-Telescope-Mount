"""Recompute every result and compare it with expected_numbers.json.  Usage: python run_all.py"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def flat(x, path=""):
    """Turn nested dicts and lists into {path: value}."""
    if isinstance(x, dict):
        return {k2: v2 for k, v in x.items() for k2, v2 in flat(v, path + "/" + str(k)).items()}
    if isinstance(x, list):
        return {k2: v2 for i, v in enumerate(x) for k2, v2 in flat(v, path + "/" + str(i)).items()}
    return {path: x}


for script in ("bose_mount_math.py", "bose_mount_calculations.py"):
    print("Running", script, "...", flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, script)], check=True, cwd=HERE)

with open(os.path.join(HERE, "ieee", "numbers.json"), encoding="utf8") as f:
    got = flat(json.load(f))
with open(os.path.join(HERE, "expected_numbers.json"), encoding="utf8") as f:
    want = flat(json.load(f))

bad = []
for key, w in want.items():
    g = got.get(key)
    if isinstance(w, (int, float)) and not isinstance(w, bool) and isinstance(g, (int, float)):
        ok = abs(g - w) <= 0.01 * max(abs(w), 1e-9) + 1e-9     # within 1 %
    else:
        ok = g == w
    if not ok:
        bad.append("%s: expected %r, got %r" % (key, w, g))
if bad:
    print("\n".join(bad))
    sys.exit("%d of %d results differ from the published ones." % (len(bad), len(want)))
print("All %d results match the published ones." % len(want))
