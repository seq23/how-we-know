#!/usr/bin/env python3
"""WHISPER ALMANAC, PER LANE: views, watch hours and subscribers, read from YouTube.

    python loop/whisper_scorecard.py run      # read the channel, write loop/state/whisper_channel.json
    python loop/whisper_scorecard.py report   # the lanes, this week's mix and the click rates, from the last read

Her plan 9 Nov 2026: reach monetisation fastest (1,000 subscribers and 4,000
watch hours). Four lanes (history, neville, money, rotating; config `lanes`).
This step reads the channel's OWN numbers with the @whisperalmanac grant
(auth/whisper_youtube_auth.py; its scopes include yt-analytics.readonly) and
writes them where the weekly mix reads them (loop/whisper_lane.weekly_mix):

  * channel: subscribers, total views, watch hours over the last 365 days;
  * per lane, over the last 28 days: videos public, views, watch hours,
    subscribers gained, watch hours per video;
  * THE WEEKLY RE-WEIGHTING (her yes 11 Nov 2026, replacing the single 30-day
    check): at the first read on or after each Monday (Central), from 14 days
    after the first public upload, the lane with the most watch hours per
    video gets the next week's spare nights (decide; loop/whisper_lane.reweight);
  * THE 48-HOUR CLICK-RATE CHECK (same yes): a video public 48+ hours whose
    thumbnail click rate is under 4% on 100+ impressions gets ONE line in her
    morning email's Notices - swap the thumbnail in Test & Compare
    (click_rates, click_notices). Impressions come from the YouTube Reporting
    API (loop/reach.py's report); the Analytics API does not serve them.

  * THE MEDIANS (the Boss OS row's "median views per long episode in its
    first 14 days", day 30/60 checks): read per episode, see medians().

Nothing here is ever estimated: a number YouTube did not return is null and
reads "not read". The read is three independent parts (rebuilt 30 Nov 2026,
after fourteen nights of a 403 wrote nothing at all): the report is written
EVERY night, a refused part keeps its last numbers with `as_of` and Google's
own reason under `not_read`, and the refusal is classified from Google's
structured reason field (classify): not granted -> WHISPER_ANALYTICS_ACCOUNT_NOT_GRANTED
(green, the Sunday key line), transient -> WHISPER_ANALYTICS_NOT_READ,
anything else -> WHISPER_ANALYTICS_REFUSED (red). Runs on the Mac in the
nightly batch, right after the upload step (bin/batch-session.sh
phase_whisper_upload): no new job. Under LOOP_DRY_RUN the grant is refused
(WHISPER_ANALYTICS_NOT_READ, a note).
"""
from __future__ import annotations

import datetime as _dt
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

from pathlib import Path
from zoneinfo import ZoneInfo

LOOP = Path(__file__).resolve().parent
sys.path.insert(0, str(LOOP))

import whisper_lane as WL                                   # noqa: E402

STAGE = "whisper-scorecard"
ANALYTICS = "https://youtubeanalytics.googleapis.com/v2/reports"
DATA = "https://www.googleapis.com/youtube/v3"
LANES = ("food", "ocean", "neville", "money", "rotating", "psalm")   # her decision 9 Nov 2026; Psalm Nights 18 Nov
WINDOW = 28                        # config mix.reweight.window_days
CT = ZoneInfo("America/Chicago")


class Refused(Exception):
    """A Google API that did not answer, in Google's own words: which API
    (`api`: "analytics" or "data"), the HTTP status, every structured reason
    the error body carries, its sentence and, for an API that is switched off,
    the activation URL Google itself returns (common.google_api_error)."""

    def __init__(self, api: str, err: dict):
        self.api, self.err = api, dict(err)
        super().__init__(f"{api}: HTTP {err.get('http')} {err.get('reason') or ''} {err.get('message') or ''}".strip())

    def record(self, now: _dt.datetime) -> dict:
        return {"api": self.api, **self.err, "at": now.strftime("%Y-%m-%dT%H:%M:%SZ")}


def _api_of(url: str) -> str:
    return "analytics" if url.startswith(ANALYTICS) else "data"


def _get(url: str, token: str, **q) -> dict:
    import common as C                                      # noqa: PLC0415
    req = urllib.request.Request(f"{url}?{urllib.parse.urlencode(q)}",
                                 headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise Refused(_api_of(url), C.google_api_error(e)) from e
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise Refused(_api_of(url), {"http": None, "reason": "network", "reasons": ["network"],
                                     "message": f"{type(e).__name__}: {str(e)[:160]}",
                                     "activation_url": None, "help_url": None}) from e
    except ValueError as e:
        raise Refused(_api_of(url), {"http": 200, "reason": "unreadable_body", "reasons": ["unreadable_body"],
                                     "message": f"the answer was not JSON: {str(e)[:120]}",
                                     "activation_url": None, "help_url": None}) from e


# WHICH REFUSAL IS WHICH (30 Nov 2026, change rc_m8p4pe4yg5bbn930). Decided
# from Google's STRUCTURED reason codes, never by matching words in prose
# (RUNBOOK: QUOTA_MARKERS once matched the word "quota" in unrelated output).
#   not_granted  only her Google account can clear it: the API is switched off
#                on the Almanac's Cloud project, or the sign-in lacks the
#                analytics permission. Green, owner_action, every Sunday.
#   transient    quota, rate limit, a 5xx, a timeout: the next night reads it.
#   red          anything else - a refusal nobody has classified is a defect.
NOT_GRANTED_REASONS = {"accessNotConfigured", "SERVICE_DISABLED", "insufficientPermissions",
                       "ACCESS_TOKEN_SCOPE_INSUFFICIENT"}
TRANSIENT_REASONS = {"quotaExceeded", "rateLimitExceeded", "userRateLimitExceeded", "dailyLimitExceeded",
                     "RATE_LIMIT_EXCEEDED", "backendError", "internalError", "network"}
SCOPE_REASONS = {"insufficientPermissions", "ACCESS_TOKEN_SCOPE_INSUFFICIENT"}


def classify(err: dict) -> str:
    """"not_granted" | "transient" | "red" for one refusal record."""
    reasons = set(err.get("reasons") or ([err["reason"]] if err.get("reason") else []))
    if reasons & NOT_GRANTED_REASONS:
        return "not_granted"
    code = err.get("http")
    if reasons & TRANSIENT_REASONS or code is None or code == 429 or (isinstance(code, int) and code >= 500):
        return "transient"
    return "red"


def what_clears(errs: list[dict]) -> str:
    """The exact steps for every not_granted refusal tonight, from Google's own
    answers: one Enable link per switched-off API (30 Nov 2026: Analytics AND
    Reporting were both off), and the sign-in step if a permission is missing."""
    steps, urls = [], []
    for err in errs:
        url = err.get("activation_url")
        if url and url not in urls and not (set(err.get("reasons") or []) & SCOPE_REASONS):
            urls.append(url)
    for url in urls:
        steps.append(f"open {url} and click Enable")
    if any(set(e.get("reasons") or []) & SCOPE_REASONS for e in errs):
        steps.append("on the Mac run `.venv/bin/python auth/whisper_youtube_auth.py`, pick Whisper Almanac and "
                     "click Allow on every permission, including 'View YouTube Analytics reports'")
    if not steps:
        steps.append("open the Almanac's own Google Cloud project, APIs & Services > Library, and enable "
                     "'YouTube Analytics API' and 'YouTube Reporting API' (docs/WHISPER_ALMANAC.md lists every "
                     "API that project needs)")
    return ("Signed in as the Whisper Almanac Google account: " + "; then ".join(steps)
            + ". The next nightly batch reads the numbers.")


def _rows(d: dict) -> list[dict]:
    cols = [h["name"] for h in d.get("columnHeaders", [])]
    return [dict(zip(cols, r)) for r in d.get("rows") or []]


def _public(k: dict, now: _dt.datetime) -> _dt.datetime | None:
    t = k.get("scheduled_publish_at") or k.get("uploaded_at")
    if not (k.get("video_id") and t):
        return None
    t = _dt.datetime.fromisoformat(t.replace("Z", "+00:00"))
    return t if t <= now else None


def lane_videos(now: _dt.datetime, c: dict) -> dict[str, list[tuple[str, _dt.datetime]]]:
    out: dict[str, list] = {ln: [] for ln in LANES}
    for f in WL.all_scripts():
        k = WL.KITS / f.stem / "kit.json"
        if not k.exists():
            continue
        kit = json.loads(k.read_text())
        when = _public(kit, now)
        if when:
            out[kit.get("lane") or WL.lane_of(WL.parse(f), c)].append((kit["video_id"], when))
    return out


def summarise(per_video: dict[str, dict], lanes: dict[str, list], now: _dt.datetime) -> dict:
    """Lane totals from per-video rows. A lane with no public video is all
    nulls; a video YouTube returned no row for counts as zero views only
    because YouTube reports no row for a video nobody watched."""
    out = {}
    for ln, vids in lanes.items():
        if not vids:
            out[ln] = {"videos_28d": 0, "views_28d": None, "watch_hours_28d": None,
                       "subscribers_28d": None, "watch_hours_per_video": None,
                       "first_public": None}
            continue
        rows = [per_video.get(v, {}) for v, _ in vids]
        hours = sum(float(r.get("estimatedMinutesWatched") or 0) for r in rows) / 60
        first = min(t for _, t in vids)
        out[ln] = {"videos_28d": len(vids),
                   "views_28d": int(sum(float(r.get("views") or 0) for r in rows)),
                   "watch_hours_28d": round(hours, 2),
                   "subscribers_28d": int(sum(float(r.get("subscribersGained") or 0) for r in rows)),
                   "watch_hours_per_video": round(hours / len(vids), 2),
                   "first_public": first.strftime("%Y-%m-%d")}
    return out


# A day's YouTube Analytics numbers settle over the following ~3 days: a
# first-14-days window is read only once its last day is this far behind,
# so a median is never taken over days YouTube has not finished counting.
ANALYTICS_LAG_DAYS = 3
MEDIAN_WINDOWS = (14, 28)
SHORT_MAX_S = 180                  # anything this short is a Short, never a long episode
PT = ZoneInfo("America/Los_Angeles")   # the Analytics API's day boundary


def _as_of(old: dict, section: str) -> str | None:
    """When a section's carried numbers were last really read. A report from
    before sections existed was only ever written on a full read, so its
    `at` is that date."""
    if "as_of" not in old:
        return old.get("at")
    return (old.get("as_of") or {}).get(section)


def first_window_views(token: str, vid: str, when: _dt.datetime, days: int, get=None) -> int:
    """Views of one video over its own first `days` days (Pacific dates).
    YouTube returns no row for a video nobody watched: that is 0, not unread."""
    get = get or _get
    start = when.astimezone(PT).date()
    rows = _rows(get(ANALYTICS, token, ids="channel==MINE", startDate=start.isoformat(),
                     endDate=(start + _dt.timedelta(days=days - 1)).isoformat(),
                     metrics="views", dimensions="video", filters=f"video=={vid}"))
    return int(sum(float(r.get("views") or 0) for r in rows))


def medians(token: str, now: _dt.datetime, kits: dict[str, dict], cache: dict,
            refused: Refused | None = None, get=None) -> dict:
    """{"14": {...}, "28": {...}}: the median views per long episode over its
    first 14 (28) days. Three outcomes, never conflated:
      status "read"                     value = the median, episodes = how many;
      status "not_read"                 Analytics refused; value null, Google's words;
      status "not_enough_episodes_yet"  no episode is that old yet; value null,
                                        with the date the next one qualifies.
    `cache` (vid -> {"14": n, "28": n}) keeps every window already read: a
    finished window never changes, so it is read once and survives a refusal."""
    import statistics                                       # noqa: PLC0415
    out: dict[str, dict] = {}
    long_eps = []
    for k in kits.values():
        when = _public(k, now)
        if when and float(k.get("length_s") or 0) > SHORT_MAX_S:
            long_eps.append((k["video_id"], when))
    for days in MEDIAN_WINDOWS:
        key = str(days)
        ready, waiting = [], []
        for vid, when in long_eps:
            last_day = when.astimezone(PT).date() + _dt.timedelta(days=days - 1)
            settles = last_day + _dt.timedelta(days=ANALYTICS_LAG_DAYS)
            (ready if now.astimezone(PT).date() >= settles else waiting).append((vid, when, settles))
        nxt = min((s for _, _, s in waiting), default=None)
        if not ready:
            out[key] = {"status": "not_enough_episodes_yet", "value": None, "episodes": 0,
                        "public_long_episodes": len(long_eps),
                        "next_qualifies": nxt.isoformat() if nxt else None,
                        "why": (f"no long episode has finished its first {days} days (and the {ANALYTICS_LAG_DAYS} "
                                f"days YouTube takes to count them) yet; "
                                + (f"the first qualifies on {nxt:%a %d %b %Y}" if nxt else "none is public yet"))}
            continue
        for vid, when, _ in ready:
            if key in cache.get(vid, {}) or refused is not None:
                continue
            try:
                cache.setdefault(vid, {})[key] = first_window_views(token, vid, when, days, get)
            except Refused as r:
                refused = r
        got = [cache[v][key] for v, _, _ in ready if key in cache.get(v, {})]
        if len(got) < len(ready):
            out[key] = {"status": "not_read", "value": None, "episodes": len(ready),
                        "not_read": refused.err if refused else {"reason": "missing"},
                        "why": f"YouTube Analytics refused: {(refused.err.get('message') if refused else '') or 'no answer'}"}
            continue
        out[key] = {"status": "read", "value": round(statistics.median(got), 1), "episodes": len(got),
                    "next_qualifies": nxt.isoformat() if nxt else None}
    out["_refused"] = refused                    # stripped by read(); lets it see a refusal here
    return out


def read(token: str, now: _dt.datetime, c: dict, old: dict | None = None,
         kits: dict[str, dict] | None = None) -> dict:
    """THREE INDEPENDENT READS (rebuilt 30 Nov 2026). A refusal on one never
    blanks what another answered, and the result is always a full report:
      channel   Data API /channels: subscribers, total views, per 1,000 views;
      year      Analytics: watch hours over 365 days;
      lanes     Analytics: per-lane numbers over the last 28 days;
      medians   Analytics: first-14/28-day views per long episode.
    A section not read keeps its last numbers (the weekly mix keeps the last
    numbers read), stamped `as_of` the night they were read, with Google's
    own words under `not_read[section]`. Never raises Refused."""
    old = old or {}
    kits = kits if kits is not None else {}
    at = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    lanes = lane_videos(now, c)
    ids = [v for vids in lanes.values() for v, _ in vids]
    end = now.strftime("%Y-%m-%d")
    firsts = [t for vids in lanes.values() for _, t in vids]
    out: dict = {"first_upload_at": min(firsts).strftime("%Y-%m-%dT%H:%M:%SZ") if firsts else old.get("first_upload_at"),
                 "at": at}
    as_of: dict = {}
    not_read: dict = {}
    analytics_refused: Refused | None = None

    try:
        stats = (_get(f"{DATA}/channels", token, part="statistics", mine="true").get("items") or [{}])[0].get("statistics", {})
        subs = int(stats["subscriberCount"]) if "subscriberCount" in stats else None
        views = int(stats["viewCount"]) if "viewCount" in stats else None
        out.update({"views": views, "subscribers": subs,
                    "subs_per_1000_views": round(subs / views * 1000, 2) if subs is not None and views else None})
        as_of["channel"] = at
    except Refused as r:
        not_read["channel"] = r.record(now)
        out.update({k: old.get(k) for k in ("views", "subscribers", "subs_per_1000_views")})
        as_of["channel"] = _as_of(old, "channel")

    try:
        year = _rows(_get(ANALYTICS, token, ids="channel==MINE",
                          startDate=(now - _dt.timedelta(days=365)).strftime("%Y-%m-%d"), endDate=end,
                          metrics="views,estimatedMinutesWatched"))
        out["watch_hours_365d"] = round(float(year[0].get("estimatedMinutesWatched") or 0) / 60, 1) if year else 0.0
        as_of["year"] = at
    except Refused as r:
        analytics_refused = r
        not_read["year"] = r.record(now)
        out["watch_hours_365d"] = old.get("watch_hours_365d")
        as_of["year"] = _as_of(old, "year")

    try:
        if analytics_refused is not None:
            raise analytics_refused                 # the same API, the same answer: asked once a night
        per_video: dict[str, dict] = {}
        for i in range(0, len(ids), 50):
            d = _get(ANALYTICS, token, ids="channel==MINE", startDate=(now - _dt.timedelta(days=WINDOW)).strftime("%Y-%m-%d"),
                     endDate=end, metrics="views,estimatedMinutesWatched,subscribersGained",
                     dimensions="video", filters="video==" + ",".join(ids[i:i + 50]))
            per_video.update({r["video"]: r for r in _rows(d)})
        out["lanes"] = summarise(per_video, lanes, now)
        as_of["lanes"] = at
    except Refused as r:
        analytics_refused = analytics_refused or r
        not_read["lanes"] = r.record(now)
        out["lanes"] = old.get("lanes") or summarise({}, {ln: [] for ln in LANES}, now)
        as_of["lanes"] = _as_of(old, "lanes")

    cache = {v: dict(w) for v, w in (old.get("first_views") or {}).items()}
    med = medians(token, now, kits, cache, analytics_refused)
    r = med.pop("_refused")
    if r is not None and analytics_refused is None:
        analytics_refused = r
    if any(m["status"] == "not_read" for m in med.values()):
        not_read["medians"] = analytics_refused.record(now) if analytics_refused else {"reason": "missing"}
    out["first_views"] = cache
    out["medians"] = med
    for days in MEDIAN_WINDOWS:
        out[f"median_views_first_{days}_days_long"] = med[str(days)]["value"]
    as_of["medians"] = at
    out["as_of"] = as_of
    out["not_read"] = not_read
    out["last_full_read_at"] = at if not not_read else old.get("last_full_read_at") or (
        old.get("at") if "as_of" not in old else None)
    return out


def decide(nums: dict, c: dict, now: _dt.datetime) -> str:
    """The Monday re-weighting, once per week (weeks start Monday, Central):
    written into nums["reweight"] at the first read on or after Monday, from
    week 3 after the first public upload. Returns the line that says what
    happened; a week with no measured lane is decided at the next read."""
    today = now.astimezone(CT).date()
    week = f"{today.isocalendar().year}-W{today.isocalendar().week:02d}"
    start = WL.reweight_from(nums, c)
    if start is None or today < start:
        return ("re-weighting: not yet - the planned mix stands until "
                + (f"{start:%a %d %b %Y} (14 days of numbers)" if start else "14 days after the first public upload"))
    if (nums.get("reweight") or {}).get("week") == week:
        return f"re-weighting: week {week} already decided on {nums['reweight']['decided_on']}"
    if (nums.get("not_read") or {}).get("lanes"):
        return (f"re-weighting: week {week} NOT decided - the lane numbers were not read tonight "
                f"(last read {(nums.get('as_of') or {}).get('lanes') or 'never'}); a week is never "
                f"decided on carried numbers, and the next read tries again")
    base = WL.base_mix(c, nums)
    got = WL.reweight(base, nums.get("lanes") or {}, c)
    if got is None:
        return f"re-weighting: week {week} NOT decided - no lane has a measured video yet; the next read tries again"
    mix, why = got
    nums["reweight"] = {"week": week, "decided_on": today.isoformat(), "base": base, "mix": mix, "why": why}
    return f"re-weighting: week {week} decided - {why}: " + ", ".join(f"{k} {v}" for k, v in mix.items() if v)


def click_rates(api, state: dict) -> dict[str, dict]:
    """video id -> {impressions, ctr_pct} over every day YouTube has reported
    (the Reporting API's channel_reach_basic_a1; its job is created on the
    first run and the first reports arrive up to 48 hours later). `state`
    caches each report's per-video sums so no report is downloaded twice."""
    import csv                                              # noqa: PLC0415
    import io                                               # noqa: PLC0415
    import reach as RE                                      # noqa: PLC0415
    jobs = [j for j in api.jobs() if j.get("reportTypeId") == RE.REPORT_TYPE]
    job = jobs[0] if jobs else api.create()
    state["job_id"] = job["id"]
    cache = state.setdefault("reports", {})
    for r in sorted(api.reports(job["id"]), key=lambda r: (r["createTime"], r["id"])):
        if r["id"] in cache:
            continue
        per: dict[str, list] = {}
        for row in csv.DictReader(io.StringIO(api.download(r["downloadUrl"]))):
            n, pct = int(row["video_thumbnail_impressions"]), float(row["video_thumbnail_impressions_ctr"])
            agg = per.setdefault(row["video_id"], [0, 0.0])
            agg[0] += n
            agg[1] += n * pct
        cache[r["id"]] = {"start": r["startTime"], "end": r["endTime"], "created": r["createTime"], "videos": per}
    latest: dict[tuple, tuple] = {}        # a reissued report replaces its interval
    for rid, r in cache.items():
        key = (r["start"], r["end"])
        if key not in latest or (r["created"], rid) > latest[key][0]:
            latest[key] = ((r["created"], rid), r)
    out: dict[str, list] = {}
    for _, r in latest.values():
        for vid, (n, w) in r["videos"].items():
            agg = out.setdefault(vid, [0, 0.0])
            agg[0] += n
            agg[1] += w
    return {vid: {"impressions": n, "ctr_pct": round(w / n, 2)} for vid, (n, w) in out.items() if n}


def click_notices(nums: dict, rates: dict[str, dict], kits: dict[str, dict], c: dict,
                  now: _dt.datetime) -> list[str]:
    """One line per video, once ever: public `after_hours`+, at least
    `min_impressions`, click rate under `floor_pct`. A video with no reported
    impressions is not judged (never read as 0%)."""
    cr = c["click_rate"]
    told = nums.setdefault("click_rate", {}).setdefault("noticed", {})
    lines = []
    for slug, k in sorted(kits.items()):
        when, vid = _public(k, now), k.get("video_id")
        r = rates.get(vid)
        if (not when or vid in told or r is None or (now - when).total_seconds() < cr["after_hours"] * 3600
                or r["impressions"] < cr["min_impressions"] or r["ctr_pct"] >= cr["floor_pct"]):
            continue
        told[vid] = now.strftime("%Y-%m-%d")
        lines.append(f"Whisper Almanac: \"{k.get('title')}\" has a {r['ctr_pct']:.1f}% click rate after "
                     f"{(now - when).days} days ({r['impressions']} impressions; the bar is "
                     f"{cr['floor_pct']}%). Swap the thumbnail in YouTube Studio's Test & Compare.")
    return lines


# THE PAINT TRIAL (her ruling 16 Nov 2026, config `paint`): new manifesting
# videos are painted for judge_after_days from the first paint video going
# public, then judged once on the channel's own numbers. Footage comes back
# only if paint clearly underperforms (under worse_than x footage on BOTH
# average % viewed and average view duration); otherwise paint stays. The
# verdict is read by loop/whisper_lane.picture_for for every later render.
def _group(ids: list[str], lengths: dict[str, float], token: str, start: str, end: str, get) -> dict:
    """View-weighted average % viewed, average view duration (s) and the share
    still watching at 5 minutes, over these videos."""
    if not ids:
        return {}
    rows = _rows(get(ANALYTICS, token, ids="channel==MINE", startDate=start, endDate=end,
                     metrics="views,averageViewPercentage,averageViewDuration",
                     dimensions="video", filters="video==" + ",".join(ids)))
    views = sum(float(r.get("views") or 0) for r in rows)
    if not views:
        return {"videos": len(ids), "views": 0}
    w = lambda key: sum(float(r.get(key) or 0) * float(r.get("views") or 0) for r in rows) / views  # noqa: E731
    at5, wsum = 0.0, 0.0
    for r in rows:
        vid, n = r["video"], float(r.get("views") or 0)
        ln = lengths.get(vid) or 0
        if not n or ln <= 300:
            continue
        curve = _rows(get(ANALYTICS, token, ids="channel==MINE", startDate=start, endDate=end,
                          metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio",
                          filters=f"video=={vid}"))
        if curve:
            pt = min(curve, key=lambda x: abs(float(x["elapsedVideoTimeRatio"]) - 300 / ln))
            at5 += float(pt["audienceWatchRatio"]) * n
            wsum += n
    return {"videos": len(ids), "views": int(views), "avg_pct_viewed": round(w("averageViewPercentage"), 1),
            "avg_view_s": round(w("averageViewDuration"), 1),
            "still_watching_5min": round(at5 / wsum, 3) if wsum else None}


def paint_verdict(token: str, now: _dt.datetime, c: dict, kits: dict, old: dict | None, get=None) -> dict | None:
    """The paint trial's record: started, still running, or judged once."""
    get = get or _get
    pc = c.get("paint") or {}
    if old and old.get("verdict"):
        return old                         # judged once; never re-judged
    lanes = set(pc.get("lanes") or [])
    paint, foot, lengths = [], [], {}
    for k in kits.values():
        when = _public(k, now)
        if not when or k.get("lane") not in lanes:
            continue
        lengths[k["video_id"]] = float(k.get("length_s") or 0)
        (paint if k.get("picture") == "paint" else foot).append((k["video_id"], when))
    if not paint:
        return old
    start = min(t for _, t in paint)
    rec = {"start": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "paint_videos": len(paint), "verdict": None}
    if now - start < _dt.timedelta(days=int(pc.get("judge_after_days", 30))):
        return rec
    a, e = "2026-11-01", now.strftime("%Y-%m-%d")
    pn = _group([v for v, _ in paint], lengths, token, a, e, get)
    fn = _group([v for v, _ in foot], lengths, token, a, e, get)
    k = float(pc.get("worse_than", 0.8))
    worse = bool(fn.get("views") and pn.get("views")
                 and pn["avg_pct_viewed"] < k * fn["avg_pct_viewed"]
                 and pn["avg_view_s"] < k * fn["avg_view_s"])
    rec.update({"verdict": "footage" if worse else "paint", "judged_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "paint": pn, "footage": fn})
    return rec


def paint_line(rec: dict) -> str:
    p, f = rec.get("paint") or {}, rec.get("footage") or {}
    fmt = lambda g: (f"{g.get('avg_pct_viewed', 'not read')}% viewed, {g.get('avg_view_s', 'not read')} s "  # noqa: E731
                     f"average, {g.get('still_watching_5min', 'not read')} still watching at 5 min "
                     f"({g.get('videos', 0)} videos, {g.get('views', 0)} views)")
    keep = ("paint stays for new manifesting videos" if rec["verdict"] == "paint"
            else "paint clearly underperformed: new manifesting videos go back to footage")
    return f"Whisper Almanac paint test, day 30: {keep}. Paint {fmt(p)}; footage {fmt(f)}."


def report_lines(nums: dict, c: dict, now: _dt.datetime | None = None) -> list[str]:
    now = now or _dt.datetime.now(_dt.timezone.utc)
    mix, why = WL.weekly_mix(c, nums)
    out = [f"read {nums.get('at') or 'never'}: {WL._or_unread(nums.get('subscribers'))} subscribers, "
           f"{WL._or_unread(nums.get('watch_hours_365d'))} watch hours in 365 days (YPP: 1,000 and 4,000)"]
    for ln in LANES:
        v = (nums.get("lanes") or {}).get(ln) or {}
        out.append(f"{ln:9} {v.get('videos_28d') or 0} videos · views {WL._or_unread(v.get('views_28d'))} · "
                   f"watch hours {WL._or_unread(v.get('watch_hours_28d'))} · subscribers "
                   f"{WL._or_unread(v.get('subscribers_28d'))} · "
                   f"{'no public video yet' if not v.get('videos_28d') else 'last 28 days'} · {mix.get(ln, 0)} a week")
    cr = nums.get("click_rate") or {}
    out.append("click rate: " + (f"not read ({cr['not_read']})" if cr.get("not_read") else
                                 f"{len(cr.get('videos') or {})} video(s) with reported impressions, "
                                 f"{len(cr.get('noticed') or {})} told to swap a thumbnail so far"))
    return out + [f"mix: {w}" for w in why]


def _refusal_line(err: dict) -> str:
    return (f"{err.get('api', 'YouTube')} API HTTP {err.get('http')}"
            + (f" {err.get('reason')}" if err.get("reason") else "")
            + (f": {str(err.get('message')).rstrip('.')}" if err.get("message") else ""))[:300]


def run(now: _dt.datetime | None = None, token: str | None = None, reach=None, notify=None) -> int:
    import common as C                                      # noqa: PLC0415
    import whisper_upload as U                              # noqa: PLC0415
    notify = notify or U.morning_line
    c = WL.cfg()
    now = now or _dt.datetime.now(_dt.timezone.utc)
    with C.Stage(STAGE, zero_work_hint="the channel's numbers were not read") as st:
        if token is None:
            creds = U.credentials(c)
            if creds is None:
                st.named_stop("WHISPER_ANALYTICS_NOT_READ",
                              "no usable @whisperalmanac grant"
                              + (" (LOOP_DRY_RUN refuses it)" if U.dry_run() else "")
                              + "; the lane numbers stay as last read",
                              unblock="Nothing to do under LOOP_DRY_RUN; on the Mac a missing grant is "
                                      "WHISPER_YT_TOKEN_INVALID at the upload step, which names the sign-in.")
            try:
                token = U.YouTube(creds).token
            except Exception as e:                          # noqa: BLE001
                st.named_stop("WHISPER_ANALYTICS_NOT_READ", f"Google refused the sign-in: {str(e)[:160]}",
                              unblock="A refused sign-in that lasts is WHISPER_YT_TOKEN_INVALID at the upload "
                                      "step; a passing one clears this the next night.")
        old = WL.channel_numbers()
        kits = U.kits()
        got = read(token, now, c, old, kits)
        new = {"_why": old.get("_why", ""),
               **{k: old.get(k) for k in old if k in ("reweight", "click_rate", "paint_trial")},
               **got}
        read_now = [s for s, when in got["as_of"].items() if when == got["at"] and s not in got["not_read"]]
        if read_now:
            st.work(f"read the channel ({', '.join(sorted(read_now))}): "
                    f"{sum((v.get('videos_28d') or 0) for v in (got['lanes'] or {}).values())} public videos")
        for sec, err in got["not_read"].items():
            st.note(f"{sec} not read: {_refusal_line(err)} (kept as of {got['as_of'].get(sec) or 'never'})")
        st.note(decide(new, c, now))
        # the 48-hour click-rate check: never fails the read above
        cr = new.setdefault("click_rate", {})
        told = 0
        try:
            import reach as RE                              # noqa: PLC0415
            rates = click_rates(reach or RE.Reporting(token), cr)
            cr["videos"], cr["at"] = rates, got["at"]
            cr.pop("not_read", None)
            cr.pop("refusal", None)
            for line in click_notices(new, rates, kits, c, now):
                told += 1
                st.work(f"click rate under the bar: {notify(line)} - {line}")
        except Exception as e:                              # noqa: BLE001
            cr["not_read"] = f"{type(e).__name__}: {str(e)[:140]}"
            if isinstance(e, urllib.error.HTTPError):
                cr["refusal"] = {"api": "reporting", **C.google_api_error(e)}
            else:
                cr.pop("refusal", None)
        try:                               # the paint trial: never fails the read above
            pt = paint_verdict(token, now, c, kits, new.get("paint_trial"))
            if pt and pt.get("verdict") and not (new.get("paint_trial") or {}).get("verdict"):
                st.work(f"paint trial judged: {notify(paint_line(pt))} - {paint_line(pt)}")
            if pt:
                new["paint_trial"] = pt
        except Exception as e:                              # noqa: BLE001
            st.note(f"paint trial not read tonight: {type(e).__name__}: {str(e)[:140]}")
        # THE REPORT IS WRITTEN EVERY NIGHT: a fresh `at`, every number a value
        # or a named reason. A report that is never written cannot be told
        # apart from a stale one (15 Nov - 30 Nov 2026).
        WL.CHANNEL_STATE.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n")
        for ln in report_lines(new, c, now):
            print(f"  {ln}")
        refusals = dict(got["not_read"])
        if cr.get("refusal"):
            refusals["click_rate"] = cr["refusal"]
        kinds = {sec: classify(err) for sec, err in refusals.items()}
        red = [s for s, k in kinds.items() if k == "red"]
        granted = [s for s, k in kinds.items() if k == "not_granted"]
        detail = {"refusals": refusals, "kept_as_of": got["as_of"], "written": str(WL.CHANNEL_STATE.name)}
        if red:
            st.named_stop("WHISPER_ANALYTICS_REFUSED",
                          f"YouTube refused the Almanac's numbers for a reason this lane does not know "
                          f"({'; '.join(f'{s}: {_refusal_line(refusals[s])}' for s in red)}). The report was "
                          f"written with every other number fresh and these kept as last read.",
                          detail=detail,
                          unblock="Read Google's reason in loop/state/whisper_channel.json `not_read` and add it to "
                                  "loop/whisper_scorecard.py classify() (NOT_GRANTED_REASONS or TRANSIENT_REASONS), "
                                  "or fix the request it names.")
        if granted:
            seen, lines = set(), []
            for sec in granted:
                ln = _refusal_line(refusals[sec])
                if ln not in seen:
                    seen.add(ln)
                    lines.append(ln)
            st.named_stop("WHISPER_ANALYTICS_ACCOUNT_NOT_GRANTED",
                          f"Google will not give @whisperalmanac's numbers to this sign-in: "
                          f"{'; '.join(lines)}. Fresh tonight: "
                          f"{', '.join(sorted(read_now)) or 'nothing'}; kept as last read: "
                          f"{', '.join(sorted(got['not_read'])) or 'none'}.",
                          detail=detail, unblock=what_clears([refusals[s] for s in granted]))
        if refusals:
            parts = "; ".join(f"{s}: {_refusal_line(e)}" for s, e in refusals.items())
            st.named_stop("WHISPER_ANALYTICS_NOT_READ",
                          f"YouTube did not answer for part of the Almanac's numbers tonight ({parts}); the "
                          f"report was written with what did answer and the rest kept as last read",
                          detail=detail,
                          unblock="Nothing to do: quota, a rate limit, a server error or a timeout; the next "
                                  "nightly batch reads them.")
        if cr.get("not_read"):
            st.named_stop("WHISPER_ANALYTICS_NOT_READ",
                          f"the lane numbers were read and written, but the click rates were not "
                          f"({cr['not_read']}); no video was judged on a missing number",
                          unblock="Nothing to do: the next nightly batch reads them.")
    print(f"OUTPUT whisper scorecard written: {len(cr.get('videos') or {})} video(s) with a click rate read, "
          f"{told} told to swap a thumbnail tonight")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["run"]:
        return run()
    if argv[:1] == ["report"]:
        for ln in report_lines(WL.channel_numbers(), WL.cfg()):
            print(ln)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
