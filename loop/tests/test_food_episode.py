"""The first full food video: its contract, its hold in the upload lane, its plumbing.

Owner, 13 Oct 2026: the round-2 chocolate sample is approved ("MUCH better");
build the food lane out to publish "Bread, Steak, Chocolate: What's Inside?".
Her two notes the same day are part of the contract: LIMIT HUMAN HANDS (a
measured preference, noted above 15 %, failing above 30 %) and MESMERISING
(slow motion or composites >= 40 % of every segment, speed-ramped slow motion
for pours and drips, the richest clip first).

    .venv/bin/python loop/tests/test_food_episode.py
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "loop"))
sys.path.insert(0, str(ROOT / "visuals"))
sys.path.insert(0, str(ROOT / "voice"))
os.environ.setdefault("LOOP_DRY_RUN", "1")

FAILS: list[str] = []
N = 0
SLUG = "why-bread-rises-steak-browns-chocolate-snaps"


def check(cond, msg: str) -> None:
    global N
    N += 1
    print(("  ok  " if cond else "  ✗  ") + msg)
    if not cond:
        FAILS.append(msg)


import food  # noqa: E402
import food_episode as FE  # noqa: E402
from soft_limit import soft_max, soft_min  # noqa: E402
import food_motion as FM  # noqa: E402

# ------------------------------------------------------------ 1. the contract
fx = json.loads((ROOT / "loop" / "tests" / "fixtures" / "food_episode_spec.json").read_text())
check(FE.check_episode(fx) == [], f"the synthetic episode passes as built: {FE.check_episode(fx)[:3]}")
check(fx["piece_order"] == ["open", "chocolate", "bread", "steak"] + ["tail"],
      "segment order: chocolate first, then bread, then steak")
import validate as V  # noqa: E402
res = V.v55_food_episode().as_dict()
check(not res["failures"], f"V55 passes on the real repo: {res['failures']}")
check(res["examined"] >= 1, "V55 examined at least one food episode")
# hands: a preference with a note, a failure past 30 %
h20 = V._food_mark_hands(fx, 0.20)
check(not FE.check_episode(h20) and food.hands_notes({"shots": [x for p in h20["pieces"] for x in p["shots"]]}),
      "hands on 20 %: passes, with a note")
check(any("hands" in p for p in FE.check_episode(V._food_mark_hands(fx, 0.35))), "hands on 35 %: fails")
# spectacle per segment
seg = next(p for p in fx["pieces"] if p["piece"] == "chocolate")
check(seg["screen_time"]["spectacle_share"] >= food.SPECTACLE_SHARE_MIN,
      f"the chocolate segment is >= 40 % spectacle ({seg['screen_time']['spectacle_share']:.0%})")
flat = {"shots": [{**x, "treatment": "play", "composite": False} if x.get("treatment") in
                  ("slowmo", "wall", "kaleido") else x for x in seg["shots"]],
        "piece": "chocolate", "ai_assets": seg["ai_assets"], "clip_licences": seg["clip_licences"],
        "credits": seg["credits"], "captions": {"burned_in": True}, "altered_content": True}
check(any("spectacle" in p for p in food.check_spec(flat)), "a segment with no slow motion fails spectacle")
# the sample (one question, five composites) keeps its own approved contract
sample = json.loads((ROOT / "channel" / "specs" / "food-sample-chocolate.json").read_text())
check(food.check_spec(sample) == [], f"the approved round-2 sample still passes: {food.check_spec(sample)}")

# ------------------------------------------------- 2. slow motion, speed-ramped
pour = {"uses": ["pour", "liquid"], "sha256": "x"}
sear = {"uses": ["sear", "sizzle"], "sha256": "y"}
g = FM.graph(pour, 4.0, "slowmo", 12.0)
check(g["ramp"] and "if(lt(T," in g["vf"] and g["speed"] == FM.RAMP_TO,
      "a pour in slow motion is speed-ramped from real speed")
g2 = FM.graph(sear, 4.0, "slowmo", 12.0)
check(not g2["ramp"] and g2["speed"] == FM.SLOWMO, "a sear in slow motion is a steady 2x")
check(food.treatment_for({"uses": ["sizzle"]}, "body") == "slowmo"
      and food.treatment_for({"uses": ["flame"]}, "body") == "slowmo",
      "sizzles and flames default to slow motion in the body")

check(FM._span({"black": {"spans": [[0.0, 2.867]]}}, 9.17)[0] > 2.867,
      "a clip that opens on black is never used from its black (pixabay:71743 put a black frame in the cold open)")
check(FM._span({"black": {"spans": [[7.0, 9.17]]}}, 9.17)[1] < 7.0, "nor from the black it closes on")

# ------------------------------------------------------ 3. parse and pieces
paras = food.parse(ROOT / "scripts" / "food" / f"{SLUG}.md")
pcs = food.pieces(paras)
check(list(pcs) == ["open", "chocolate", "bread", "steak", "tail"], f"pieces in order: {list(pcs)}")
# THIS episode's segments, in its order (food.SEGMENTS also holds every kit
# food since 2026-10-25 - chili, coffee, honey are not pieces of this one)
segs = [s for s in pcs if s not in ("open", "tail")]
check(segs == ["chocolate", "bread", "steak"], f"the first episode's three segments: {segs}")
for s in segs:
    first = paras[pcs[s][0]]["text"]
    check(first.endswith("?") and paras[pcs[s][0]]["phase"] == "opening",
          f"{s} opens by saying its question, cut like an opening: {first!r}")
words = sum(len(p["text"].split()) for p in paras)
# Narrated length is our own text: it only warns (no-petty-tests; the 28-32 min
# window was superseded for food, DECISION-LOG). An empty episode still fails.
check(words > 0, f"{words} narrated words")
soft_min(words, 4300, "first food episode narrated words")
soft_max(words, 5400, "first food episode narrated words")
check(not any("[HUMAN]" in p["text"] for p in paras),
      "no [HUMAN] beat: food ships no producer POV until her food interview")
sp = food.parse(ROOT / "scripts" / "food" / "why-does-chocolate-melt-in-your-mouth-not-your-hand.md")
check(sum(1 for p in sp if p["phase"] == "opening") == 1,
      "a single-question script keeps the sample's cutting (no segment re-hook)")

# every line that points at the screen is bound to clips that exist (reviewed)
import re as _re  # noqa: E402
man = {r["subject"] for r in json.loads((ROOT / "channel" / "imagery" / "food_clips.json").read_text())["index"]}
pointing = [p for p in paras if p["segment"] in food.SEGMENTS and
            _re.search(r"on the screen|look at the|watch the|look closely", p["text"], _re.I)
            and not _re.search(r"scanners can watch", p["text"])]
unbound = [p["text"][:50] for p in pointing if not any(_re.search(pat, p["text"], _re.I)
                                                        for pat, _ in food.SCREEN_BIND)]
check(pointing and not unbound, f"every on-screen line has a clip binding ({len(pointing)}): unbound {unbound}")
missing = sorted({k for _, ks in food.SCREEN_BIND for k in ks} - man)
check(not missing, f"every bound clip is a manifest record: missing {missing}")

# ------------------------------------------------- 4. the queue and the lanes
import batch_queue as BQ  # noqa: E402
import domains as D  # noqa: E402
import backfill as BF  # noqa: E402
check(SLUG in [r["slug"] for r in BQ.food_entries()], "the episode is a queued food entry")
check(SLUG not in [r["slug"] for r in BQ.written_entries()],
      "the nightly batch never plans, narrates or renders it (not a written entry)")
check(SLUG not in [r["slug"] for r in BQ.unwritten_entries()],
      "the Monday lane never authors it (not an unwritten entry)")
check(D.domain_of_slug(SLUG) == "food-science", "domain_of_slug reads scripts/food/")
spec_kind = json.loads((ROOT / "channel" / "specs" / f"{SLUG}.json").read_text()).get("kind")
pending = [s for s, _, _ in BF.library_pending(assets=lambda s: (Path("r.mp4"), Path("t.jpg")))]
if spec_kind == "food-episode" and not FE.check_episode_files(ROOT / "channel" / "specs" / f"{SLUG}.json"):
    import ledger as LED  # noqa: E402
    uploaded = SLUG in {r["slug"] for r in LED.load().get("published") or []}
    if uploaded:
        # Once the lane has uploaded it, it must never be pending again (a
        # second upload of the same episode is the failure to guard).
        check(SLUG not in pending, "an uploaded food episode is no longer pending")
    else:
        check(SLUG in pending, "a passing food episode is pending for the upload lane")
else:
    check(SLUG not in pending, "a food episode without a passing spec is HELD by library_pending")
    try:
        BF.upload_one(None, "", SLUG, "q", Path("r.mp4"), Path("t.jpg"), None)
        check(False, "upload_one refused a failing food episode")
    except BF.FoodContractRefused as e:
        check("food contract" in str(e), f"upload_one refuses it by name: {str(e)[:90]}")

# ---------------------------------------------- 5. R2: a render over the cap
import r2  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    os.environ.pop("LOOP_DRY_RUN", None)
    try:
        b = r2.LocalBackend(d / "shelf")
        b.part_bytes = 1000
        f = d / "big.mp4"
        f.write_bytes(os.urandom(3500))
        b.put(f, "renders/x-final.mp4")
        parts = sorted(p.name for p in (d / "shelf" / "renders").iterdir() if ".part" in p.name)
        check(len(parts) == 4, f"a file over the cap is shelved as parts: {parts}")
        check(b.same_as(f, "renders/x-final.mp4")[0], "the sidecar names the whole file (size + sha256)")
        got = b.get("renders/x-final.mp4", d / "back.mp4")
        check(got.read_bytes() == f.read_bytes(), "get reassembles the parts byte for byte")
        (d / "shelf" / "renders" / parts[1]).write_bytes(b"tampered")
        try:
            b.get("renders/x-final.mp4", d / "bad.mp4")
            check(False, "a corrupt part is refused")
        except r2.R2Unavailable as e:
            check(e.code == "PARTS_CORRUPT" and not (d / "bad.mp4").exists(),
                  "a corrupt part is refused and nothing is left behind")
        b.delete("renders/x-final.mp4")
        check(not list((d / "shelf" / "renders").iterdir()), "delete removes every part and the sidecar")
        small = d / "small.mp4"
        small.write_bytes(b"x" * 500)
        b.put(small, "renders/y-final.mp4")
        check(not list((d / "shelf" / "renders").glob("y-final.mp4.part*")),
              "a file under the cap is one object, as before")
    finally:
        os.environ["LOOP_DRY_RUN"] = "1"

# the cloud lane's title gate reads the food script where it lives (it read
# scripts/<slug>.md and refused the first food episode: TITLE_REFUSED, 13 Oct)
import longform_title as LT  # noqa: E402
sp = D.script_of(SLUG)
title, why, _ = LT.title_for_upload(SLUG, sp.read_text(), None)
# ONE QUESTION PER VIDEO (owner, 2 Nov 2026): a compilation ships its strongest
# single question, not the series shape.
import titles as _T  # noqa: E402
check(bool(title) and not _T.one_question_problems(title),
      f"the title passes from scripts/food/ as one question: {title} {why}")
src_cu = (ROOT / "loop" / "cloud_upload.py").read_text()
gate = src_cu[src_cu.index("the TITLE gate"):src_cu.index("TITLE_REFUSED")]
check("script_of(" in gate, "the cloud lane's title gate resolves the script with domains.script_of")

# ------------------------------------- 6. packaging: credits, hashtags, stitch
import upload as UP  # noqa: E402
import discovery as DI  # noqa: E402
cred = UP.footage_credits(SLUG)
spec_now = json.loads((ROOT / "channel" / "specs" / f"{SLUG}.json").read_text())
if spec_now.get("kind") == "food-episode":
    check(all(w in cred for w in ("Mixkit", "Pixabay", "Wikimedia Commons", "AI-generated")),
          f"the description credits every footage source and the AI images: {cred[:80]!r}")
check(UP.footage_credits("02-how-deep-sea-creatures-survive-pressure") == "",
      "no food spec, no food credits block")
tags = DI.hashtags_for(SLUG, (ROOT / "scripts" / "food" / f"{SLUG}.md").read_text(), "food-science")
check(tags[:3] == ["#Bread", "#Steak", "#Chocolate"], f"series hashtags, one per subject: {tags}")
import shutil  # noqa: E402
import subprocess  # noqa: E402
import types  # noqa: E402
# THE STITCH PROOF'S LOGIC, with packets supplied (no ffmpeg: CI has none). The
# Mac additionally runs it on two real encoded clips below.
PK = {"a.mp4": [(100, "k1"), (10, "a1"), (10, "a2")], "b.mp4": [(90, "k2"), (12, "b1")]}
KM = {"a.mp4": ["A"], "b.mp4": ["B"]}
real_vp, real_km, real_sp = FE.video_packets, FE.keyframe_md5s, FE.subprocess


def fake_run(cmd, **kw):
    Path(cmd[-1]).write_bytes(b"x")
    return types.SimpleNamespace(returncode=0, stdout="", stderr="")


with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    for n in PK:
        (d / n).write_bytes(b"x")

    def case(final_packets, final_keys):
        FE.video_packets = lambda pth: final_packets if pth.name == "f.mp4" else PK[pth.name]
        FE.keyframe_md5s = lambda pth: final_keys if pth.name == "f.mp4" else KM[pth.name]
        try:
            return FE.stitch_files([d / "a.mp4", d / "b.mp4"], d / "f.mp4")
        except RuntimeError as err:
            return str(err)
    FE.subprocess = types.SimpleNamespace(run=fake_run)
    try:
        good = [(140, "K1"), (10, "a1"), (10, "a2"), (130, "K2"), (12, "b1")]
        r = case(good, ["A", "B"])
        check(isinstance(r, dict) and r["keyframes_with_inline_header"] == 2,
              f"keyframes grown by their header + identical other packets: accepted ({r})")
        check("refused" in str(case([(140, "K1"), (10, "zz"), (10, "a2"), (130, "K2"), (12, "b1")], ["A", "B"])),
              "a changed non-key packet: refused")
        check("refused" in str(case([(900, "K1"), (10, "a1"), (10, "a2"), (130, "K2"), (12, "b1")], ["A", "B"])),
              "a keyframe grown by more than a header: refused")
        check("refused" in str(case(good, ["A", "X"])), "a keyframe that decodes to another picture: refused")
        check("refused" in str(case(good[:-1], ["A", "B"])), "a packet missing from the stitch: refused")
    finally:
        FE.video_packets, FE.keyframe_md5s, FE.subprocess = real_vp, real_km, real_sp

if shutil.which("ffmpeg"):
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        for i, col in enumerate(("red", "blue")):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color={col}:s=64x36:r=30:d=2",
                            "-c:v", "libx264", "-g", "15", "-pix_fmt", "yuv420p", str(d / f"p{i}.mp4")], check=True)
        info = FE.stitch_files([d / "p0.mp4", d / "p1.mp4"], d / "all.mp4")
        check(info["byte_identical"] and info["keyframes_decoded_identical"] >= 2,
              f"two real encoded pieces stitch, proven: {info['keyframes_with_inline_header']} keyframes with headers")
else:
    print("  --  no ffmpeg on this machine: the real two-clip stitch runs on the Mac")

print(f"examined {N} case(s)")
if FAILS:
    print("FAIL: " + "; ".join(FAILS[:5]))
    raise SystemExit(1)
