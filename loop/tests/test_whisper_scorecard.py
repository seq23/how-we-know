"""The nightly scorecard reads the channel's subscriber and view totals from the
Data API's channels resource. 10-11 Nov 2026: it called the bare /youtube/v3 base
(HTTP 404 every night, WHISPER_ANALYTICS_NOT_READ), so no number was ever read."""
import datetime as dt
import sys
from pathlib import Path

LOOP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LOOP))
import whisper_scorecard as S  # noqa: E402

calls = []


def fake_get(url, token, **q):
    calls.append(url)
    if url.startswith(S.ANALYTICS):
        return {"columnHeaders": [], "rows": []}
    if url != f"{S.DATA}/channels":
        raise AssertionError(f"404: {url}")
    return {"items": [{"statistics": {"subscriberCount": "12", "viewCount": "3400"}}]}


S._get = fake_get
S.lane_videos = lambda now, c: {}
out = S.read("t", dt.datetime(2026, 11, 11, tzinfo=dt.timezone.utc), {})
fails = []
if f"{S.DATA}/channels" not in calls:
    fails.append(f"the Data API call is not to /channels: {calls}")
if out.get("subscribers") != 12 or out.get("views") != 3400:
    fails.append(f"totals not read: {out}")

# -- the weekly Monday re-weighting is decided once a week, from week 3 ------
import whisper_lane as WL  # noqa: E402
C = WL.cfg()
UTC = dt.timezone.utc
lanes = {"psalm": {"videos_28d": 2, "watch_hours_per_video": 8.0},
         "neville": {"videos_28d": 3, "watch_hours_per_video": 3.0}}
nums = {"first_upload_at": "2026-11-14T02:00:00Z", "lanes": lanes}
S.decide(nums, C, dt.datetime(2026, 11, 24, 5, 0, tzinfo=UTC))            # Mon 23 Nov 23:00 CT: day 10
if "reweight" in nums:
    fails.append(f"re-weighted before 14 days of numbers: {nums['reweight']}")
S.decide(nums, C, dt.datetime(2026, 12, 1, 5, 0, tzinfo=UTC))             # Mon 30 Nov 23:00 CT
rw = nums.get("reweight") or {}
if rw.get("week") != "2026-W49" or rw.get("mix", {}).get("psalm") != 2 or sum(rw.get("mix", {}).values()) != 5:
    fails.append(f"Monday of week 3 did not give psalm (most watch hours per video) the spare night: {rw}")
nums["lanes"] = {"neville": {"videos_28d": 3, "watch_hours_per_video": 99.0}}
S.decide(nums, C, dt.datetime(2026, 12, 3, 5, 0, tzinfo=UTC))             # Wed of the same week
if (nums.get("reweight") or {}).get("mix", {}).get("psalm") != 2:
    fails.append(f"the week's mix was decided twice: {nums.get('reweight')}")
S.decide(nums, C, dt.datetime(2026, 12, 8, 5, 0, tzinfo=UTC))             # the next Monday
if (nums.get("reweight") or {}).get("week") != "2026-W50" or nums["reweight"]["mix"].get("neville") != 2:
    fails.append(f"the next Monday did not decide again: {nums.get('reweight')}")
empty = {"first_upload_at": "2026-11-14T02:00:00Z", "lanes": {}}
line = S.decide(empty, C, dt.datetime(2026, 12, 1, 5, 0, tzinfo=UTC))
if "reweight" in empty or "NOT decided" not in line:
    fails.append(f"a Monday with no measured lane was decided, or said nothing: {line}")

# -- the 48-hour click-rate check: one line, once, never on a missing number --
CSV = ("date,video_id,video_thumbnail_impressions,video_thumbnail_impressions_ctr\n"
       "20261114,low,300,2.0\n20261115,low,100,4.0\n20261114,fine,500,6.5\n20261114,few,40,1.0\n20261114,new,400,1.0\n")


class FakeReach:
    created = downloads = 0

    def jobs(self):
        return [{"id": "j1", "reportTypeId": "channel_reach_basic_a1"}] if self.created else []

    def create(self):
        self.created += 1
        return {"id": "j1", "reportTypeId": "channel_reach_basic_a1"}

    def reports(self, job):
        return [{"id": "r1", "createTime": "2026-11-16T00:00:00Z", "startTime": "a", "endTime": "b", "downloadUrl": "u"}]

    def download(self, url):
        self.downloads += 1
        return CSV


api, state = FakeReach(), {}
rates = S.click_rates(api, state)
S.click_rates(api, state)
if api.created != 1 or api.downloads != 1:
    fails.append(f"the reach job was made {api.created} times and its report downloaded {api.downloads} times")
if rates.get("low") != {"impressions": 400, "ctr_pct": 2.5}:
    fails.append(f"the click rate is not impressions-weighted over the days reported: {rates.get('low')}")
now = dt.datetime(2026, 11, 17, 5, 0, tzinfo=UTC)
kit = lambda vid, at="2026-11-14T02:00:00Z": {"video_id": vid, "scheduled_publish_at": at, "title": vid}  # noqa: E731
kits = {"a": kit("low"), "b": kit("fine"), "c": kit("few"), "d": kit("new", "2026-11-16T02:00:00Z"),
        "e": kit("unreported")}
nums = {}
lines = S.click_notices(nums, rates, kits, C, now)
if len(lines) != 1 or '"low"' not in lines[0] or "2.5%" not in lines[0] or "Test & Compare" not in lines[0]:
    fails.append(f"only the 48h+ video under 4% on 100+ impressions should get the line: {lines}")
later = S.click_notices(nums, rates, kits, C, now + dt.timedelta(days=1))
if len(later) != 1 or '"new"' not in later[0]:
    fails.append(f"a day later only the video that just passed 48 hours is told, never the same one twice: {later}")
if S.click_notices({}, {}, kits, C, now) != []:
    fails.append("a video with no reported impressions was judged")

# -- 30 Nov 2026: three independent reads, Google's own reason, a report every night --
# Fourteen nights of "HTTP Error 403: Forbidden" (17-30 Nov) wrote nothing, said
# "Nothing to do", and the median-views row was never computed by anything.
import io  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import tempfile  # noqa: E402
import urllib.error  # noqa: E402
import common as CM  # noqa: E402
import whisper_upload as U  # noqa: E402


def http_error(code, body):
    raw = json.dumps(body).encode() if isinstance(body, dict) else body
    return urllib.error.HTTPError("https://x.googleapis.com", code, "Forbidden", {}, io.BytesIO(raw))


ACT = "https://console.developers.google.com/apis/api/youtubeanalytics.googleapis.com/overview?project=123"
NOT_ENABLED = {"error": {"code": 403, "status": "PERMISSION_DENIED",
                         "message": "YouTube Analytics API has not been used in project 123 before or it is disabled.",
                         "errors": [{"reason": "accessNotConfigured", "domain": "usageLimits"}],
                         "details": [{"@type": "type.googleapis.com/google.rpc.ErrorInfo", "reason": "SERVICE_DISABLED",
                                      "metadata": {"activationUrl": ACT}}]}}
NO_SCOPE = {"error": {"code": 403, "message": "Request had insufficient authentication scopes.",
                      "errors": [{"reason": "insufficientPermissions"}],
                      "details": [{"@type": "type.googleapis.com/google.rpc.ErrorInfo",
                                   "reason": "ACCESS_TOKEN_SCOPE_INSUFFICIENT"}]}}
QUOTA = {"error": {"code": 403, "message": "The request cannot be completed because you have exceeded your quota.",
                   "errors": [{"reason": "quotaExceeded"}]}}
UNKNOWN = {"error": {"code": 403, "message": "Forbidden", "errors": [{"reason": "forbidden"}]}}

e = CM.google_api_error(http_error(403, NOT_ENABLED))
if (e["http"], e["reason"], e["activation_url"]) != (403, "accessNotConfigured", ACT) or "SERVICE_DISABLED" not in e["reasons"]:
    fails.append(f"google_api_error did not read Google's structured fields: {e}")
if CM.google_api_error(http_error(502, b"<html>bad gateway</html>"))["http"] != 502:
    fails.append("a non-JSON error body lost its status")
# the reason is read from the structure, never the prose: a quota message that
# says "disabled" stays transient; a bare message naming "quota" with an unknown reason is red
tricky = {"error": {"message": "this API is disabled for quota reasons", "errors": [{"reason": "quotaExceeded"}]}}
if S.classify(CM.google_api_error(http_error(403, tricky))) != "transient":
    fails.append("classify read the prose instead of the reason field")
if S.classify(CM.google_api_error(http_error(403, {"error": {"message": "quota", "errors": [{"reason": "forbidden"}]}}))) != "red":
    fails.append("an unknown 403 whose sentence says 'quota' was not red")


def analytics_refuses(err):
    def get(url, token, **q):
        if url.startswith(S.ANALYTICS):
            raise err() if callable(err) else err
        return {"items": [{"statistics": {"subscriberCount": "7", "viewCount": "1400"}}]}
    return get


def refusal(code, body, api="analytics"):
    return lambda: S.Refused(api, CM.google_api_error(http_error(code, body)))


OLD = {"_why": "w", "at": "2026-11-15T09:47:54Z", "views": 4, "subscribers": 1, "watch_hours_365d": 2.5,
       "lanes": {"ocean": {"videos_28d": 1, "views_28d": 9, "watch_hours_28d": 1.0, "subscribers_28d": 0,
                           "watch_hours_per_video": 1.0, "first_public": "2026-11-14"}},
       "click_rate": {"noticed": {}}}


def run_once(get, now, kits=None, old=OLD, reach=None):
    tmp = Path(tempfile.mkdtemp())
    state = tmp / "whisper_channel.json"
    state.write_text(json.dumps(old))
    saved = (S._get, WL.CHANNEL_STATE, U.kits, os.environ.get("LOOP_STOPS_DIR"))
    S._get, WL.CHANNEL_STATE, U.kits = get, state, (lambda: kits or {})
    os.environ["LOOP_STOPS_DIR"] = str(tmp / "stops")
    try:
        code = S.run(now=now, token="t", reach=reach or FakeReach(), notify=lambda line: "noted")
    except SystemExit as x:
        code = x.code
    finally:
        S._get, WL.CHANNEL_STATE, U.kits = saved[:3]
        os.environ.pop("LOOP_STOPS_DIR") if saved[3] is None else os.environ.__setitem__("LOOP_STOPS_DIR", saved[3])
    stops = list((tmp / "stops").glob("*-whisper-scorecard.json"))
    return code, json.loads(state.read_text()), (json.loads(stops[0].read_text()) if stops else None)


NOW = dt.datetime(2026, 11, 30, 11, 0, tzinfo=UTC)
os.environ["LOOP_DRY_RUN"] = "1"
# (a) + (d) the API switched off: green owner_action, Google's URL, the report written fresh
code, rep, stop = run_once(analytics_refuses(refusal(403, NOT_ENABLED)), NOW)
if code != 0 or not stop or stop["code"] != "WHISPER_ANALYTICS_ACCOUNT_NOT_GRANTED" or stop["disposition"] != "owner_action":
    fails.append(f"an Analytics API that is switched off is not a green owner_action stop: {code} {stop and stop['code']}")
elif ACT not in stop["unblock"] or "not been used" not in stop["message"]:
    fails.append(f"the stop does not carry Google's sentence and activation URL: {stop['message']} / {stop['unblock']}")
if rep.get("at") != "2026-11-30T11:00:00Z" or rep.get("subscribers") != 7 or rep.get("views") != 1400 \
        or rep.get("subs_per_1000_views") != 5.0:
    fails.append(f"the report was not written fresh with the Data API's totals while Analytics refused: {rep.get('at')} {rep.get('subscribers')}")
if rep.get("lanes", {}).get("ocean", {}).get("views_28d") != 9 or rep.get("watch_hours_365d") != 2.5 \
        or (rep.get("as_of") or {}).get("lanes") != "2026-11-15T09:47:54Z" \
        or (rep.get("not_read") or {}).get("lanes", {}).get("reason") != "accessNotConfigured":
    fails.append(f"Analytics numbers were not kept as last read with their date and Google's reason: {rep.get('as_of')} {rep.get('not_read')}")
if rep.get("last_full_read_at") != "2026-11-15T09:47:54Z":
    fails.append(f"last_full_read_at lost the last complete read: {rep.get('last_full_read_at')}")
# (b) the sign-in lacks the analytics permission: the same code, the sign-in step
code, rep, stop = run_once(analytics_refuses(refusal(403, NO_SCOPE)), NOW)
if not stop or stop["code"] != "WHISPER_ANALYTICS_ACCOUNT_NOT_GRANTED" or "whisper_youtube_auth.py" not in stop["unblock"]:
    fails.append(f"a missing analytics permission did not name the sign-in: {stop and (stop['code'], stop['unblock'])}")
# (c) quota, a 503 and a timeout: retried the next night, self-resolving
for label, err in (("quota", refusal(403, QUOTA)), ("503", refusal(503, b"unavailable")),
                   ("timeout", lambda: S.Refused("analytics", {"http": None, "reason": "network",
                                                               "reasons": ["network"], "message": "timed out"}))):
    code, rep, stop = run_once(analytics_refuses(err), NOW)
    if code != 0 or not stop or stop["code"] != "WHISPER_ANALYTICS_NOT_READ" or stop["disposition"] != "self_resolving":
        fails.append(f"a {label} refusal is not the self-resolving WHISPER_ANALYTICS_NOT_READ: {stop and stop['code']}")
# (f) an unknown 403 goes red, with the report still written
code, rep, stop = run_once(analytics_refuses(refusal(403, UNKNOWN)), NOW)
if code == 0 or not stop or stop["code"] != "WHISPER_ANALYTICS_REFUSED" or rep.get("at") != "2026-11-30T11:00:00Z":
    fails.append(f"an unclassified 403 was not red (or wrote nothing): {code} {stop and stop['code']}")
# the click-rate path is classified the same way (a Reporting API switched off)


class RefusingReach(FakeReach):
    def jobs(self):
        raise http_error(403, NOT_ENABLED)


code, rep, stop = run_once(fake_get, NOW, reach=RefusingReach())
if not stop or stop["code"] != "WHISPER_ANALYTICS_ACCOUNT_NOT_GRANTED":
    fails.append(f"a switched-off Reporting API (click rates) was not classified: {stop and stop['code']}")
# 30 Nov 2026, read live: BOTH APIs were off, and the Reporting API's body has
# no v1 `errors` list - only the v2 ErrorInfo. Both Enable links must be named.
REP_URL = "https://console.developers.google.com/apis/api/youtubereporting.googleapis.com/overview?project=123"
REPORTING_OFF = {"error": {"code": 403, "status": "PERMISSION_DENIED",
                           "message": "YouTube Reporting API has not been used in project 123 before or it is disabled.",
                           "details": [{"@type": "type.googleapis.com/google.rpc.ErrorInfo", "reason": "SERVICE_DISABLED",
                                        "metadata": {"activationUrl": REP_URL}}]}}


class ReportingOff(FakeReach):
    def jobs(self):
        raise http_error(403, REPORTING_OFF)


code, rep, stop = run_once(analytics_refuses(refusal(403, NOT_ENABLED)), NOW, reach=ReportingOff())
if not stop or stop["code"] != "WHISPER_ANALYTICS_ACCOUNT_NOT_GRANTED" or ACT not in stop["unblock"] or REP_URL not in stop["unblock"]:
    fails.append(f"with two APIs off, both Enable links must be named: {stop and stop['unblock']}")
# everything answers: no stop, a full read
code, rep, stop = run_once(fake_get, NOW)
if code != 0 or stop is not None or rep.get("last_full_read_at") != "2026-11-30T11:00:00Z" or rep.get("not_read"):
    fails.append(f"a full read stopped or was not marked complete: {stop and stop['code']} {rep.get('not_read')}")
# the Monday re-weighting is never decided on carried lane numbers
held = {"first_upload_at": "2026-11-14T02:00:00Z", "lanes": lanes,
        "not_read": {"lanes": {"reason": "accessNotConfigured"}}, "as_of": {"lanes": "2026-11-15T09:47:54Z"}}
if "reweight" in held or "NOT decided" not in S.decide(held, C, dt.datetime(2026, 12, 1, 5, 0, tzinfo=UTC)) or "reweight" in held:
    fails.append("the week was re-weighted on lane numbers that were not read")

# (e) the medians: three outcomes, never conflated
L = 3000.0
eps = {"a": {"video_id": "A", "scheduled_publish_at": "2026-10-01T02:00:00Z", "length_s": L},
       "b": {"video_id": "B", "scheduled_publish_at": "2026-10-05T02:00:00Z", "length_s": L},
       "c": {"video_id": "Cc", "scheduled_publish_at": "2026-10-20T02:00:00Z", "length_s": L},
       "new": {"video_id": "N", "scheduled_publish_at": "2026-11-25T02:00:00Z", "length_s": L},
       "short": {"video_id": "SH", "scheduled_publish_at": "2026-10-01T02:00:00Z", "length_s": 40}}
VIEWS = {"A": 10, "B": 30, "Cc": 20, "N": 999, "SH": 5000}
asked = []


def window_get(url, token, **q):
    vid = q["filters"].split("==")[1]
    asked.append((vid, q["startDate"], q["endDate"]))
    return {"columnHeaders": [{"name": "video"}, {"name": "views"}], "rows": [[vid, VIEWS[vid]]]}


cache = {}
m = S.medians("t", NOW, eps, cache, None, window_get)
if m["14"].get("status") != "read" or m["14"].get("value") != 20 or m["14"].get("episodes") != 3:
    fails.append(f"the 14-day median is not the middle of the three finished long episodes (the new one and the Short excluded): {m['14']}")
if ("A", "2026-09-30", "2026-10-13") not in asked:
    fails.append(f"a first-14-days window is not the episode's own first 14 Pacific days: {asked[:3]}")
before = len(asked)
S.medians("t", NOW, eps, cache, S.Refused("analytics", {"reason": "accessNotConfigured"}), window_get)
if len(asked) != before:
    fails.append("a finished window was read twice")
one = S.medians("t", dt.datetime(2026, 10, 20, tzinfo=UTC), {"a": eps["a"], "new": eps["new"]}, {}, None, window_get)
if one["14"].get("status") != "read" or one["14"].get("value") != 10 or one["14"].get("episodes") != 1:
    fails.append(f"one finished episode should give its own views, episodes 1: {one['14']}")
if one["28"].get("status") != "not_enough_episodes_yet" or one["28"].get("next_qualifies") != "2026-10-30":
    fails.append(f"the 28-day row is neither read nor a dated not-yet: {one['28']}")
none = S.medians("t", NOW, {"new": eps["new"]}, {}, None, window_get)
if none["14"].get("status") != "not_enough_episodes_yet" or none["14"].get("value") is not None \
        or none["14"].get("next_qualifies") != "2026-12-10":
    fails.append(f"no finished episode must be a dated not-yet, never a number or a failure: {none['14']}")
refused = S.medians("t", NOW, eps, {}, S.Refused("analytics", {"reason": "accessNotConfigured", "message": "off"}), window_get)
if refused["14"].get("status") != "not_read" or refused["14"].get("value") is not None:
    fails.append(f"a refused Analytics read must be not_read with no number: {refused['14']}")
# the report carries them under the row's own keys


def windows_and_totals(url, token, **q):
    if q.get("metrics") == "views" and "," not in q.get("filters", ","):
        return window_get(url, token, **q)
    return fake_get(url, token, **q)


code, rep, stop = run_once(windows_and_totals, NOW, kits=eps)
if rep.get("median_views_first_14_days_long") != 20 or (rep.get("medians") or {}).get("14", {}).get("status") != "read":
    fails.append(f"the report does not carry median_views_first_14_days_long: {rep.get('median_views_first_14_days_long')} {rep.get('medians')}")

if fails:
    print("FAIL test_whisper_scorecard\n  " + "\n  ".join(fails))
    sys.exit(1)
print("ok test_whisper_scorecard: totals from /channels; Monday re-weighting once a week from week 3; "
      "one swap-the-thumbnail line per video under 4%; refusals classified from Google's reason field "
      "(not granted green, transient retried, unknown red); the report written every night; "
      "first-14/28-day medians read, not-read or not-yet")
