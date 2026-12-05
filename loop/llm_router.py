"""The ONE route to a language model in this repo, and it only goes to $0 models.

Owner policy, 2026-10-11, verbatim: "nothing should be paid ... cut the probes
and make them free." Since 5 Dec 2026 (her model plan, her yes 4 Dec 2026:
"we spent all that time making that fucking model plan for everything it
should be used everywhere") WHICH model answers is not decided here. The plan
is boss-os src/shared/models/chains.json, read by the shared free reader
(search-loop, pinned in package.json) through its CLI:

    node node_modules/search-loop/bin/free-read.mjs --stdin

    complete(messages, key)   one read of plan kind 4 (public_bulk: channel
                              scripts are public output); returns the answer
                              in the OpenRouter response shape the lanes read

This file lists no models, keeps no order and makes no provider call. The
reader walks kind 4's $0 lanes in the plan's order (Gemini free tier, then
OpenRouter ':free' with max_price 0) and skips every lane that is not $0.

Every outcome other than an answer is a NAMED STOP (LLMStop), never a paid
fallback and never an empty answer passed on:

  * OPENROUTER_NO_FREE_MODEL     every $0 lane of the kind is out (rate limit,
                                 outage, refused key, empty answers) or the
                                 read ran out of time
  * FREE_MODEL_KEY_MISSING       no $0 lane has a credential
                                 (OPENROUTER_API_KEY / the plan's Gemini keys)
  * MODEL_PLAN_UNREADABLE        the plan could not be fetched or walked:
                                 there is no default list to fall back to
  * FREE_READER_NOT_INSTALLED    node or node_modules/search-loop is missing
                                 (the workflow's `npm ci` did not run)
  * FREE_READER_FAILED           the reader crashed, refused the input or
                                 printed no result line
  * OPENROUTER_PAID_COST_REFUSED the reader saw a reported cost (exit 4):
                                 raised, never logged-and-continued

DATA RULE: free-tier Gemini prompts may be used by Google to improve its
products. This route is for channel scripts only and never for anything
confidential (LP names, deal terms); this repo holds nothing confidential.

Callers keep their own semantics for USABLE output (loop/author.py retries a
draft that fails validation and then raises DRAFT_FAILED_VALIDATION, which the
Monday lane turns into AUTHOR_REQUIRED).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "llm_routing.json"
READER = ROOT / "node_modules" / "search-loop" / "bin" / "free-read.mjs"
# public_bulk in chains.json: channel scripts are public output. V74 holds
# config/llm_routing.json to this kind, cost 0 and no model list of its own.
PLAN_KIND = int(json.loads(CONFIG.read_text())["plan_kind"])
PLAN_MODEL = "model-plan/public_bulk"
# What a lane sends when it names no cap: a ~1,500-word script with room to
# spare. The reader applies its own per-lane ceilings on top.
DEFAULT_MAX_TOKENS = 24000
# The reader stops itself: a whole read is at most 240 s, one request 90 s.
# This kill is only for a node that hangs before or after that budget.
READ_KILL_S = 240 + 90 + 60

NO_FREE_MODEL = "OPENROUTER_NO_FREE_MODEL"
KEY_MISSING = "FREE_MODEL_KEY_MISSING"
PLAN_UNREADABLE = "MODEL_PLAN_UNREADABLE"
READER_MISSING = "FREE_READER_NOT_INSTALLED"
READER_FAILED = "FREE_READER_FAILED"
PAID_COST_REFUSED = "OPENROUTER_PAID_COST_REFUSED"

# The reader's own stop -> this repo's code (loop/stop_policy.json).
READER_STOPS = {
    "NO_FREE_MODEL": NO_FREE_MODEL,
    "MODEL_TIME_BUDGET": NO_FREE_MODEL,
    "FREE_MODEL_KEY_MISSING": KEY_MISSING,
    "MODEL_PLAN_UNREADABLE": PLAN_UNREADABLE,
}
# Every stop above ends the whole route for the run, not one draft.
ROUTE_WIDE = (NO_FREE_MODEL, KEY_MISSING, PLAN_UNREADABLE, READER_MISSING,
              READER_FAILED)

def week_stop(codes) -> str:
    """The Monday lane's stop for its unauthored slots: the route's own code
    when every slot failed for the same route-wide reason, else AUTHOR_REQUIRED
    (a credential or plan problem is not read as a bad draft)."""
    codes = set(codes)
    return codes.pop() if len(codes) == 1 and next(iter(codes)) in ROUTE_WIDE \
        else "AUTHOR_REQUIRED"


_UNBLOCK = {
    NO_FREE_MODEL: "Usually a free-tier rate limit or an outage; the lane "
                   "retries on its next schedule. If it repeats, the plan's "
                   "kind 4 lanes need a look (boss-os chains.json).",
    KEY_MISSING: "Set OPENROUTER_API_KEY (Actions secret / "
                 ".secrets/openrouter_key.txt) or GEMINI_API_KEY.",
    PLAN_UNREADABLE: "The model plan (boss-os src/shared/models/chains.json "
                     "on raw.githubusercontent.com) could not be read; the "
                     "lane retries on its next schedule.",
    READER_MISSING: "Run `npm ci` (the workflow's setup-node + npm ci steps) "
                    "so node_modules/search-loop exists.",
    READER_FAILED: "Read the reader's stderr in the run log.",
}


class LLMStop(Exception):
    """A named stop from the free route. `code` is stable; `detail` lists why
    (the same field name st.named_stop(detail=...) and every caller read)."""

    def __init__(self, code: str, message: str, unblock: str = "",
                 detail: object = None):
        super().__init__(f"{code}: {message}")
        self.code, self.message, self.unblock = code, message, unblock
        self.detail = detail


def default_model() -> str:
    """What a lane names as its model. Only a label: the plan picks the model."""
    return PLAN_MODEL


def plan_models(run=subprocess.run) -> dict:
    """The plan's `models` table, read by the shared reader's own loadPlan()."""
    js = ("import { loadPlan } from 'search-loop/free-reader';"
          "process.stdout.write(JSON.stringify((await loadPlan()).models));")
    try:
        p = run(["node", "--input-type=module", "-e", js], cwd=str(ROOT),
                stdout=subprocess.PIPE, text=True, timeout=60)
        return json.loads(p.stdout) if p.returncode == 0 else {}
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return {}


def complete(messages: list[dict], key: str, *, preferred: str | None = None,
             timeout: int = 300, temperature: float = 0.4,
             max_tokens: int | None = None,
             rejected: set[str] | None = None, run=subprocess.run) -> dict:
    """One read of the model plan's kind 4, through the shared free reader.

    Returns {"choices": [{"message": {"content"}, "finish_reason": None}],
    "model", "model_used", "lane", "usage": {}}; raises LLMStop otherwise.
    `key` is the OpenRouter key for this call; it goes in the child's
    environment, never its argv or stdin. `preferred` and `rejected` are
    accepted for the lanes and not used: the plan, not a lane, orders the
    models, and the reader takes no exclude list. `timeout` is the caller's
    budget; the reader's own budget (READ_KILL_S) bounds the read.
    """
    del preferred, rejected, timeout
    if not READER.exists():
        raise LLMStop(READER_MISSING, f"{READER.relative_to(ROOT)} is not "
                      f"installed; no model was called", _UNBLOCK[READER_MISSING])
    env = dict(os.environ)
    if (key or "").strip():
        env["OPENROUTER_API_KEY"] = key.strip()
    payload = {"kind": PLAN_KIND, "messages": messages,
               "max_tokens": int(max_tokens or DEFAULT_MAX_TOKENS),
               "temperature": temperature}
    try:
        p = run(["node", str(READER), "--stdin"], input=json.dumps(payload),
                stdout=subprocess.PIPE, text=True, env=env, cwd=str(ROOT),
                timeout=READ_KILL_S)
    except subprocess.TimeoutExpired:
        raise LLMStop(NO_FREE_MODEL, f"the free reader gave no result within "
                      f"{READ_KILL_S}s; nothing was generated",
                      _UNBLOCK[NO_FREE_MODEL]) from None
    except OSError as e:
        raise LLMStop(READER_MISSING, f"node could not run: {e}",
                      _UNBLOCK[READER_MISSING]) from None
    lines = [ln for ln in (p.stdout or "").splitlines() if ln.strip()]
    try:
        out = json.loads(lines[-1])
        if not isinstance(out, dict):
            raise ValueError("not an object")
    except (IndexError, ValueError):
        raise LLMStop(READER_FAILED, f"free-read.mjs exited {p.returncode} "
                      f"with no result line; nothing was generated",
                      _UNBLOCK[READER_FAILED]) from None
    if p.returncode == 4 or out.get("stop") == "PAID_COST_REPORTED":
        raise LLMStop(PAID_COST_REFUSED, str(out.get("reason") or
                      "the free reader saw a reported cost"),
                      "A plan model is no longer free; the plan needs a look "
                      "(boss-os chains.json).", out)
    text = str(out.get("text") or "")
    if p.returncode == 0 and out.get("ok") is True and text.strip():
        model = str(out.get("model") or "")
        print(f"[free-route] answered by {out.get('lane')}:{model} "
              f"(plan kind {PLAN_KIND})", flush=True)
        return {"choices": [{"message": {"role": "assistant", "content": text},
                             "finish_reason": None}],
                "model": model, "model_used": model, "lane": out.get("lane"),
                "usage": {}}
    stop = str(out.get("stop") or "")
    code = READER_STOPS.get(stop, READER_FAILED)
    reason = str(out.get("reason") or ("an empty answer" if out.get("ok")
                                       else f"exit {p.returncode}"))
    raise LLMStop(code, f"{stop or 'no stop named'}: {reason}"[:600],
                  _UNBLOCK[code], out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--selftest"]:
        r = complete([{"role": "user", "content":
                       "TEST (an automated check): reply with the single word OK."}],
                     os.environ.get("OPENROUTER_API_KEY", ""), max_tokens=50)
        print(f"selftest answered by {r['lane']}:{r['model_used']}")
        raise SystemExit(0)
    print(json.dumps({"plan_kind": PLAN_KIND, "models": plan_models()}, indent=2))
