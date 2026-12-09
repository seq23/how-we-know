"""The model plan is the only model list (her yes 4 Dec 2026, "go with draft 3").

search-loop's model-call-check scans the tracked source: a hard-coded model
id or a direct provider endpoint/SDK outside model-plan.allow.json fails.
The merge gate runs `npm ci` first, so a missing checker is a FAIL here,
never a skip.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "node_modules" / "search-loop" / "bin" / "model-call-check.mjs"


def main() -> int:
    if not CHECK.exists():
        print(f"FAIL: {CHECK.relative_to(ROOT)} is missing; run `npm ci` (search-loop is pinned in package.json)")
        return 1
    r = subprocess.run(["node", str(CHECK), "--root", str(ROOT)], capture_output=True, text=True, timeout=120)
    out = (r.stdout + r.stderr).strip().splitlines()
    if r.returncode != 0 or not any(l.startswith("MODEL_CALL_CHECK_OK") for l in out):
        print("FAIL: model-call-check:\n" + "\n".join(out[-12:]))
        return 1
    print("PASS " + out[-1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
