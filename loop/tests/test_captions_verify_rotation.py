"""A video YouTube no longer returns must not starve caption re-verification.

THE DEFECT THIS GUARDS. `loop · daily 10:00 CT · reach` went red every day
from 2026-12-02 with NAMED STOP [CAPTIONS_INERT]: re-verification took the 3
least recently verified tracks, three of them belonged to videos whose
captions.list now answers 404, and a failed call never moved verified_at. The
same three dead videos filled the whole budget every run; 40 live tracks were
never re-checked and the lane confirmed nothing, forever.

The property, run through the lane's own reverify() against a fake YouTube
that answers 404 for the dead videos, starting from that exact state:
  1. EVERY run confirms at least one track, the first run included.
  2. Every live track is confirmed within a few runs.
  3. Every dead video is still retried (rotating is not dropping).
  4. After the first run, at most one call a run goes to a video that failed.
  5. No run makes more calls than its cap.
Hard-fails if it examines zero items.
"""
from __future__ import annotations

import os
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
os.environ.setdefault("LOOP_DRY_RUN", "1")

import captions_lane  # noqa: E402

BUDGET, CALLS = 3, 6
dead = ["dead-a", "dead-b", "dead-c"]
live = [f"live-{i}" for i in range(6)]
shipped = [{"slug": v, "video_id": v} for v in dead + live]
# The shape on 2026-12-02: the dead three are the oldest verified, none marked.
state = {"videos": {v: {"caption_id": f"c-{v}", "verified_at": f"2026-11-0{i + 1}T00:00:00Z"}
                    for i, v in enumerate(dead)}}
state["videos"].update({v: {"caption_id": f"c-{v}", "verified_at": f"2026-11-2{i}T00:00:00Z"}
                        for i, v in enumerate(live)})


class Stage:
    def note(self, _msg): pass
    def work(self, _msg): pass


fails: list[str] = []
examined = 0
confirmed_ever: set[str] = set()
tried_dead: set[str] = set()
runs = 3 * len(shipped)
clock = [0]
captions_lane.now = lambda: f"2026-12-{2 + clock[0] // 100:02d}T{clock[0] % 100:02d}:00:00Z"

for day in range(runs):
    clock[0] = day * 100
    seen: list[str] = []

    def lister(vid):
        global examined
        examined += 1
        seen.append(vid)
        clock[0] += 1
        if vid in dead:
            tried_dead.add(vid)
            raise urllib.error.HTTPError("https://youtube.test", 404, "videoNotFound", {}, None)
        confirmed_ever.add(vid)
        return [{"id": f"c-{vid}"}]

    got, spent = captions_lane.reverify(shipped, state, BUDGET, CALLS, Stage(), lister)
    if got == 0:
        fails.append(f"run {day + 1}: confirmed nothing (called {seen}) - CAPTIONS_INERT again")
    wasted = [v for v in seen if v in dead]
    if day >= 1 and len(wasted) > 1:
        fails.append(f"run {day + 1}: {len(wasted)} calls on videos that already failed "
                     f"({wasted}); at most one a run, the rest of the budget is for live tracks")
    if len(seen) > CALLS:
        fails.append(f"run {day + 1}: {len(seen)} calls, over the cap of {CALLS}")
    if spent != len(seen) * 50:
        fails.append(f"run {day + 1}: booked {spent} units for {len(seen)} calls")

if examined == 0:
    print("FAIL: reverify made no calls; a guard over zero items is not a pass")
    raise SystemExit(1)
if confirmed_ever != set(live):
    fails.append(f"live tracks never re-verified in {runs} runs: {sorted(set(live) - confirmed_ever)}")
if tried_dead != set(dead):
    fails.append(f"dead videos never retried: {sorted(set(dead) - tried_dead)} - rotating must not mean dropping")

# The lane itself must re-verify through reverify().
src = open(captions_lane.__file__).read()
if "got, used = reverify(shipped, state, budget, calls, st," not in src:
    fails.append("captions_lane.run no longer re-verifies through reverify()")

for f in fails:
    print("FAIL:", f)
print(f"examined {examined} verification calls over {runs} runs")
raise SystemExit(1 if fails else 0)
