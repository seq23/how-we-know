"""The model route is the model plan, read by the shared free reader (5 Dec 2026).

loop/llm_router.complete() is one call to search-loop's free-read.mjs --stdin
(plan kind 4). This pins what every lane relies on:

  1. an answer comes back in the OpenRouter shape, with the plan's model named;
  2. the key goes in the child's environment, never its argv or stdin;
  3. a reported cost (reader exit 4) is OPENROUTER_PAID_COST_REFUSED, raised;
  4. every reader stop maps to a named stop - NO_FREE_MODEL, MODEL_TIME_BUDGET,
     FREE_MODEL_KEY_MISSING, MODEL_PLAN_UNREADABLE - never an answer;
  5. a hung reader, a missing node, a crash, garbage, an empty "answer" and an
     ok line with a failing exit are stops, never answers;
  6. a missing reader stops before any subprocess starts;
  7. the REAL path: real node, the real pinned reader, no key -> the named stop
     FREE_MODEL_KEY_MISSING; the plan unreachable -> MODEL_PLAN_UNREADABLE;
  8. this repo lists no model: the router and config/llm_routing.json carry no
     model id.
No model is called: the real-path cases run with every key removed.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

LOOP = Path(__file__).resolve().parents[1]
ROOT = LOOP.parent
sys.path.insert(0, str(LOOP))
import llm_router as R  # noqa: E402

MSG = [{"role": "user", "content": "TEST message (an automated check)"}]
fails: list[str] = []
examined = 0


class FakeRun:
    def __init__(self, stdout="", returncode=0, raises=None):
        self.stdout, self.returncode, self.raises, self.calls = stdout, returncode, raises, []

    def __call__(self, argv, **kw):
        self.calls.append((argv, kw))
        if self.raises:
            raise self.raises
        return subprocess.CompletedProcess(argv, self.returncode, stdout=self.stdout)


def line(obj) -> str:
    return json.dumps(obj) + "\n"


def stop_of(run, **kw) -> str | None:
    """The LLMStop code complete() raised, or None when it returned an answer."""
    try:
        R.complete(MSG, "", run=run, **kw)
    except R.LLMStop as e:
        return e.code
    return None


# 1. an answer
examined += 1
run = FakeRun(line({"ok": True, "text": "hello", "lane": "openrouter_free",
                    "model": "vendor/m:free", "kind": "4"}))
resp = R.complete(MSG, "", run=run)
argv, kw = run.calls[0]
if resp["choices"][0]["message"]["content"] != "hello" or resp["model_used"] != "vendor/m:free" \
        or resp["lane"] != "openrouter_free":
    fails.append(f"1: the answer did not come back in the lane shape: {resp}")
if argv[-2:] != [str(R.READER), "--stdin"] or argv[0] != "node":
    fails.append(f"1: complete() did not run the shared reader: {argv}")
if json.loads(kw["input"]).get("kind") != 4:
    fails.append(f"1: the read did not ask plan kind 4: {kw['input'][:120]}")

# 2. the key stays out of argv and stdin
examined += 1
run = FakeRun(line({"ok": True, "text": "hi", "lane": "openrouter_free", "model": "m"}))
R.complete(MSG, "sk-or-v1-TEST-secret", run=run)
argv, kw = run.calls[0]
if kw["env"].get("OPENROUTER_API_KEY") != "sk-or-v1-TEST-secret":
    fails.append("2: the key was not passed in the child's environment")
if "sk-or-v1-TEST-secret" in " ".join(argv) + kw["input"]:
    fails.append("2: the key reached argv or stdin")

# 3. a reported cost
examined += 1
code = stop_of(FakeRun(line({"ok": False, "stop": "PAID_COST_REPORTED",
                             "reason": "PAID COST REPORTED: usage.cost=0.0003"}), returncode=4))
if code != R.PAID_COST_REFUSED:
    fails.append(f"3: a reported cost gave {code!r}, not {R.PAID_COST_REFUSED}")

# 4. the reader's stops, by name
for reader_stop, want in (("NO_FREE_MODEL", "OPENROUTER_NO_FREE_MODEL"),
                          ("MODEL_TIME_BUDGET", "OPENROUTER_NO_FREE_MODEL"),
                          ("FREE_MODEL_KEY_MISSING", "FREE_MODEL_KEY_MISSING"),
                          ("MODEL_PLAN_UNREADABLE", "MODEL_PLAN_UNREADABLE")):
    examined += 1
    code = stop_of(FakeRun(line({"ok": False, "stop": reader_stop, "reason": "TEST"}), returncode=3))
    if code != want:
        fails.append(f"4: reader stop {reader_stop} gave {code!r}, not {want}")
    if code not in R.ROUTE_WIDE:
        fails.append(f"4: {code!r} is not route-wide, so draft.py would call it a bad draft")

# 5. outages are stops, never answers
for name, run, want in (
        ("a hung reader", FakeRun(raises=subprocess.TimeoutExpired("node", R.READ_KILL_S)), R.NO_FREE_MODEL),
        ("no node", FakeRun(raises=FileNotFoundError("node")), R.READER_MISSING),
        ("a crash", FakeRun("Segmentation fault\n", returncode=139), R.READER_FAILED),
        ("a non-object line", FakeRun("[1, 2]\n"), R.READER_FAILED),
        ("an empty answer", FakeRun(line({"ok": True, "text": "   ", "model": "m"})), R.READER_FAILED),
        ("ok with a failing exit", FakeRun(line({"ok": True, "text": "hi", "model": "m"}), returncode=1), R.READER_FAILED),
        ("an unknown reader stop", FakeRun(line({"ok": False, "stop": "KIND_NOT_SERVED"}), returncode=3), R.READER_FAILED)):
    examined += 1
    code = stop_of(run)
    if code != want:
        fails.append(f"5: {name} gave {code!r}, not {want}")

# 6. a missing reader stops before a subprocess
examined += 1
real_reader, R.READER = R.READER, ROOT / "node_modules" / "no-such-reader" / "free-read.mjs"
run = FakeRun(line({"ok": True, "text": "hi", "model": "m"}))
try:
    code = stop_of(run)
finally:
    R.READER = real_reader
if code != R.READER_MISSING or run.calls:
    fails.append(f"6: a missing reader gave {code!r} after {len(run.calls)} subprocess(es)")

# 7. the real path: real node, the real pinned reader, no key
if not R.READER.exists():
    fails.append(f"7: {R.READER.relative_to(ROOT)} is not installed - run `npm ci`")
else:
    saved = {k: os.environ.pop(k) for k in list(os.environ)
             if k == "OPENROUTER_API_KEY" or k.endswith("GEMINI_API_KEY")}
    try:
        examined += 1
        code = stop_of(subprocess.run)
        if code != R.KEY_MISSING:
            fails.append(f"7: the real reader with no key gave {code!r}, not {R.KEY_MISSING}")
        examined += 1
        dead = "http://127.0.0.1:9"
        for k in ("HTTPS_PROXY", "https_proxy", "NODE_USE_ENV_PROXY"):
            saved.setdefault(k, os.environ.get(k))
        os.environ.update(HTTPS_PROXY=dead, https_proxy=dead, NODE_USE_ENV_PROXY="1")
        code = stop_of(subprocess.run)
        if code != R.PLAN_UNREADABLE:
            fails.append(f"7: the real reader with the plan unreachable gave {code!r}, "
                         f"not {R.PLAN_UNREADABLE}")
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

# 8. no model list here
examined += 1
cfg = json.loads(R.CONFIG.read_text())
src = (LOOP / "llm_router.py").read_text()
for where, text in (("config/llm_routing.json", json.dumps(cfg)), ("loop/llm_router.py", src)):
    for marker in (r"[\w.-]+/[\w.-]+:free", r"gemini-\d", r"nemotron", r"openrouter\.ai/api"):
        if re.search(marker, text):
            fails.append(f"8: {where} names {marker!r}; the model plan is the only model list")

# 4b. the Monday lane's week stop (loop/draft.py) keeps route-wide codes
for codes, want in ((["FREE_MODEL_KEY_MISSING"] * 2, "FREE_MODEL_KEY_MISSING"),
                    (["MODEL_PLAN_UNREADABLE"], "MODEL_PLAN_UNREADABLE"),
                    (["OPENROUTER_NO_FREE_MODEL", "DRAFT_FAILED_VALIDATION"], "AUTHOR_REQUIRED"),
                    (["DRAFT_FAILED_VALIDATION"], "AUTHOR_REQUIRED")):
    examined += 1
    if R.week_stop(codes) != want:
        fails.append(f"4b: week_stop({codes}) gave {R.week_stop(codes)!r}, not {want}")

# 9. the vision check reads through the same route (visuals/frame_check.py)
sys.path.insert(0, str(ROOT / "visuals"))
import tempfile  # noqa: E402
import frame_check as FC  # noqa: E402
frame = Path(tempfile.mkdtemp(prefix="vision-")) / "f.jpg"
frame.write_bytes(b"TEST not a real jpeg")
real_complete, calls = R.complete, []


def vision(answer):
    def fake(messages, key, **kw):
        calls.append(messages)
        if isinstance(answer, Exception):
            raise answer
        return {"choices": [{"message": {"content": answer}}], "model_used": "m"}
    return fake


try:
    for name, answer, want, reads in (
            ("an answer", '[{"frame": 1, "pass": true, "why": "ok"}]', [{"frame": 1, "pass": True, "why": "ok"}], 1),
            ("a route stop", R.LLMStop(R.NO_FREE_MODEL, "TEST"), None, 1),
            ("no usable rows", "no json here", None, FC.READS)):
        examined += 1
        calls.clear()
        R.complete = vision(answer)
        got = FC.ask_vision([str(frame)], "TEST prompt")
        if got != want or len(calls) != reads:
            fails.append(f"9: ask_vision with {name} gave {got!r} after {len(calls)} read(s); "
                         f"wanted {want!r} after {reads}")
        elif calls[0][0]["content"][1]["type"] != "image_url":
            fails.append("9: the frame was not sent as an image")
finally:
    R.complete = real_complete

# 10. every `except ... LLMStop as e:` in the loop reads only fields an LLMStop
#     has (5 Dec 2026 review: localize read e.detail after a rename, so an
#     outage raised AttributeError instead of the named stop).
import ast  # noqa: E402
probe = R.LLMStop("TEST_CODE", "TEST message")
for src in sorted(LOOP.glob("*.py")):
    tree = ast.parse(src.read_text(encoding="utf-8"))
    for h in ast.walk(tree):
        if not (isinstance(h, ast.ExceptHandler) and h.name and h.type is not None
                and ast.unparse(h.type).endswith("LLMStop")):
            continue
        examined += 1
        for n in ast.walk(h):
            if (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                    and n.value.id == h.name and not hasattr(probe, n.attr)):
                fails.append(f"10: {src.name}:{n.lineno} reads {h.name}.{n.attr}, "
                             f"which an LLMStop does not have")

if examined == 0:
    fails.append("examined nothing")
print(f"examined {examined} case(s)")
for f in fails:
    print("FAIL:", f)
sys.exit(1 if fails else 0)
