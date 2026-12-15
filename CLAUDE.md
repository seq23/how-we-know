# How We Know — read this first

> **Nothing waits on the owner. A finding becomes an action with a measurement, never a question. Only a secret or an account she alone holds may stop, and that stop is green and self-explaining.**
>
> The owner's rule, 2026-09-25: "Nothing is supposed to wait on the owner.
> This should be a rule in the repo so you never forget." Enforced by
> `loop/stop_classes.py` (validator V45) and
> `loop/tests/test_nothing_waits_on_the_owner.py`.

## Docs first

Before using a library, framework, API or cloud service, read its current official docs for the version in this repo's lockfile or pins: the vendor's docs site, its `llms.txt` or `--help`; for Anthropic and Claude docs, the Claude Docs MCP when it is connected. Never write against memory of an API. Cite the doc URL in the PR body.

Faceless, evidence-first YouTube channel (`@howweknowdeep`, howweknowdeep.com),
designed to run without its owner. She is Sequoia Taylor; she decides, she does
not operate it day to day.

## Company brain

Read `~/Brains/spry.md` before any work (business facts, priorities, voice, settled decisions). New business facts go to the brain via Boss OS, not into this repo or memory. Repo how-tos stay in `docs/`.

## "runbook howweknow" is a trigger phrase

**If she says "runbook howweknow" — or just "runbook" while in this repo — open
[`RUNBOOK.md`](RUNBOOK.md) and work from it.** That is her operator page. As of
2026-09-23 the loop, including rendering (`com.howweknow.batch`, nightly on
this Mac), is fully automatic — there is no longer a command she has to run,
only things worth knowing if a nightly run has fallen behind. She reads it
after weeks away, so keep it short and operator-facing.

The project name is part of the trigger because other repos will have runbooks
too. The convention is `runbook <project>` -> that repo's `RUNBOOK.md`.

| Document | What it is |
|---|---|
| [`RUNBOOK.md`](RUNBOOK.md) | What SHE does — as of 2026-09-23, nothing routine. Start here. |
| [`RUNBOOK.md` § Model route](RUNBOOK.md#model-route) | The models are her model plan (boss-os chains.json, kind 4) read by the shared free reader (search-loop, pinned in `package.json`): Gemini free tier, then $0 OpenRouter, then a NAMED STOP - no Claude in any lane (agent work, if ever needed, runs on the Mac with `codex exec`), never paid. This repo lists no model. |
| [`docs/cost/zero-paid-llm.md`](docs/cost/zero-paid-llm.md) | **Nothing paid** — every model call, every probe, every lane. The free route, what it replaced, and its named stops. Guarded by V74 and `loop/tests/test_nothing_paid_rule.py`. |
| [`docs/OPERATING-MANUAL.md`](docs/OPERATING-MANUAL.md) | How it works, and why the numbers are what they are. |
| [`docs/CHANNEL-PLAN.md`](docs/CHANNEL-PLAN.md) | Locked strategy. Guarded by `loop/validate_plan.py`. Drift means the pipeline is wrong, not the plan. |
| [`docs/DECISION-LOG.md`](docs/DECISION-LOG.md) | Dated decisions, near misses, research with its evidential quality, and rejected figures. Append-only. |
| [`docs/STORAGE.md`](docs/STORAGE.md) | What the Mac keeps, deletes (uploaded videos) and shelves (idle footage clips on Drive), the 7-day production cap, and the one command that pulls every clip back. |
| [`docs/WHISPER_ALMANAC.md`](docs/WHISPER_ALMANAC.md) | Whisper Almanac (@whisperalmanac), the second channel on this machine: the master plan (Mac time, storage, uploads, cadence, risks) and how its lane works. |

## How she wants to be answered

Bullets and tables with the **key phrase bolded**, never paragraphs. Prose only
as a single framing line before a list. **Decide and fix — never hand back a
"flagged, not fixed" list.** Where two options exist, pick the better one, do it,
and say what you chose and why.

## Rules that are not up for debate

- **Never delete a YouTube video.** Retire it with `loop/retire.py`, which sets
  it private and verifies YouTube applied it. There is deliberately **no delete
  path in this repo** and it must not gain one.
- **Public-domain imagery only** — the channel is monetised, and CC-BY is not a
  public-domain dedication. Stripping or omitting attribution is the one thing
  this pipeline may not do. If a credit cannot be resolved, drop the beat.
  One owner-approved widening (2026-10-13, food sample round 2), extended to
  EVERY domain on 2026-11-02 ("Yes, all topics"): **real moving FOOTAGE** may
  also come from libraries whose licence allows commercial reuse with no
  attribution required (Pixabay, Pexels, Mixkit) - food through
  `research/food_footage.py`, deep sea and materials through
  `research/imagery_stock_video.py` into `channel/imagery/video_rights.json`;
  each clip's licence wording is stored and re-checked
  (`stock_licence_ok`, re-run by `visuals/footage.verify` before every
  render), it is matched to the episode's own subject words, and it is still
  credited on screen. NOAA footage stays preferred wherever it matches. Pexels has no key
  (`PEXELS_KEY_ABSENT`); never create an account. Photographic stills inside
  a video stay PD/CC0. Stills widening (owner, 2026-11-02, every domain): the
  **thumbnail and Short-opening still** (the one-question picture) may also be
  a Pixabay, Pexels or Mixkit photo under its free licence, through
  `research/subject_photo.py` only, checked by the same
  `research/food_footage.record_problems` (licence wording stored under
  `channel/imagery/licences/`), and still credited; anything else, CC-BY
  included, is refused (`visuals/question_card.licence_problems`). **No
  episode is ever held for a photo** (owner, 2026-11-02: "it's best to pick
  one and i ask to change it than wait"): the top-ranked licence-checked photo
  is pinned the same night, and with zero candidates a **drawn card** is
  pinned the same night - a plain schematic drawn in-repo by
  `visuals/drawn_card.py` (PIL only - no image model, no AI, nothing paid),
  clearly an illustration and credited as one. No owner picker; the weekly
  digest lists every auto-pick so she can ask for a change.
- **Nothing paid.** No model call, probe or lane in this repo may cost money.
  Her model plan's $0 lanes answer (boss-os chains.json kind 4, through the
  shared free reader: Gemini free tier, then $0 OpenRouter), and nothing else, ever (no Claude in any lane since 2026-11-04; a step that truly needs an agent runs on the Mac with `codex exec`, never a paid API): `max_cost_usd: 0`,
  `paid_fallback: false`, a per-request max price of 0, and a reported cost above
  $0 fails loudly. A free route that cannot answer is a named stop, never a paid
  retry. The rule, what it replaced and its stops are
  [`docs/cost/zero-paid-llm.md`](docs/cost/zero-paid-llm.md); V74 and
  `loop/tests/test_nothing_paid_rule.py` hold `config/llm_routing.json` and the
  `package.json` pin to it.
- **No invented figures.** Every on-screen number is stated in the narration and
  traced to a named public source.
- **Rule 0: no stage may exit 0 having done nothing.** Work done, or a NAMED stop
  a human actually sees.
- **Guard every fix** with a registered validator, and prove it negatively:
  restore the broken state, show the failure returns, restore again. A validator
  that examines zero items must hard-fail, not pass on an empty loop.

## Run tests with

```bash
python3 loop/tests/run_all.py     # every loop/tests/test_*.py; launches each from .venv
```

## Traps that have already cost hours — each one reported as something else

- **A missing package reads as a failing validator.** PIL twice, numpy once. An
  unrun validator is not a failing one. `run_all.py` launches every test from
  `.venv/bin/python` for this reason.
- **`launchctl` says "loaded" for a plist it cannot parse.** A bare `&&` in the
  command makes the XML invalid; both agents appeared installed and would never
  have fired. Verify with `plutil -lint`, never with launchctl's own word.
- **`wrangler r2` fails with `Authentication error [code: 10000]` that looks
  exactly like a missing R2 permission.** It is not: wrangler resolves the
  account via `/memberships`, which the token cannot read. Set
  `CLOUDFLARE_ACCOUNT_ID=8d147e242033699dd37c6f5a451f48d2` and it works.
- **`videos.update` needs the full `youtube` scope**, not `youtube.upload`. The
  private→public flip 403s otherwise, and it stayed invisible for weeks because
  the first video was uploaded public directly.
- **`estimatedRevenue` is a monetary metric.** Requesting it beside ordinary
  analytics fails the WHOLE call with a misleading 401.
- **`-t` as an ffmpeg INPUT option is broken on 8.1.1** — it returns the wrong
  frame count. Cut with `-frames:v <exact>` and assert afterwards.
- **A negative proof can "fail to restore" when nothing is wrong.** Break a
  module, run the test, restore it and run again inside the same second and
  Python reuses the stale `__pycache__`: source mtime and size both match what
  the `.pyc` recorded, so it never recompiles and the failure appears to
  persist through a correct restore. It cost twenty minutes on 2026-09-02.
  `find . -name __pycache__ -not -path './.venv/*' -exec rm -rf {} +`, or sleep
  a second between the break and the restore.
- **Tests can write to the real channel.** `LOOP_DRY_RUN=1` suppresses network
  writes AND refuses to load credentials; every test that runs a lane must set
  it. One did not, and uploaded a real video.

## Before trusting a constraint

Ask what would have to be true for it to be unavoidable, then check whether it
is — **including constraints reported by a subagent.** A claim framed as a
rights or safety limit is the easiest kind to accept without testing, and doing
so cost three hours of unnecessary re-rendering on 2026-09-01.
