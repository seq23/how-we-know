"""no-petty-tests: a size or count of our own text warns, never fails
(loop/soft_limit.py)."""
import contextlib, io, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import soft_limit as SL  # noqa: E402

FAILS: list[str] = []


def check(name, ok):
    print(("  ok  " if ok else "  FAIL ") + name)
    if not ok:
        FAILS.append(name)


err = io.StringIO()
with contextlib.redirect_stderr(err):
    check("quiet under 90% of the limit", SL.soft_max(89, 100, "t") is False)
    check("nothing printed while quiet", err.getvalue() == "")
    check("warns inside the last 10%", SL.soft_max(90, 100, "t") is True)
    check("warns at the limit", SL.soft_max(100, 100, "t") is True)
    try:
        past = SL.soft_max(10_000, 100, "t")
        check("past the limit warns and never raises", past is True)
    except Exception as e:  # noqa: BLE001
        check(f"past the limit never raises ({e!r})", False)
    check("quiet above 110% of the floor", SL.soft_min(111, 100, "t") is False)
    check("warns inside the first 10%", SL.soft_min(110, 100, "t") is True)
    check("below the floor warns", SL.soft_min(0, 100, "t") is True)
    check("an unmeasured value warns, never passes quietly",
          SL.soft_max(float("nan"), 100, "t") is True
          and SL.soft_min(None, 100, "t") is True
          and SL.soft_min(True, 100, "t") is True)
lines = [x for x in err.getvalue().splitlines() if x]
check("every warning is marked SOFT LIMIT",
      bool(lines) and all(x.startswith("SOFT LIMIT t:") for x in lines))

print("examined 10 case(s)")
if FAILS:
    print("FAIL: " + "; ".join(FAILS[:5]))
    raise SystemExit(1)
