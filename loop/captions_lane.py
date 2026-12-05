"""Upload the English caption track that every published episode already has.

    .venv/bin/python loop/captions_lane.py            # insert what is missing
    .venv/bin/python loop/captions_lane.py --limit 4  # smaller quota bite
    .venv/bin/python loop/captions_lane.py --dry-run  # plan and manifest only

A track that is already live is REPLACED (captions.update, same caption id)
when the local .srt it was uploaded from has since been rebuilt — see
`replace_stale()` below for the guards: the live cut's duration must match the
timeline the track was built for, and replacements spend at most
REPLACE_DAILY_CAP units a day, after the upload lanes' reserve.

## The defect this closes

`captions/` has held a timed `.srt` and `.vtt` for all twenty episodes since
they were narrated. Nothing ever sent them to YouTube — there was no
`captions.insert` call anywhere in this repo, and `loop/upload.py` posts
`part=snippet,status` and nothing more. The captions the viewer sees are
*burned into the picture* by the renderer. They are pixels. YouTube cannot read
them, and neither can anything downstream of them.

## What is actually blocked by that — the part that matters

Not "some viewers cannot turn subtitles on". Observed in the owner's YouTube
Studio on 2026-09-02, stated verbatim by the UI:

    "English subtitles are the default source for auto-translation of
     subtitles and audio."

The English caption track is the SOURCE FILE for auto-translated subtitles in
100+ languages **and for auto-dubbed audio**. With no track, none of it can
fire — not the subtitles, not the dub. The channel is banking watch hours
against a Partner Programme threshold that doubles from 4,000 to 8,000 on
2026-02-01, and non-English reach is the cheapest hours available. This lane is
the thing that unlocks it, and until it runs the whole translation surface is
inert no matter what else is configured.

Two prerequisites, in order:

  1. `snippet.defaultLanguage` set to `en` — without it Studio shows only a
     "Set language" dropdown and the subtitle UI does not exist. That is
     `loop/localize.py`'s job.
  2. an English caption track — this file.

## The scope, and the stop that guards it

`captions.insert` requires `https://www.googleapis.com/auth/youtube.force-ssl`
(or `youtubepartner`). Verified against
developers.google.com/youtube/v3/docs/captions/insert on 2026-09-02. The plain
`https://www.googleapis.com/auth/youtube` scope is **not** enough — that scope
covers `videos.update`, which is why localisation was never blocked and
captions were.

**GRANTED 2026-09-02.** force-ssl was added to `auth/tokens.py` SCOPES,
`auth/youtube_auth.py` detected the drift, forced a fresh consent, and
`.secrets/youtube_token.json` now records all five scopes. This lane runs.

The `CAPTIONS_SCOPE_MISSING` stop below is kept, not vestigial: the grant can
go away again — a revoked consent, a re-created OAuth client, or a runner using
repo secrets minted before this change. If it does, the lane must say so in one
sentence with the exact command, rather than 403ing into a traceback. The stop
is checked BEFORE any spend, from the scopes the credential reports, and again
from the API's own 403 for the case where a credential cannot report them.

## Quota

captions.list 50, captions.insert 400 — so 450 per video, and fifteen live
videos are 6,750 units of a 10,000-unit day. That is most of a day, and it must
never be the reason the upload lane fails halfway through. So this lane spends
through `loop/quota.py` behind `quota.upload_reserve()`: while the day's upload
is still to come, a whole video's allowance is held back and the caption
backfill simply takes fewer, finishing over several daily runs; once an
uploading lane has booked units the reserve is zero, because the thing it was
protecting has already happened. Re-running costs nothing for anything already
recorded.

## Auto-dubbing

A prior research pass claimed YouTube auto-dubbing is "enabled by default for
all eligible creators". On 2026-09-02 no auto-dub toggle could be found
anywhere in this account's Studio — not in Settings -> Upload defaults ->
Advanced, not on the video Details page with advanced settings expanded, not on
the video Languages page. Treat auto-dub as UNVERIFIED on this account. Nothing
here depends on it: the caption track earns its keep through auto-translated
subtitles alone, and is the prerequisite either way.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

LOOP = Path(__file__).resolve().parent
ROOT = LOOP.parent
sys.path.insert(0, str(LOOP))
sys.path.insert(0, str(ROOT / "auth"))

import tokens as auth                             # noqa: E402
import quota                                      # noqa: E402
import upload as up                               # noqa: E402
import ytmeta                                     # noqa: E402
import arming  # noqa: E402
from common import (STATE, Stage, config, now, read_json,  # noqa: E402
                    sha256, week_id, write_json)

LANE = "captions"
STATE_FILE = STATE / "captions.json"
CAPTIONS_DIR = ROOT / "captions"

API = "https://www.googleapis.com/youtube/v3/captions"
UPLOAD_API = "https://www.googleapis.com/upload/youtube/v3/captions"
VIDEOS_API = "https://www.googleapis.com/youtube/v3/videos"

# ---- replacing a live track whose local source moved (2026-10-15) ----------
# PR #226 rebuilt sixteen episodes' .srt from measured timing, but this lane
# only ever INSERTED: a video that already had a track was "done" for good, and
# a changed sha merely re-recorded the old track under the new file's hash
# ("found-on-channel"). Seven public videos kept captions timed to an older
# cut. Now a track this lane uploaded is replaced when its source changes.
#
# Replacements are the most deferrable spend there is (a track exists; it is
# only mis-timed), so they get their own quota book and a hard daily cap, and
# they spend only what is left after the upload lanes' reserve AND after this
# run's own inserts. Leftovers carry to the next daily run.
REPLACE_LANE = "captions-replace"
REPLACE_DAILY_CAP = 2000          # units/day; 4 x captions.update at 450
# The live cut must be the timeline the local track was built for. YouTube
# reports whole seconds; the render and its timing.json agree to a few ms.
DURATION_TOLERANCE_S = 2.0
# Only tracks THIS lane sent are ever overwritten. A row recorded from the
# channel ("found-on-channel") may be a human's upload: never replaced.
OURS = ("inserted", "replaced")

FORCE_SSL = "https://www.googleapis.com/auth/youtube.force-ssl"

# One canonical code, matching what the Studio UI now holds channel-wide.
# NEVER "en-US": half the channel saying en and half en-US is an inconsistency
# nothing would ever report.
LANGUAGE = "en"
TRACK_NAME = "English"

RECONSENT = ".venv/bin/python auth/youtube_auth.py"

SCOPE_UNBLOCK = (
    "ONE browser consent, once, on the Mac:\n"
    f"    {RECONSENT}\n"
    "  Sign in as the account that owns @howweknowdeep and click Allow.\n"
    "  auth/tokens.py already lists youtube.force-ssl in SCOPES, and\n"
    "  youtube_auth.py forces the prompt when the stored token is missing a\n"
    "  scope, so that single run is the entire fix. Nothing else is blocked by\n"
    "  it: titles, descriptions, localizations, scheduling and publishing all\n"
    "  work on the scopes already granted. What IS blocked is the source file\n"
    "  for auto-translated subtitles AND auto-dubbed audio in every language,\n"
    "  which is the channel's cheapest route to Partner Programme watch hours\n"
    "  before the threshold doubles on 2026-02-01.")


# ------------------------------------------------------------------- state

def load_state() -> dict:
    d = read_json(STATE_FILE, default={"videos": {}, "blocked": {},
                                       "updated": None})
    d.setdefault("videos", {})
    d.setdefault("blocked", {})
    return d


def save_state(d: dict) -> None:
    d["updated"] = now()
    write_json(STATE_FILE, d)


def srt_for(slug: str) -> Path:
    return CAPTIONS_DIR / f"{slug}.srt"


def cue_count(path: Path) -> int:
    """How many timed cues the file actually contains.

    A zero-cue SRT is a file that exists and says nothing — exactly the shape
    of "runs but inert". It is refused rather than uploaded.
    """
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines()
               if "-->" in line)


def uncaptioned(slugs) -> list[tuple[str, str]]:
    """Which of `slugs` have no usable English .srt, and why — ONE rule.

    The pre-upload gate in loop/cloud_upload.py and this lane must not each
    keep their own idea of "usable", because two components keeping separate
    lists is precisely how the three materials episodes reached YouTube with
    no caption track: V16 read the ledger, the lane read the disk, and nothing
    joined them before the upload. Both callers ask this function.

    Returns [] for an empty selection — an empty list is a clean selection, and
    callers that must not act on nothing say so with their own named stop.
    """
    out: list[tuple[str, str]] = []
    for slug in slugs:
        srt = srt_for(slug)
        if not srt.exists():
            out.append((slug, f"captions/{slug}.srt does not exist"))
        elif cue_count(srt) == 0:
            out.append((slug, f"captions/{slug}.srt has zero timed cues"))
    return out


# --------------------------------------------------------------- the API

def list_tracks(token: str, video_id: str, timeout: int = 30) -> list[dict]:
    """Existing caption tracks. 50 units. The idempotence check."""
    q = urllib.parse.urlencode({"part": "snippet", "videoId": video_id})
    req = urllib.request.Request(f"{API}?{q}",
                                 headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read()).get("items") or []


def insert_track(token: str, video_id: str, srt: Path,
                 timeout: int = 120) -> str:
    """captions.insert, multipart. 400 units. Returns the new caption id.

    Hand-rolled multipart/related because this repo takes no third-party HTTP
    dependency (see auth/tokens.py). The shape is Google's documented one:
    a JSON metadata part, then the file part.
    """
    meta = {"snippet": {"videoId": video_id, "language": LANGUAGE,
                        "name": TRACK_NAME, "isDraft": False}}
    boundary = "howweknow-caption-boundary"
    body = b"".join([
        f"--{boundary}\r\n".encode(),
        b"Content-Type: application/json; charset=UTF-8\r\n\r\n",
        json.dumps(meta).encode("utf-8"), b"\r\n",
        f"--{boundary}\r\n".encode(),
        b"Content-Type: application/octet-stream\r\n\r\n",
        srt.read_bytes(), b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    req = urllib.request.Request(
        f"{UPLOAD_API}?uploadType=multipart&part=snippet",
        data=body, method="POST",
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": f"multipart/related; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())["id"]


def update_track(token: str, caption_id: str, srt: Path,
                 timeout: int = 120) -> dict:
    """captions.update, multipart. 450 units. Replaces the BODY of one track.

    Same caption id, same language, same name: only the timed text changes, so
    no second English track appears and no other language is touched.
    """
    meta = {"id": caption_id, "snippet": {"isDraft": False}}
    boundary = "howweknow-caption-boundary"
    body = b"".join([
        f"--{boundary}\r\n".encode(),
        b"Content-Type: application/json; charset=UTF-8\r\n\r\n",
        json.dumps(meta).encode("utf-8"), b"\r\n",
        f"--{boundary}\r\n".encode(),
        b"Content-Type: application/octet-stream\r\n\r\n",
        srt.read_bytes(), b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    req = urllib.request.Request(
        f"{UPLOAD_API}?uploadType=multipart&part=snippet",
        data=body, method="PUT",
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": f"multipart/related; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def live_meta(token: str, video_ids: list[str],
              timeout: int = 30) -> dict[str, dict]:
    """videos.list contentDetails+status for up to 50 ids. 1 unit per call."""
    out: dict[str, dict] = {}
    for i in range(0, len(video_ids), 50):
        q = urllib.parse.urlencode({"part": "contentDetails,status",
                                    "id": ",".join(video_ids[i:i + 50])})
        req = urllib.request.Request(
            f"{VIDEOS_API}?{q}", headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            for it in json.loads(r.read()).get("items") or []:
                out[it["id"]] = it
    return out


_ISO = re.compile(r"^P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?$")


def iso_seconds(iso: str | None) -> float | None:
    """'PT7M44S' -> 464.0. None for anything unparseable."""
    m = _ISO.match(iso or "")
    if not m or not any(m.groups()):
        return None
    d, h, mi, se = (float(g) if g else 0.0 for g in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def timeline_seconds(slug: str) -> float | None:
    """The measured total the local track was built for (its .timing.json)."""
    try:
        rec = json.loads((CAPTIONS_DIR / f"{slug}.timing.json")
                         .read_text(encoding="utf-8"))
        return float(rec["duration_s"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def local_track_stale(slug: str) -> str | None:
    """visuals/captions.py:derived_stale(), or None where it cannot run.

    A local track that is itself behind its measured timeline must not be
    pushed over the live one; captions_build rebuilds it first.
    """
    try:
        if str(ROOT / "visuals") not in sys.path:
            sys.path.insert(0, str(ROOT / "visuals"))
        import captions as CAP                    # noqa: PLC0415
    except Exception:                             # noqa: BLE001
        return None
    try:
        return CAP.derived_stale(slug)
    except Exception:                             # noqa: BLE001
        return None


def stale_tracks(plan: list[dict], state: dict) -> list[dict]:
    """Plan rows whose LIVE track (uploaded by this lane) is not the local file.

    The recorded srt_sha256 is the sha of the bytes this lane sent; the plan
    row's sha256 is the file on disk now. Different = the live track is stale.
    """
    out = []
    for p in plan:
        rec = state["videos"].get(p["video_id"]) or {}
        if (rec.get("caption_id") and rec.get("source") in OURS
                and rec.get("track_kind", "standard") != "asr"
                and rec.get("srt_sha256") != p["sha256"]):
            out.append(p)
    return out


def replace_order(stale: list[dict], meta: dict[str, dict]) -> list[dict]:
    """Public videos first (what viewers are watching now), then ledger order."""
    def pub(p):
        st = (meta.get(p["video_id"]) or {}).get("status") or {}
        return 0 if st.get("privacyStatus") == "public" else 1
    return sorted(stale, key=lambda p: (pub(p), p.get("order", 0)))


def replace_skip_reason(p: dict, meta: dict[str, dict]) -> str | None:
    """Why this stale track must NOT be replaced now, or None to replace it."""
    slug = p["slug"]
    item = meta.get(p["video_id"])
    if not item:
        return "videos.list did not return the video"
    why = local_track_stale(slug)
    if why:
        return f"the local track is itself stale ({why})"
    want = timeline_seconds(slug)
    if want is None:
        return f"captions/{slug}.timing.json has no measured duration_s"
    live = iso_seconds((item.get("contentDetails") or {}).get("duration"))
    if live is None:
        return "the live video reports no duration"
    if abs(live - want) > DURATION_TOLERANCE_S:
        return (f"the live cut is {live:.0f}s but the local track was built "
                f"for a {want:.1f}s timeline - replacing would mis-time it "
                f"the other way")
    return None


def replace_budget(want: int, unbooked: int = 0) -> int:
    """How many captions.update calls today may take, at most `want`.

    Bounded twice: the lane's own daily cap (counted from quota.json, so a
    second run the same day sees the first's spend), and units_affordable()
    behind deferrable_reserve() plus whatever this run has spent but not yet
    booked - so a replacement can never eat an upload's or an insert's units.
    """
    done_today = int((quota._load().get("by_lane") or {})  # noqa: SLF001
                     .get(REPLACE_LANE, 0))
    by_cap = max(0, REPLACE_DAILY_CAP - done_today) // quota.CAPTION_UPDATE
    by_day = quota.units_affordable(
        quota.CAPTION_UPDATE, want,
        reserve=quota.deferrable_reserve() + max(0, unbooked))
    return max(0, min(want, by_cap, by_day))


def replace_stale(token: str, plan: list[dict], state: dict, st,
                  unbooked: int = 0, dry_run: bool = False) -> dict:
    """Replace every stale live track that is safe and affordable today.

    Returns {"replaced": [...], "skipped": {slug: why}, "deferred": [...],
    "spent_list": units}. captions.update spend is booked to REPLACE_LANE as
    each call returns (a rejected call still costs); the 1-unit videos.list is
    returned for the caller to book under LANE.
    """
    out = {"replaced": [], "skipped": {}, "deferred": [], "spent_list": 0}
    stale = stale_tracks(plan, state)
    if not stale:
        return out
    meta = live_meta(token, [p["video_id"] for p in stale])
    out["spent_list"] = -(-len(stale) // 50) * quota.VIDEO_READ
    ready = []
    for p in replace_order(stale, meta):
        why = replace_skip_reason(p, meta)
        if why:
            out["skipped"][p["slug"]] = why
            st.note(f"{p['slug']}: live track is stale but NOT replaced: {why}")
        else:
            ready.append(p)
    n = replace_budget(len(ready), unbooked=unbooked + out["spent_list"])
    out["deferred"] = [p["slug"] for p in ready[n:]]
    if out["deferred"]:
        st.note(f"replacing {n} of {len(ready)} stale live track(s) today "
                f"(cap {REPLACE_DAILY_CAP} units/day, after the upload "
                f"reserve); the next daily run takes "
                f"{', '.join(out['deferred'])}")
    for p in ready[:n]:
        vid, slug = p["video_id"], p["slug"]
        rec = state["videos"][vid]
        if dry_run:
            st.note(f"DRY RUN: would replace {slug}'s live track "
                    f"{rec['caption_id']}")
            continue
        try:
            update_track(token, rec["caption_id"], Path(p["srt"]))
        except urllib.error.HTTPError as e:
            quota.spend(quota.CAPTION_UPDATE, REPLACE_LANE)
            detail = e.read().decode("utf-8", "ignore")[:400]
            if e.code == 404:
                rec.pop("caption_id", None)
                rec["lost_at"] = now()
                st.work(f"{slug}: the track to replace is GONE from YouTube "
                        f"- recorded as missing so the next run inserts it")
            else:
                st.note(f"{slug}: captions.update failed {e.code} {detail}")
            continue
        quota.spend(quota.CAPTION_UPDATE, REPLACE_LANE)
        rec.update({"previous_sha256": rec.get("srt_sha256"),
                    "srt_sha256": p["sha256"], "cues": p["cues"],
                    "source": "replaced", "replaced_at": now()})
        out["replaced"].append(slug)
        st.work(f"{slug}: REPLACED the live {LANGUAGE} track "
                f"{rec['caption_id']} with the re-timed .srt "
                f"({p['cues']} cues, sha {p['sha256'][:12]})")
    state["replace"] = {"at": now(), "replaced": out["replaced"],
                        "skipped": out["skipped"],
                        "deferred": out["deferred"]}
    return out


def build_plan(live: list[dict], state: dict) -> tuple[list[dict], list[str]]:
    """One row per live video with a usable .srt; gaps say why the rest lack one.

    `already` means YouTube carries a track THIS lane recorded - whether or not
    the local file has moved since. A moved file is a REPLACEMENT
    (stale_tracks), never a fresh insert: the insert path's captions.list would
    find the old track and re-record it under the new hash, which is exactly
    how sixteen re-timed tracks were reported live while the old ones played.
    """
    plan, gaps = [], []
    for i, row in enumerate(live):
        slug, vid = row["slug"], row["video_id"]
        srt = srt_for(slug)
        if not srt.exists():
            gaps.append(f"{slug}: captions/{slug}.srt does not exist")
            continue
        cues = cue_count(srt)
        if cues == 0:
            gaps.append(f"{slug}: captions/{slug}.srt has zero timed cues")
            continue
        rec = state["videos"].get(vid)
        plan.append({"slug": slug, "video_id": vid, "srt": str(srt),
                     "cues": cues, "sha256": sha256(srt), "order": i,
                     "already": bool(rec and rec.get("caption_id"))})
    return plan, gaps


def _is_scope_error(e: urllib.error.HTTPError, detail: str) -> bool:
    return e.code in (401, 403) and (
        "insufficientPermissions" in detail or "forbidden" in detail.lower()
        or "insufficient authentication scopes" in detail.lower())


# ---------------------------------------------------------------- the lane

def verify_order(shipped: list[dict], state: dict, budget: int) -> list[dict]:
    """Every shipped track, in the order this run should re-verify them.

    Least recently TRIED first, and at most ONE of the first `budget` places
    for a video whose last verification call failed. Until 2026-12-04 the order
    was verified_at alone, which a failed call never moves: three videos
    YouTube stopped returning (captions.list 404 for
    why-is-carbon-fiber-so-strong, why-is-steel-so-strong and
    06-why-some-deep-sea-creatures-are-transparent) held the whole 3-wide
    budget every day, so every run from 2026-12-02 confirmed nothing and
    stopped CAPTIONS_INERT while 40 live tracks went unchecked. A failing video
    is still retried, one a run; it can no longer starve the rest.
    """
    def rec(p: dict) -> dict:
        return state["videos"].get(p["video_id"], {})

    def last_tried(p: dict) -> str:
        r = rec(p)
        return max(r.get("verified_at") or "", r.get("verify_failed_at") or "")

    def failing(p: dict) -> bool:
        r = rec(p)
        return (r.get("verify_failed_at") or "") > (r.get("verified_at") or "")

    healthy = sorted((p for p in shipped if not failing(p)), key=last_tried)
    bad = sorted((p for p in shipped if failing(p)), key=last_tried)
    pick = healthy[:budget - 1] + bad[:1] if budget > 1 else (healthy or bad)[:1]
    return pick + [p for p in healthy + bad if p not in pick]


def reverify(shipped: list[dict], state: dict, budget: int, calls: int,
             st, lister) -> tuple[int, int]:
    """Re-verify up to `budget` tracks, making at most `calls` captions.list calls.

    A failed call (a video YouTube no longer returns answers 404) does not use
    up a check: the next track in verify_order takes its place while calls
    remain. Without that, the first run after this fix would still spend all
    three places on the three dead videos no run had marked yet.
    Returns (confirmed, units spent).
    """
    confirmed = checked = spent = 0
    for n, p in enumerate(verify_order(shipped, state, budget)):
        if n >= calls or checked >= budget:
            break
        vid, slug = p["video_id"], p["slug"]
        try:
            tracks = lister(vid)
        except urllib.error.HTTPError as e:
            spent += quota.CAPTION_LIST      # a refused call still costs
            state["videos"][vid]["verify_failed_at"] = now()
            st.note(f"{slug}: verification call failed {e.code}")
            continue
        spent += quota.CAPTION_LIST
        checked += 1
        ids = {t["id"] for t in tracks}
        rec = state["videos"][vid]
        if rec["caption_id"] in ids:
            rec["verified_at"] = now()
            confirmed += 1
            st.work(f"{slug}: confirmed the {LANGUAGE} track is still "
                    f"on YouTube ({rec['caption_id']})")
        else:
            rec.pop("caption_id", None)
            rec["lost_at"] = now()
            st.work(f"{slug}: the caption track this lane uploaded is "
                    f"GONE from YouTube — recorded as missing so the "
                    f"next run re-uploads it")
    return confirmed, spent


def inert_code(pending: int, shipped: int, budget: int,
               inserted: int, confirmed: int) -> str | None:
    """Which named stop, if any, the end-of-run tripwire takes.

    None            the run did real work (uploaded or re-verified a track).
    CAPTIONS_QUOTA_DEFERRED
                    nothing was pending, tracks are on record, and the
                    re-verification budget was 0 because the day's remaining
                    units are reserved for the upload lane. Issue #148
                    (2026-10-03): handoff + shorts-cloud had spent 7,905 of the
                    day's 10,000 units, so 0 pending / 34 on record / budget 0
                    paged the owner as CAPTIONS_INERT. Nothing was inert - the
                    lane stood aside, which is the self-resolving deferral
                    loop/stop_policy.json already names.
    CAPTIONS_INERT  everything else: there WAS something to do (a pending
                    upload, or budget to re-verify with) and nothing happened.
    """
    if inserted or confirmed:
        return None
    if pending == 0 and shipped > 0 and budget == 0:
        return "CAPTIONS_QUOTA_DEFERRED"
    return "CAPTIONS_INERT"


def run(limit: int = 15, dry_run: bool = False, verify: int = 3) -> int:
    cfg = config()
    state = load_state()

    with Stage(LANE, week_id(),
               zero_work_hint="No live video in loop/state/ledger.json had an "
                              "English .srt in captions/. Narration writes "
                              "those; if the ledger has rows and captions/ "
                              "does not, the render side is what broke.") as st:
        # The schedule fires every day; this decides whether a
        # SCHEDULED run may act. Unarmed, it says so where a human
        # sees it instead of the lane being silently absent.
        arming.gate(st, 'reach')
        live = ytmeta.live_videos()
        if not live:
            st.named_stop("NOTHING_PUBLISHED",
                          "loop/state/ledger.json lists no live video, so "
                          "there is nothing to caption",
                          unblock="Upload an episode first; this lane runs "
                                  "after the upload lane, never before it.")

        # ---- real work that happens whether or not we can reach YouTube ----
        # Same principle as loop/upload.py composing its payloads under a
        # blocked credential: the moment the scope appears, the first run has
        # nothing left to figure out, and a broken .srt is found today rather
        # than in the middle of a 400-unit call.
        plan, gaps = build_plan(live, state)
        for p in plan:
            st.work(f"verified {p['slug']}: {p['cues']} timed cues, sha "
                    f"{p['sha256'][:12]}…"
                    + (" (already shipped)" if p["already"]
                       else " — NEEDS a track"))
        for g in gaps:
            st.note(g)

        if not plan:
            st.named_stop(
                "NO_CAPTION_FILES",
                f"{len(live)} live video(s) but not one usable .srt in "
                f"captions/",
                detail={"gaps": gaps},
                unblock="Narration writes captions/<slug>.srt. Re-run "
                        "bin/batch-session.sh for the affected episodes.")

        pending = [p for p in plan if not p["already"]]
        shipped = [p for p in plan if p["already"]]
        write_json(STATE / "captions_manifest.json",
                   {"week": week_id(), "at": now(), "plan": plan, "gaps": gaps})

        # ---- the credential ------------------------------------------------
        creds = up.load_credentials(cfg)
        if not creds or creds.get("unusable"):
            code, msg, unblock = up.credential_stop(creds, cfg)
            st.named_stop(code,
                          f"{len(pending)} video(s) need an English caption "
                          f"track but " + msg,
                          detail={"pending": [p["slug"] for p in pending]},
                          unblock=unblock)

        # ---- the scope -----------------------------------------------------
        # Checked BEFORE spending anything. The same information arrives as a
        # 403 after the fact, at 400 units and in the shape of a traceback.
        granted = creds.get("scopes") or []
        if granted and FORCE_SSL not in granted:
            for p in pending:
                state["blocked"][p["video_id"]] = {
                    "slug": p["slug"], "reason": "CAPTIONS_SCOPE_MISSING",
                    "since": now(), "sha256": p["sha256"]}
            state["token_scopes"] = sorted(granted)
            state["token_has_force_ssl"] = False
            save_state(state)
            st.named_stop(
                "CAPTIONS_SCOPE_MISSING",
                f"{len(pending)} episode(s) have a checked, timed English .srt "
                f"ready to send, but this credential was never granted "
                f"{FORCE_SSL}, which captions.insert requires. NOTHING IS "
                f"WRONG WITH THE FILES — what is missing is the source track "
                f"for auto-translated subtitles and auto-dubbed audio, so the "
                f"channel's entire non-English reach is off until one consent "
                f"is given.",
                detail={"pending": [p["slug"] for p in pending],
                        "granted_scopes": sorted(granted),
                        "needs": FORCE_SSL},
                unblock=SCOPE_UNBLOCK)

        token = up.access_token(creds)

        ch = auth.channel(token)
        if not ch["ok"] or not ch["matches_expected"]:
            st.named_stop(
                "WRONG_CHANNEL" if ch["ok"] else "CHANNEL_UNREADABLE",
                f"refusing to write captions: "
                + (f"the credential authorises '{ch.get('title')}', not "
                   f"{auth.EXPECTED_HANDLE}" if ch["ok"] else ch["detail"]),
                unblock="Run: .venv/bin/python auth/check_auth.py")

        # ---- the allowance -------------------------------------------------
        # BOTH irreversible lanes, not just the episode. Captions can wait
        # a day; a 19:00 Shorts slot cannot, and at 9 Shorts a week the
        # evening lane is now the more frequent of the two.
        reserve = quota.deferrable_reserve()
        afford = quota.units_affordable(quota.PER_CAPTION,
                                        min(limit, len(pending)),
                                        reserve=reserve)
        # RECORD EVERY DEFERRAL, INCLUDING WHEN afford IS ZERO. The backfill
        # genuinely spans several days at 450 units a video, and V16 would
        # otherwise be red on every one of them for a lane working exactly as
        # designed - which is how a validator stops being read.
        #
        # But the excuse is BOUNDED: V16 accepts a QUOTA_DEFERRED video only
        # for DEFER_GRACE_DAYS from the day it was FIRST deferred, and `since`
        # is never refreshed. A backfill that stalls goes red on its own,
        # without anyone remembering to check.
        #
        # This runs BEFORE the QUOTA_EXHAUSTED stop, not after: the day the
        # allowance is entirely gone is exactly the day every remaining video
        # is deferred, and a stop raised first would skip the record.
        for pend in pending[afford:]:
            prior = state["blocked"].get(pend["video_id"]) or {}
            state["blocked"][pend["video_id"]] = {
                "slug": pend["slug"], "reason": "QUOTA_DEFERRED",
                "since": (prior.get("since")
                          if prior.get("reason") == "QUOTA_DEFERRED"
                          else now()),          # first deferral wins
                "sha256": pend["sha256"]}
        if pending[afford:]:
            state["token_has_force_ssl"] = True
            state["token_scopes"] = sorted(granted)
            save_state(state)

        if pending and afford == 0:
            st.named_stop(
                "QUOTA_EXHAUSTED",
                f"{len(pending)} episode(s) still need a caption track but "
                f"today's allowance cannot fund one at "
                f"{quota.PER_CAPTION} units while keeping {reserve} back for "
                f"the upload lane. They are recorded as QUOTA_DEFERRED and "
                f"tomorrow's run takes them. "
                f"{quota.report()}",
                detail={"deferred": len(pending),
                        "resets_at": quota.next_reset()},
                unblock="Nothing to do. The allowance resets at midnight "
                        "Pacific and this lane runs daily; the backfill "
                        "finishes over a few days by design.")
        if pending and afford < len(pending):
            st.note(f"quota funds {afford} of {len(pending)} today "
                    f"({quota.PER_CAPTION} units each, {reserve} reserved for "
                    f"the upload lane)")
            # RECORD THE DEFERRAL, with a date. The backfill genuinely spans
            # several days at 450 units a video, and V16 would otherwise be red
            # every one of them for a lane that is working exactly as designed
            # - which is how a validator stops being read.
            #
            # But the excuse is BOUNDED: V16 accepts a QUOTA_DEFERRED video
            # only for DEFER_GRACE_DAYS from the day it was FIRST deferred, and
            # `since` is never refreshed. A backfill that stalls goes red on
            # its own, without anyone remembering to check.


        inserted, confirmed, spent = 0, 0, 0

        for p in pending[:afford]:
            vid, slug = p["video_id"], p["slug"]
            try:
                existing = list_tracks(token, vid)
                spent += quota.CAPTION_LIST
            except urllib.error.HTTPError as e:
                detail = e.read().decode("utf-8", "ignore")[:400]
                if _is_scope_error(e, detail):
                    quota.spend(spent, LANE)
                    save_state(state)
                    st.named_stop("CAPTIONS_SCOPE_MISSING",
                                  f"YouTube refused captions.list for {slug}: "
                                  f"HTTP {e.code}. The grant is missing "
                                  f"{FORCE_SSL}.",
                                  detail=detail, unblock=SCOPE_UNBLOCK)
                st.note(f"{slug}: captions.list failed {e.code} {detail}")
                continue

            # AN ASR TRACK IS NOT A CAPTION TRACK FOR THIS PURPOSE.
            #
            # Every one of these videos already returns an `en` track from
            # captions.list, and the first version of this lane recorded that
            # as "already shipped" and moved on - a false green that would have
            # satisfied V16 while not one real track existed. Checked on
            # 2026-09-02: `trackKind` is `asr` on all of them. That is
            # YouTube's own speech recognition guessing at the audio.
            #
            # It is not what this channel ships. The .srt in captions/ IS the
            # narration script, timed to the render, with NOAA, MBARI, JAMSTEC
            # and Challenger Deep spelled the way the sources spell them. ASR
            # invents text, and "no invented text" is the one rule this
            # pipeline does not bend. An uploaded standard track also takes
            # precedence over the ASR one, so uploading is the fix, not a
            # duplicate.
            #
            # So only a `standard` track counts as ours.
            asr = [c for c in existing
                   if (c.get("snippet") or {}).get("language") == LANGUAGE
                   and (c.get("snippet") or {}).get("trackKind") == "asr"]
            mine = [c for c in existing
                    if (c.get("snippet") or {}).get("language") == LANGUAGE
                    and (c.get("snippet") or {}).get("trackKind") != "asr"]
            if mine:
                # Already there — recorded but not re-uploaded. Two English
                # tracks on one video is a mess only a human can untangle.
                state["videos"][vid] = {
                    "slug": slug, "caption_id": mine[0]["id"],
                    "language": LANGUAGE, "srt_sha256": p["sha256"],
                    "track_kind": (mine[0]["snippet"] or {}).get("trackKind",
                                                                 "standard"),
                    "source": "found-on-channel", "recorded_at": now()}
                state["blocked"].pop(vid, None)
                confirmed += 1
                st.work(f"{slug}: YouTube already carries an uploaded "
                        f"{LANGUAGE} track ({mine[0]['id']}) — recorded, not "
                        f"duplicated")
                continue
            if asr:
                st.note(f"{slug}: the only {LANGUAGE} track on YouTube is ASR "
                        f"(machine-transcribed). Uploading the real one; it "
                        f"takes precedence.")

            if dry_run:
                st.note(f"DRY RUN: would insert {LANGUAGE} track for {slug} "
                        f"({p['cues']} cues)")
                continue

            try:
                cid = insert_track(token, vid, Path(p["srt"]))
                spent += quota.CAPTION_INSERT
            except urllib.error.HTTPError as e:
                detail = e.read().decode("utf-8", "ignore")[:400]
                spent += quota.CAPTION_INSERT     # a rejected call still costs
                if _is_scope_error(e, detail):
                    quota.spend(spent, LANE)
                    save_state(state)
                    st.named_stop("CAPTIONS_SCOPE_MISSING",
                                  f"YouTube refused captions.insert for "
                                  f"{slug}: HTTP {e.code}. The grant is "
                                  f"missing {FORCE_SSL}.",
                                  detail=detail, unblock=SCOPE_UNBLOCK)
                st.note(f"{slug}: captions.insert failed {e.code} {detail}")
                continue

            state["videos"][vid] = {
                "slug": slug, "caption_id": cid, "language": LANGUAGE,
                "srt_sha256": p["sha256"], "cues": p["cues"],
                "track_kind": "standard",
                "source": "inserted", "recorded_at": now()}
            state["blocked"].pop(vid, None)
            inserted += 1
            st.work(f"{slug}: uploaded the {LANGUAGE} caption track -> {cid}. "
                    f"Auto-translated subtitles and auto-dubbed audio now have "
                    f"a source.")

        # ---- re-timed sources: REPLACE the stale live tracks ---------------
        # After the inserts (a video with no track outranks a mis-timed one)
        # and before re-verification. Booked to REPLACE_LANE as it goes.
        rep = {"replaced": [], "skipped": {}, "deferred": []}
        try:
            rep = replace_stale(token, plan, state, st, unbooked=spent,
                                dry_run=dry_run)
            spent += rep.get("spent_list", 0)
        except urllib.error.HTTPError as e:
            st.note(f"replacement pass: videos.list failed {e.code}")
        replaced = len(rep["replaced"])

        # ---- steady state: VERIFY, do not merely assume ---------------------
        # On a day with nothing to insert this lane still has real work: a
        # track deleted in Studio would otherwise never be noticed, and the
        # state file would keep asserting a reach that no longer exists.
        # Oldest-checked first, budget-capped, so it costs 50 units a video.
        budget = 0
        if not dry_run:
            budget = quota.units_affordable(
                quota.CAPTION_LIST, verify,
                reserve=quota.deferrable_reserve() + max(0, spent))
            # A failed call may take a second place (see reverify), so the
            # call cap is twice the check budget, from the same reserve.
            calls = quota.units_affordable(
                quota.CAPTION_LIST, 2 * verify,
                reserve=quota.deferrable_reserve() + max(0, spent))
            got, used = reverify(shipped, state, budget, calls, st,
                                 lambda v: list_tracks(token, v))
            confirmed += got
            spent += used

        state["token_has_force_ssl"] = True
        state["token_scopes"] = sorted(granted) if granted else \
            state.get("token_scopes")
        save_state(state)
        if spent:
            quota.spend(spent, LANE)
            st.note(f"spent {spent} quota units. {quota.report()}")

        # A real caption track just went onto a real, live video. That is the
        # caption half of the evidence loop/arming.py is waiting for; record
        # it so a scheduled run tomorrow no longer has to stop and ask.
        if inserted and not dry_run:
            arming.record_success(
                'reach', detail=f"uploaded {inserted} caption track(s)")

        # ---- the inertness tripwire ----------------------------------------
        # Rule 0 already forbids exiting 0 with no units, and the .srt
        # verification above always books units. That is exactly why this
        # separate check exists: without it, a run that reached YouTube and
        # touched nothing at all would still look green on the strength of
        # having read some files off disk.
        code = None if dry_run else inert_code(
            len(pending), len(shipped), budget, inserted + replaced,
            confirmed)
        if code == "CAPTIONS_QUOTA_DEFERRED":
            st.named_stop(
                "CAPTIONS_QUOTA_DEFERRED",
                f"nothing to upload (0 pending, {len(shipped)} on record) and "
                f"the day's remaining units are reserved for the upload lane, "
                f"so re-verifying existing tracks waits for tomorrow's "
                f"allowance. {quota.report()}",
                detail={"shipped": [p["slug"] for p in shipped],
                        "budget": budget},
                unblock="Nothing. The allowance resets at midnight Pacific "
                        "and this lane re-verifies then.")
        elif code == "CAPTIONS_INERT":
            st.named_stop(
                "CAPTIONS_INERT",
                f"the lane authenticated and then neither uploaded nor "
                f"confirmed a single caption track "
                f"({len(pending)} pending, {len(shipped)} on record). It read "
                f"files off disk and called that a day.",
                detail={"pending": [p["slug"] for p in pending],
                        "shipped": [p["slug"] for p in shipped],
                        "afford": afford},
                unblock="Check loop/state/captions.json against YouTube "
                        "Studio. If the state file claims tracks that are not "
                        "there, delete those rows and re-run.")

    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--limit", type=int, default=15,
                    help="max caption tracks to insert this run")
    ap.add_argument("--verify", type=int, default=3,
                    help="how many already-shipped tracks to re-check (50 "
                         "units each)")
    ap.add_argument("--dry-run", action="store_true",
                    help="plan and manifest only; insert nothing")
    a = ap.parse_args()
    return run(limit=a.limit, dry_run=a.dry_run, verify=a.verify)


if __name__ == "__main__":
    raise SystemExit(main())
