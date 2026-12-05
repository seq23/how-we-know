# Zero paid LLM calls (2026-10-11)

Owner policy, verbatim: **"nothing should be paid … cut the probes and make them free."**

The repo's OpenRouter key (shared with the site loops) now has a **$0 monthly
credit limit**: a paid model call answers HTTP 403 "Key limit exceeded" (probed
2026-10-11). Free (`:free`, $0/$0) models still answer on it.

## What was paid, and what it is now

| Call site | Runs from | Schedule | Was | Now |
|---|---|---|---|---|
| `loop/draft.py` → `author.draft()` (writes the week's scripts) | `loop-mon-draft.yml` | Mon 10:00 UTC | `anthropic/claude-sonnet-4.5` (`vars.OPENROUTER_MODEL` unset → default) | free route |
| `loop/extend.py` (lengthens an episode under the runtime floor) | `com.howweknow.batch` → `bin/batch-session.sh`; `com.howweknow.backfill` → `loop/render_gate.py --heal` | nightly 23:00 / daily 09:00 (Mac) | `anthropic/claude-sonnet-4.5` | free route |
| `loop/localize.py` (translates titles/descriptions + back-check) | `loop-reach.yml` | daily 15:00 UTC | `anthropic/claude-sonnet-4.5` | free route |
| `loop/advise.py` (monthly advisory paragraph) | `loop-monthly-review.yml` → `loop/monthly.py` | 1st of month 07:12 UTC | `anthropic/claude-sonnet-4.5` | free route |
| `loop/comments.py` (comment classifier) | manual / `loop/handoff.py` path; no schedule | — | `anthropic/claude-haiku-4.5` | free route |
| `loop/discovery.py` / `loop/tags_backfill.py` | `loop-reach.yml` | daily | no model (keyless by design) | unchanged |
| `~/bin/shorts-arm.sh` (`com.seq.shorts-arm`) | launchd | — | Claude Code CLI on the subscription, not OpenRouter | out of scope |

Measured from `loop/state/spend.json`: **180 authoring/extension calls, $10.38
total** (Aug $1.34, Sep $8.84, Oct $0.20), all Sonnet 4.5. Localisation
cached 194 Sonnet translations. The rest of the key's $98.84 this month is the
site loops, not this repo.

## How it is enforced (since 5 Dec 2026)

- **The model plan** (boss-os `src/shared/models/chains.json`, her yes 4 Dec
  2026) is the only model list. This repo asks plan kind 4 (public_bulk);
  `config/llm_routing.json` holds only `max_cost_usd: 0`,
  `paid_fallback: false` and `plan_kind: 4`.
- **The shared free reader** (search-loop, pinned to a release tag in
  `package.json`) runs only the kind's $0 lanes: Gemini free tier, then
  OpenRouter `:free` with `max_price` 0. It raises on any reported cost and
  ends in a named stop when nothing answers. There is no default list.
- **`loop/llm_router.py`** runs the reader as a subprocess
  (`free-read.mjs --stdin`) and maps its outcome to this repo's stops. It
  lists no model and makes no provider call. `author.call_openrouter()` and
  the vision check (`visuals/frame_check.ask_vision`) both go through it.

## Named stops

| Code | Meaning | Class |
|---|---|---|
| `OPENROUTER_NO_FREE_MODEL` | every $0 lane was out, or the read ran out of time | self_resolving, pages after 3 |
| `FREE_MODEL_KEY_MISSING` | no key for any $0 lane | owner_action (credential) |
| `MODEL_PLAN_UNREADABLE` | the plan could not be fetched or walked | self_resolving, pages after 3 |
| `FREE_READER_NOT_INSTALLED` | node or node_modules/search-loop missing | needs_human (workflow defect) |
| `FREE_READER_FAILED` | the reader crashed or printed no result | needs_human |
| `OPENROUTER_PAID_COST_REFUSED` | a plan model reported a cost | needs_human (the plan) |

**The Monday lane keeps its "could not author" semantics.** An unusable draft
is retried with the rejection fed back (`author.MAX_ATTEMPTS`), then
`DRAFT_FAILED_VALIDATION` -> the week's `AUTHOR_REQUIRED` note. If every slot
failed for one route-wide stop, the week's stop carries that code instead.

Guarded by `loop/tests/test_llm_routing.py` (every stop, the key kept out of
argv, the real reader with no key and with the plan unreachable),
`loop/tests/test_no_claude_route.py`, and V74 (`loop/validate.py`) with its
negative proofs in `loop/tests/test_nothing_paid_rule.py`.

## Changing the models

Change the plan in boss-os. Nothing in this repo lists a model.
