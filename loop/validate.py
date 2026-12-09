"""Validators the weekly queue must clear before anything is voiced.

These sit *in front of* the render pipeline. The pipeline already refuses to
draw an unsourced value (`tests/test_directive_truth.py`); these add the checks
that only make sense once a week has been selected:

  V1  directive-truth   the repo's own guard: no invented number or name on screen
  V2  planner           the repo's own planner regression tests
  V3  taxonomy          nothing in the queue touches a hard exclusion
  V4  pov               one bank-verbatim POV per video, no reuse inside 12
  V5  sources-present   no digit-bearing script ships without a real source list
  V6  attribution       every organisation the narration names appears in
                        ## Sources — SOFT: reported, does not halt publishing
  V7  plans             every queued script plans to real beats
  V8  source-urls       every source URL in a GENERATED script actually
                        resolves - a fabricated citation is an LLM's signature
                        failure and looks completely normal to a human skim
  V9  footage-window   every footage cut the assembler would make lies WHOLLY
                        inside one measured `clean_windows` span - a cut that
                        crosses a boundary puts a NOAA card or a DVR overlay on
                        screen
  V10 footage-crop     every clip whose `treatment` is `cropped` carries a crop
                        rect and actually gets it applied - those clips have a
                        permanent OCEAN EXPLORATION corner bug in every frame
  V11 footage-hash     every clip on disk still hashes to the sha256 its rights
                        decision was made about; a mismatch is refused, never
                        rendered
  V12 footage-scope    footage only ever replaces `ambient_drift` and matched
                        `species_image` beats - typography and still plates are
                        untouched
  V13 render-not-clipped  no finished render ends before its own narration does
  V14 shorts-attribution  every Short built from credited material shows that
                        credit, read back off the finished pixels with Vision.
                        The Short crops the master's burned caption band away and
                        the source credit goes with it, so the credit is redrawn
                        from the imagery manifests - this is the guard that it
                        actually reached the screen
  V15 shorts-caption-crop the crop really removed the burned captions: the
                        thrown-away source rows OCR as text, and the Short's
                        picture band fits the cropped master at least twice as
                        well as it fits the whole one
  V20 cadence-schedule  a cadence change cannot disturb a slot already on the
                        calendar. The allocator is re-run against the real
                        ledger and every date it hands out must fall strictly
                        after the last scheduled episode, never collide with
                        one, and never land on a measured-weak day. Also proves
                        both weekday ladders are long enough for the cadence and
                        that the queue-depth guard actually bounds the raise
  V21 no-boilerplate    no narrated sentence (8+ words) is byte-identical
                        across two different scripts — the guard against the
                        "generic template" signal a verbatim repeat produces
  V23 chapters-yt-compliant  every chapter list loop/upload.py would actually
                        send starts at 0:00, has no gap under 10s and never
                        contains a bare "Title card" entry — the three ways a
                        chapter list gets silently discarded by YouTube
  V24 render-duration-floor  no render outside
                        retention.runtime_floor_grandfathered is under the
                        owner's 10-minute hard floor, checked against the
                        RENDERED file, not the word count that predicts it

V1-V15 and V20-V24 are the RENDER GATE: `run_all(items)`, run by loop/draft.py in front
of the pipeline. V16-V19 and V26 are the REACH group: `run_reach()`, run by
`loop/validate.py --reach`, and they govern what a video looks like on YouTube
after it is published. They are deliberately kept out of the render gate — a
lagging translation lane must never be able to halt drafting and, through the
breaker, publishing.

  V16 caption-track    every live video carries an English caption track, which
                       is the SOURCE for auto-translated subtitles AND
                       auto-dubbed audio ("English subtitles are the default
                       source for auto-translation of subtitles and audio" —
                       YouTube Studio, 2026-09-02). A video may lack one only
                       while the credential is missing youtube.force-ssl, and
                       that exemption expires the moment the scope arrives
  V17 localizations    every live video carries all five localized titles and
                       descriptions (es, pt-BR, hi, id, de)
  V18 default-language snippet.defaultLanguage is set and is exactly `en`
                       everywhere - unset makes localizations impossible and
                       blanks the whole subtitle UI; `en` beside `en-US` is a
                       split nothing else would report
  V19 snippet-merge    no lane sends a PARTIAL snippet to videos.update, which
                       replaces rather than patches and would erase the title,
                       description, tags and categoryId of every live video
  V26 state-readable   every committed loop/state/*.json parses and carries no
                       git conflict marker. Several cloud lanes rebase onto
                       main within the same minute; on 2026-09-03 one left a
                       conflicted quota.json on disk and the next lane in the
                       same job died on it several steps later, with a
                       traceback naming neither the file nor git
  V41 discovery-metadata every allocated domain's tags and hashtags are
                       DERIVED (loop/discovery.py) rather than one fixed
                       list — a materials episode's tags carry none of deep
                       sea's, its description ends with a 1-60 hashtag line
                       ordered subject/domain/channel, and
                       loop/shorts_lane.py carries the same tags plus
                       "shorts". Owner instruction, 2026-09-21

THE REPACKAGE JOB (owner decisions 12-13 Oct 2026), in the render gate:

  V47 longform-title    no long-form title ships that fails
                        loop/longform_title.py (<=60 chars, subject + stake,
                        never "how we know", every word and figure traced to
                        the script); queued items without one are HELD
  V48 thumbnail-contract every contract variant set still meets
                        visuals/thumb_contract.py (3 variants, <=3 words,
                        subject fill >= 60%, the one grade, A chosen)
  V49 lengthen-splice   the ten-minute splice keeps its books: band
                        arithmetic, frame boundary, superseded + hold state
  V50 repackage-state   forward only: titles/thumbnails applied to ledger
                        videos, re-dated rows on their rotation day, no
                        upload/delete/publish path, Shorts reserve kept
  V51 channel-branding the live banner URL is set, the About text and
                        keywords name every channel domain (loop/channel_
                        branding.py), the banner words keep "evidence chain"
                        and "How we know what we know", no deep-sea-only words

THE FOOD DOMAIN (owner decision 13 Oct 2026, docs/CHANNEL-PLAN.md "A third
domain: food science"), in the render gate:

  V52 food-domain       food-science is registered end to end (taxonomy,
                        allocation = its Wed/Sat rotation days, sources,
                        palette + device, author brief, thumbnail builder,
                        playlist title, harvester, seeded queue) and HELD by
                        its sample gate until cleared: nothing authors it,
                        and an unapproved POV line never stands in once open
  V53 food-preset       visuals/food.py's contract on real output: the
                        committed sample proof (grade re-derived from the
                        ungraded frames, opening cuts 3-5 s, calm holds 8-15 s,
                        subject coverage, one device, credits, altered_content
                        whenever AI stills are on screen)
  V54 food-voice-sound  the calm register is measurably slower, lower and
                        more paused than standard on the sample's own audio,
                        and the sound bed is ducked under the voice; the
                        rulers are self-checked on synthetic signals
  (the stake-then-payoff hook is V44's: it checks whatever variant a script
  is marked with, and stake-then-payoff is first in loop/opening.py VARIANTS)

V16 and V17 may report a QUOTA_DEFERRED video as a GREEN NAMED STOP rather
than a failure. That is not a softened assertion: the deferral must be
RECORDED, with the date it was FIRST made, by the lane that made it, and the
excuse expires after DEFER_GRACE_DAYS whether or not anyone is watching. A
video with no track and NO recorded reason stays a hard failure. The
distinction is the whole point — before 2026-09-03 eleven correctly-deferred
videos and one genuinely-forgotten one produced one indistinguishable red, so
the daily mail stopped being read.

Every validator **hard-fails when it examined zero items.** A validator that
passes an empty loop is the defect it is supposed to catch.

Any failure here is a `validator` trip cause for the circuit breaker.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ledger  # noqa: E402
import held as _held  # noqa: E402
from common import ROOT, config, now, read_json, write_json  # noqa: E402

# Module level so a test can point it at a scratch file. The suite must never
# rewrite committed state (loop/tests/run_all.py checks this after every run).
ATTRIBUTION_GAPS = ROOT / "loop" / "state" / "attribution_gaps.json"
from common import _stops_dir  # noqa: E402
import domain_sources  # noqa: E402
import domains  # noqa: E402
import exclusions  # noqa: E402

PY = sys.executable

# Source-shaped names the narration cites, PER DOMAIN — loop/domain_sources.py
# is now the one allowlist, shared with loop/author.py's prompt so a domain
# cannot be told to cite a body its own validator would not recognise. This
# used to be a single flat ORG_NAMES list here, which meant a materials
# script naming NIST or ASM International was invisible to v6_attribution —
# not a false failure, a false PASS: the guard could not reach what it was
# meant to govern. ORG_NAMES/ALIAS stay as names for backward compatibility
# (deep sea's own list, unchanged) but v6_attribution below looks up each
# item's OWN domain instead of reading these two names directly.
ORG_NAMES = domain_sources.for_domain("deep-sea-ocean-science")
ALIAS = domain_sources.alias_for("deep-sea-ocean-science")


class Result:
    def __init__(self, name: str):
        self.name = name
        self.examined = 0
        self.failures: list[str] = []
        self.notes: list[str] = []
        # NAMED STOPS. A legitimate, self-resolving halt -- "eleven videos are
        # waiting for tomorrow's quota, their .srt files are ready" -- is not a
        # failure and must not be reported as one. Before 2026-09-03 those
        # eleven were `notes`, printed with a dim `·` underneath a red FAIL
        # header caused by a twelfth, unrelated video; the daily mail read as
        # "twelve broken videos" and the lane got tuned out.
        #
        # A stop is GREEN and LOUD: it never affects `ok`, and it is never
        # allowed to hide a real failure -- `ok` still falls over on the first
        # entry in `failures`. That asymmetry is the point. This is a reporting
        # channel, not a severity dial.
        self.stops: list[dict] = []
        # Set only by a validator that legitimately governs nothing this week.
        # Never set it to quiet a validator that SHOULD have found items.
        self.exempt = False
        # The files a per-artefact validator (V14, V15) failed, by name. A
        # failure that is NOT in here is not attributable to one file (could
        # not import, examined nothing) and must hold everything it governs;
        # one that is, holds only that file. r2.py:push_shorts reads this so a
        # bad Short holds that Short, never its siblings.
        self.failed_files: set[str] = set()

    def fail(self, msg: str):
        self.failures.append(msg)

    def fail_file(self, name: str, msg: str):
        """A failure that belongs to exactly one file, `name`."""
        self.failed_files.add(name)
        self.failures.append(msg)

    def note(self, msg: str):
        self.notes.append(msg)

    def named_stop(self, code: str, msg: str, items: list[str] | None = None):
        """Record a legitimate, named, GREEN halt.

        Rule 0: this is the opposite of a silent skip. A deferral recorded
        here is printed in full, with its code and its count, every run --
        what it does not do is fail the job and page a human about a lane
        that is working exactly as designed.
        """
        self.stops.append({"code": code, "message": msg,
                           "items": sorted(items or [])})

    def nothing_to_examine(self, code: str, why: str,
                           accounted: dict[str, str]) -> None:
        """Declare a LEGITIMATELY EMPTY input set: a named, visible N/A.

        THE CLASS THIS CLOSES. V5, V9-V15, V32 and V71 have each gone red as
        `FAIL(examined 0)` on a commit where the set they govern was really
        empty, and each was answered with its own hand-set `exempt = True` -
        which cannot tell "nothing to govern" from "a reader that reached
        nothing". This is the one door for the first, and it refuses the
        second:

          * `accounted` maps EVERY input the validator scanned to the reason
            it is out of scope ("published", "no script yet"). An EMPTY
            `accounted` means the reader reached no inputs at all: that stays
            a hard FAIL, never an N/A.
          * It is a named stop, not a pass: the status reads
            `N/A(EMPTY:<code>)` and the stop prints its code, the reason
            counts and every item, every run.
          * It may not follow real work or a failure: examined > 0 or an
            existing failure makes the call itself a failure.
        """
        if self.examined or self.failures:
            self.fail(f"nothing_to_examine({code}) called after examining "
                      f"{self.examined} item(s) with {len(self.failures)} "
                      f"failure(s) - an empty set cannot follow real work")
            return
        if not accounted:
            self.fail(f"examined ZERO and its input set was itself empty "
                      f"({why}) - the reader reached no inputs, which is not "
                      f"a legitimately empty set")
            return
        counts: dict[str, int] = {}
        for reason in accounted.values():
            counts[reason] = counts.get(reason, 0) + 1
        self.exempt = True
        self.named_stop(code, f"{why}: {len(accounted)} input(s) scanned, "
                        + "; ".join(f"{n} {r}" for r, n in sorted(counts.items())),
                        items=sorted(accounted))

    @property
    def ok(self) -> bool:
        # Zero examined is itself a failure: it means the validator could not
        # reach what it governs. The single exception is a validator that
        # governs generated scripts in a week that generated none.
        if self.exempt and self.examined == 0:
            return not self.failures
        return self.examined > 0 and not self.failures

    @property
    def status(self) -> str:
        if self.examined == 0:
            if self.exempt and self.failures:
                return f"FAIL({len(self.failures)})"
            if self.exempt and self.stops:
                return f"N/A(EMPTY:{self.stops[0]['code']})"
            return "N/A(nothing generated)" if self.exempt else "FAIL(examined 0)"
        if self.failures:
            return f"FAIL({len(self.failures)})"
        # Green, and it says so -- but it does not read as an ordinary PASS,
        # because something really did stop.
        if self.stops:
            return f"PASS(STOP:{self.stops[0]['code']})"
        return "PASS"

    def as_dict(self):
        return {"validator": self.name, "examined": self.examined,
                "status": self.status, "failures": self.failures,
                "notes": self.notes, "stops": self.stops}


# ------------------------------------------------------------------ helpers

def narration(path) -> str:
    return narration_of_text(Path(path).read_text())


def narration_of_text(body: str) -> str:
    """narration() over a script's TEXT, for a draft that is not on disk yet
    (loop/author.py checks V21 inside its own retries)."""
    if "## Narration" not in body:
        return ""
    body = body.split("## Narration", 1)[1]
    for stop in ("## Human fingerprint", "## Chapters", "## Sources",
                 "## Confidence", "## B-roll"):
        body = body.split(stop, 1)[0]
    return "\n".join(l for l in body.split("\n")
                     if not l.strip().startswith("{{"))


def spoken(path) -> str:
    """The words a viewer actually hears - narration() with headings, list
    bullets and the [HUMAN] marker itself stripped, matching
    voice/script_text.py's own rules. narration() alone over-reports:
    "### The audience gets to disagree" is a heading, dropped before TTS ever
    sees it, and a validator that scans it anyway invents a defect that was
    never spoken.
    """
    out = []
    for line in narration(path).split("\n"):
        s = line.strip()
        if not s or s.startswith("#") or s.startswith(("-", "*", "+")):
            continue
        if re.match(r"^\*\*[^*]+:\*\*", s):
            continue
        out.append(s.replace("[HUMAN]", " "))
    return " ".join(out)


def sources_block(path) -> str:
    """Just the ## Sources list - stopping at the next ## heading.

    Ten of the twenty scripts carry a `## B-roll plan` AFTER `## Sources`, and
    taking everything to end-of-file swallowed it, so every B-roll line
    ("- 00:12 - source-card: original motion graphic") was read as a source
    entry with no URL. The bug only showed once a week drew on scripts 19 and
    20; scripts 01-04 happen to end at Sources.
    """
    body = Path(path).read_text()
    if "## Sources" not in body:
        return ""
    after = body.split("## Sources", 1)[1]
    return re.split(r"\n## ", after, maxsplit=1)[0]


def script_pov(path) -> str:
    body = Path(path).read_text()
    m = re.search(r"### Producer POV\s*\n+(.+?)(?:\n\s*\n|\Z)", body, re.S)
    if not m:
        return ""
    return re.sub(r"\s+", " ", m.group(1).replace("[HUMAN]", "")).strip()


# --------------------------------------------------------------- validators

def v1_directive_truth() -> Result:
    r = Result("V1 directive-truth")
    p = subprocess.run([PY, str(ROOT / "tests" / "test_directive_truth.py")],
                       cwd=ROOT, capture_output=True, text=True)
    out = p.stdout + p.stderr
    m = re.search(r"inspected (\d+) v2 directives", out)
    r.examined = int(m.group(1)) if m else 0
    if p.returncode != 0:
        r.fail(f"tests/test_directive_truth.py exited {p.returncode}\n{out[-2000:]}")
    r.note(out.strip().splitlines()[-1] if out.strip() else "no output")
    return r


def v2_planner() -> Result:
    r = Result("V2 planner")
    p = subprocess.run([PY, str(ROOT / "tests" / "test_planner.py")],
                       cwd=ROOT, capture_output=True, text=True)
    out = p.stdout + p.stderr
    r.examined = 1
    if p.returncode != 0:
        r.fail(f"tests/test_planner.py exited {p.returncode}\n{out[-2000:]}")
    r.note(out.strip().splitlines()[-1] if out.strip() else "no output")
    return r


def v3_taxonomy(items) -> Result:
    r = Result("V3 taxonomy")
    for it in items:
        r.examined += 1
        d = exclusions.decide(it["question"])
        if not d.admitted:
            r.fail(f"{it['slug']}: question refused by the gate — {d.rule} "
                   f"(matched {d.matched!r})")
        text = narration(ROOT / it["script"])
        # Narration mode: advice-giving and false framing, not vocabulary.
        db = exclusions.decide_body(text)
        if not db.admitted:
            r.fail(f"{it['slug']}: narration refused by the gate — {db.rule} "
                   f"(matched {db.matched!r})")
        text = text.lower()
        # Prose-level check on the exclusions that a title would never reveal.
        for name, pat in (("Conspiracy, cryptid, paranormal, pseudoscience",
                           r"\b(mermaids are real|megalodon is alive|proves aliens)\b"),
                          ("Medical advice",
                           r"\b(you should take|we recommend taking|cures? your)\b"),
                          ("Financial advice",
                           r"\b(you should invest|buy this stock)\b")):
            if re.search(pat, text):
                r.fail(f"{it['slug']}: narration touches hard exclusion — {name}")
    return r


def v4_pov(items) -> Result:
    r = Result("V4 pov")
    bank = {l["id"]: l["line"].strip()
            for l in read_json(ROOT / "pov" / "pov-bank.json")["lines"]}
    bank_lines = set(bank.values())
    assigns = {a["video"]: a for a in
               read_json(ROOT / "pov" / "pov-assignments.json")["assignments"]}
    window = config()["pov"]["rotation_window"]
    recent = [row.get("pov_id") for row in ledger.load()["published"]][-window:]
    used_this_week: list[str] = []

    for it in items:
        r.examined += 1
        a = assigns.get(it["slug"])
        if not a and it.get("pov_id"):
            # Matched automatically by loop/pov_match.py. The bank IS the
            # owner's approved voice, so selecting from it needs no per-script
            # human decision - only the guarantee that the line is verbatim
            # from the bank, which is checked below like any other.
            a = {"pov_id": it["pov_id"],
                 "line": it.get("pov_line") or bank.get(it["pov_id"], "")}
        if not a:
            r.fail(f"{it['slug']}: no POV line assigned and none matched — "
                   f"the pipeline does not invent a POV line")
            continue
        pid = a["pov_id"]
        if pid not in bank:
            r.fail(f"{it['slug']}: pov_id {pid} is not in the POV bank")
            continue
        if a["line"].strip() != bank[pid]:
            r.fail(f"{it['slug']}: assigned line is not verbatim from the bank")
        if pid in recent or pid in used_this_week:
            r.fail(f"{it['slug']}: {pid} reused inside the {window}-video "
                   f"rotation window")
        used_this_week.append(pid)

        # The script's own Producer POV text. Where it differs from the bank
        # line this is NOT a failure — it is precisely what the owner confirms
        # in her 15 minutes. It is surfaced on the approval page instead.
        spoken = script_pov(ROOT / it["script"])
        if spoken and spoken not in bank_lines:
            r.note(f"{it['slug']}: script POV is an editorial paraphrase, not a "
                   f"bank line — owner confirmation required (this is the "
                   f"Monday 15-minute step, not a defect)")
            it["pov_needs_confirmation"] = True
        it["pov_id"] = pid
        it["pov_bank_line"] = bank[pid]
        it["pov_script_line"] = spoken
    return r


def v5_sources_present(items) -> Result:
    """HARD. A script that speaks numbers must carry a real source list.

    This is the queue-level counterpart of the pipeline's own rule that no
    unsourced value reaches the screen. It trips the breaker.
    """
    r = Result("V5 sources-present")
    for it in items:
        r.examined += 1
        path = ROOT / it["script"]
        prose = narration(path)
        srcs = sources_block(path)
        entries = [l for l in srcs.splitlines() if l.strip().startswith("-")]
        it["source_count"] = len(entries)
        if re.search(r"\d", prose) and len(entries) < 2:
            r.fail(f"{it['slug']}: narration states numbers but ## Sources has "
                   f"{len(entries)} entr(ies)")
        for e in entries:
            if "http" not in e:
                r.fail(f"{it['slug']}: source entry without a URL — {e.strip()[:70]}")
    return r


def v6_attribution(items) -> Result:
    """SOFT. Every organisation the narration names should appear in ## Sources.

    Reported, not breaker-tripping, and deliberately so. An organisation named
    in prose whose entry lives in the companion article rather than the script's
    own list is a provenance-record gap, not an invented value — the pipeline
    still cannot draw anything the narration does not speak. Halting a channel's
    publishing over a bibliography line would be the loop dying of friction.

    The gaps are written to `loop/state/attribution_gaps.json` and shown on the
    approval page, and this validator goes green by itself the moment the
    missing lines are added to the scripts.
    """
    r = Result("V6 attribution (soft)")
    gaps = []
    for it in items:
        r.examined += 1
        path = ROOT / it["script"]
        prose, srcs = narration(path), sources_block(path)
        # Per-item domain, not the flat deep-sea-only ORG_NAMES: a materials
        # script naming NIST or ASM International must be checked against
        # ITS OWN allowlist, or the check silently never fires for it.
        item_domain = it.get("domain") or domains.domain_of_slug(it["slug"]) \
            or "deep-sea-ocean-science"
        try:
            org_names = domain_sources.for_domain(item_domain)
            alias = domain_sources.alias_for(item_domain)
        except KeyError:
            org_names, alias = ORG_NAMES, ALIAS
        named = [n for n in org_names if re.search(rf"\b{re.escape(n)}\b", prose)]
        missing = []
        for n in named:
            if re.search(rf"\b{re.escape(n)}\b", srcs, re.I):
                continue
            alt = alias.get(n)
            if alt and re.search(re.escape(alt), srcs, re.I):
                continue
            missing.append(n)
        it["sources_cited"] = named
        it["attribution_gaps"] = missing
        if missing:
            gaps.append({"slug": it["slug"], "missing_from_sources": missing})
            r.note(f"{it['slug']}: narration names {', '.join(missing)} with no "
                   f"matching ## Sources entry")
    write_json(ATTRIBUTION_GAPS,
               {"checked": now(), "scripts_with_gaps": len(gaps), "gaps": gaps,
                "fix": "Add the named body's own URL to that script's ## Sources "
                       "list. This validator turns green on its own once it is "
                       "there."})
    return r


def v7_plans(items) -> Result:
    r = Result("V7 plans")
    for it in items:
        r.examined += 1
        p = subprocess.run(
            [PY, "-c",
             "import sys, json; sys.path.insert(0, 'visuals')\n"
             "try:\n import segments_ext2\nexcept Exception: pass\n"
             "import planner\n"
             f"pl = planner.plan({str(ROOT / it['script'])!r})\n"
             "beats = pl if isinstance(pl, list) else pl.get('beats', [])\n"
             "print('BEATS', len(beats))\n"],
            cwd=ROOT, capture_output=True, text=True)
        m = re.search(r"BEATS (\d+)", p.stdout)
        if p.returncode != 0 or not m:
            r.fail(f"{it['slug']}: planner failed\n{(p.stderr or p.stdout)[-800:]}")
            continue
        n = int(m.group(1))
        if n < 5:
            r.fail(f"{it['slug']}: planner produced only {n} beats")
        it["planned_beats"] = n
    return r


def v8_source_urls(items) -> Result:
    """Fetch every source URL in a generated script. HARD.

    Only generated scripts are checked: the twenty human-authored scripts were
    sourced by a person, and putting a weekly network dependency in front of
    them would make the loop fail on a flaky connection rather than on a defect.
    A machine-written citation gets no such benefit of the doubt.

    404 / 410 / DNS failure  -> FAIL. The page does not exist.
    401 / 403 / 405          -> pass. Several real bodies (ocean.si.edu among
                                them) refuse scripted requests; that is
                                bot-blocking, not a fabricated URL.
    network unreachable      -> FAIL, reported as such. A validator that
                                silently passes when it cannot check is the
                                exact defect this suite exists to prevent.
    """
    r = Result("V8 source-urls")
    generated = [it for it in items
                 if str(it.get("script", "")).startswith("loop/drafts/")
                 or it.get("generated")]
    if not generated:
        # Nothing generated this week is a legitimate state, but the validator
        # must not then claim to have examined something. It reports zero and
        # run_all() treats a zero-item HARD validator as failing - so this one
        # is explicitly exempt when there is genuinely no generated script.
        r.examined = 0
        r.exempt = True
        r.note("no generated scripts this week; nothing to fetch")
        return r

    checked = 0
    for it in generated:
        path = ROOT / it["script"]
        if not path.exists():
            r.fail(f"{it['slug']}: {it['script']} does not exist")
            continue
        srcs = sources_block(path)
        urls = re.findall(r"https?://[^\s)>\]]+", srcs)
        if len(urls) < 3:
            r.fail(f"{it['slug']}: only {len(urls)} source URL(s)")
        for u in urls:
            checked += 1
            r.examined += 1
            code, why = probe(u)
            if code in (404, 410):
                r.fail(f"{it['slug']}: source URL does not exist "
                       f"(HTTP {code}) - {u}")
            elif code == 0:
                r.fail(f"{it['slug']}: source URL unreachable ({why}) - {u}")
            elif code in (401, 403, 405):
                r.note(f"{it['slug']}: {u} returned {code} (bot-blocked, "
                       f"treated as reachable)")
    if checked == 0:
        r.fail("a generated script was queued but no URL was examined")
    return r


# --------------------------------------------------------- footage validators
#
# These govern visuals/footage.py, which puts rights-cleared NOAA ROV footage on
# screen. Each examines every plan in plans/ against the live manifest, and each
# hard-fails when it examined zero items - a footage validator that passes
# because no clip matched anything is the "guard that cannot reach what it
# governs" defect.

FOOTAGE_SAFE_SEGMENTS = {"ambient_drift", "species_image"}


def _footage_not_on_this_machine(FT) -> bool:
    """True when this machine simply does not hold the footage.

    THE DISTINCTION MATTERS AND IS DELIBERATE. An ABSENT manifest means the
    clips live somewhere else - they are large video files kept on the Mac and
    in R2, never in git - so a cloud runner has nothing to govern and says so.
    A manifest that EXISTS but lists nothing, or lists clips whose files are
    gone, is a real defect and still hard-fails: that is the empty-loop case
    these validators were written to catch, and it is not touched here.

    Without this, V9 through V12 examined zero on every GitHub run, hard-failed
    correctly, tripped the breaker, and kept `loop · Mon 06:00` red - a guard
    failing not because anything was wrong but because it was pointed at the
    wrong machine.
    """
    return not os.path.exists(FT.MANIFEST)


def _footage_env():
    """(footage module, [(slug, plan, durations)]). Raises if unimportable."""
    sys.path.insert(0, str(ROOT / "visuals"))
    import footage as FT  # noqa: E402
    plans = []
    for path in sorted((ROOT / "plans").glob("*.json")):
        plan = json.loads(path.read_text())
        plans.append((path.stem, plan, [float(b["seconds"]) for b in plan]))
    return FT, plans


def v9_footage_window() -> Result:
    """HARD. A cut must lie wholly inside ONE clean window."""
    r = Result("V9 footage-window")
    try:
        FT, plans = _footage_env()
    except Exception as e:                       # noqa: BLE001
        r.fail(f"visuals/footage.py could not be loaded: {e}")
        return r
    if _footage_not_on_this_machine(FT):
        r.exempt = True
        r.note("no footage manifest on this machine, so there is no\n               clip to govern. The clips are large video and live on the Mac\n               and in R2 by design, never in git.")
        return r
    assets = FT.usable_assets()
    for slug, plan, durs in plans:
        for cut in FT.assign(plan, durs, slug, assets):
            if cut is None:
                continue
            r.examined += 1
            a = cut["asset"]
            if not FT.inside_window(a, cut["start"], cut["end"]):
                r.fail(f"{slug} beat {cut['beat']}: cut "
                       f"{cut['start']}-{cut['end']}s of {a['title']!r} is not "
                       f"inside any clean window {FT.windows(a)}")
            w = cut["window"]
            if cut["start"] < w["start"] or cut["end"] > w["end"]:
                r.fail(f"{slug} beat {cut['beat']}: cut escapes the window it "
                       f"was placed in ({w})")
    r.note(f"{r.examined} footage cut(s) checked across {len(plans)} plan(s)")
    return r


def v10_footage_crop() -> Result:
    """HARD. `cropped` clips carry a permanent corner wordmark; the recorded
    rect must exist AND reach the render."""
    r = Result("V10 footage-crop")
    try:
        FT, plans = _footage_env()
    except Exception as e:                       # noqa: BLE001
        r.fail(f"visuals/footage.py could not be loaded: {e}")
        return r
    if _footage_not_on_this_machine(FT):
        r.exempt = True
        r.note("no footage manifest on this machine, so there is no\n               clip to govern. The clips are large video and live on the Mac\n               and in R2 by design, never in git.")
        return r
    assets = FT.usable_assets()
    for a in assets:
        r.examined += 1
        chain = FT.vf_chain(a)
        if a.get("treatment") == "cropped":
            c = a.get("crop") or {}
            if not any(float(c.get(k, 0)) > 0 for k in
                       ("left", "top", "right", "bottom")):
                r.fail(f"{a['title']!r}: treatment 'cropped' but the rect "
                       f"removes nothing - the wordmark stays on screen")
                continue
            sw, sh = int(a["width"]), int(a["height"])
            cw = int(round((1 - float(c.get("left", 0)) - float(c.get("right", 0))) * sw))
            ch = int(round((1 - float(c.get("top", 0)) - float(c.get("bottom", 0))) * sh))
            if not chain.startswith(f"crop={cw}:{ch}:"):
                r.fail(f"{a['title']!r}: recorded crop rect is not applied - "
                       f"filter chain is {chain!r}")
        elif chain.startswith("crop=") and not chain.startswith(
                f"crop={FT.W}:{FT.H}"):
            r.fail(f"{a['title']!r}: treatment 'as-shot' but a source crop was "
                   f"applied - {chain!r}")
    r.note(f"{r.examined} clip(s); "
           f"{sum(1 for a in assets if a.get('treatment') == 'cropped')} cropped")
    return r


def v11_footage_hash() -> Result:
    """HARD. The bytes on disk must be the bytes the rights decision covers."""
    r = Result("V11 footage-hash")
    try:
        FT, _ = _footage_env()
    except Exception as e:                       # noqa: BLE001
        r.fail(f"visuals/footage.py could not be loaded: {e}")
        return r
    if _footage_not_on_this_machine(FT):
        r.exempt = True
        r.note("no footage manifest on this machine, so there is no\n               clip to govern. The clips are large video and live on the Mac\n               and in R2 by design, never in git.")
        return r
    m = FT.load_manifest()
    for a in m.get("assets", []):
        r.examined += 1
        try:
            FT.verify(a)
        except FT.RightsRefusal as e:
            r.fail(str(e))
    r.note(f"{r.examined} clip(s) re-hashed against "
           f"channel/imagery/video_rights.json")
    return r


def v12_footage_scope() -> Result:
    """HARD. Footage never replaces a beat that carries information on screen."""
    r = Result("V12 footage-scope")
    try:
        FT, plans = _footage_env()
    except Exception as e:                       # noqa: BLE001
        r.fail(f"visuals/footage.py could not be loaded: {e}")
        return r
    if _footage_not_on_this_machine(FT):
        r.exempt = True
        r.note("no footage manifest on this machine, so there is no\n               clip to govern. The clips are large video and live on the Mac\n               and in R2 by design, never in git.")
        return r
    assets = FT.usable_assets()
    for slug, plan, durs in plans:
        cuts = FT.assign(plan, durs, slug, assets)
        for i, b in enumerate(plan):
            r.examined += 1
            if cuts[i] is None:
                continue
            if b["segment"] not in FOOTAGE_SAFE_SEGMENTS:
                r.fail(f"{slug} beat {i}: footage placed over a "
                       f"{b['segment']!r} beat, which draws information on "
                       f"screen")
            if b["segment"] == "species_image":
                subj = (b.get("args") or {}).get("subject")
                if subj in FT.UNILLUSTRATABLE:
                    r.fail(f"{slug} beat {i}: footage placed on {subj!r}, which "
                           f"is declared unillustratable - "
                           f"{FT.UNILLUSTRATABLE[subj]}")
                elif subj not in FT.SUBJECT_FOOTAGE:
                    r.fail(f"{slug} beat {i}: footage placed on subject "
                           f"{subj!r} with no hand-checked clip mapping")
    r.note(f"{r.examined} beat(s) across {len(plans)} plan(s)")
    return r



def v13_render_not_clipped() -> Result:
    """HARD. No finished render ends before its own narration does.

    Beats render as round(seconds*FPS) FRAMES, and the mux uses -shortest, so a
    plan whose beats round down produces a video fractionally shorter than the
    audio - and ffmpeg then truncates the NARRATION to match. It is silent,
    it is small, and it lands on the last word of the episode. Episodes 10, 14
    and 18 all shipped clipped on 2026-08-31 (0.098s, 0.014s, 0.122s), with the
    lost audio measured at -14.4 dB against a -45 dB floor: speech, not silence.

    This checks the rendered artefact, not the intention, so it catches the bug
    however it is reintroduced.
    """
    import glob as _glob
    import os as _os
    import subprocess as _sp
    r = Result("V13 render-not-clipped")

    def _dur(path):
        out = _sp.run(["ffprobe", "-v", "error", "-show_entries",
                       "format=duration", "-of", "csv=p=0", path],
                      capture_output=True, text=True).stdout.strip()
        return float(out) if out else None

    for render in sorted(_glob.glob(str(ROOT / "renders" / "*-final.mp4"))):
        slug = _os.path.basename(render)[:-len("-final.mp4")]
        wavs = sorted(_glob.glob(str(ROOT / "audio" / slug / "*.wav")))
        if not wavs:
            continue                      # never narrated; nothing to clip
        plan = ROOT / "plans" / f"{slug}.json"
        if plan.exists():
            try:
                if len(json.loads(plan.read_text())) != len(wavs):
                    continue              # partial narration; not this check
            except Exception:             # noqa: BLE001
                pass
        r.examined += 1
        video = _dur(render)
        audio = sum(d for d in (_dur(w) for w in wavs) if d)
        if video is None:
            r.fail(f"{slug}: render could not be probed")
            continue
        # One frame of slack: a render may legitimately round up, never down.
        if video < audio - (1.0 / 30.0):
            r.fail(f"{slug}: render is {audio - video:.3f}s SHORTER than its "
                   f"narration ({video:.3f}s vs {audio:.3f}s) - -shortest is "
                   f"clipping the end of the last beat")
    if r.examined == 0 and not list((ROOT / "renders").glob("*.mp4")):
        # No rendered MP4 anywhere on this machine. Renders are hundreds of
        # megabytes and live on the Mac and in R2, never in git, so a cloud
        # runner has nothing to measure. A renders/ directory that HAS files
        # but yields no fully-narrated pair still fails below - that is the
        # case this guard exists for.
        r.exempt = True
        r.note("no rendered MP4 on this machine; renders live on the Mac and "
               "in R2 by design. The Mac run covers this.")
        return r
    if r.examined == 0:
        r.fail("examined 0 fully-narrated renders - this validator cannot see "
               "what it is meant to govern")
    r.note(f"{r.examined} fully-narrated render(s)")
    return r

# ---------------------------------------------------------- shorts validators
#
# visuals/shorts.py cuts a 9:16 Short out of a finished 16:9 master. The master
# carries burned-in captions, so the Short crops the caption band off the source
# frame before scaling it - and that crop also removes the source credit the
# renderer drew below the plate (segments_species.py at row 975, footage.py at
# 991-1038). The credit is therefore REDRAWN in the Short's own chrome from
# channel/imagery/rights.json and channel/imagery/video_rights.json.
#
# Both halves of that are guarded here, on the artefact:
#   V14 the credit that has to be on screen actually is, read back off the pixels
#   V15 the burned caption really was removed, and nothing else was

SHORTS_DIR = ROOT / "shorts"


def _shorts_env():
    """(shorts module, ocr fn, [(mp4, receipt)]). Raises if unimportable."""
    sys.path.insert(0, str(ROOT / "visuals"))
    sys.path.insert(0, str(ROOT / "research"))
    import shorts as SH  # noqa: E402
    import imagery_video as IV  # noqa: E402
    out = []
    for p in sorted(SHORTS_DIR.glob("*.mp4.short.json")):
        mp4 = Path(str(p)[: -len(".short.json")])
        if mp4.exists():
            out.append((mp4, json.loads(p.read_text())))
    return SH, IV.ocr, out


def _frame(path, t: float, out: Path, crop: str | None = None):
    """One frame at `t`, optionally cropped, as a PNG."""
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{float(t):.3f}", "-i", str(path)]
    if crop:
        cmd += ["-vf", crop]
    cmd += ["-frames:v", "1", "-y", str(out)]
    subprocess.run(cmd, check=True, capture_output=True)
    return str(out)


def _ocr_words(ocr, path: str) -> str:
    """Every word Vision read, upper case, punctuation stripped, space joined."""
    items = ocr([path]).get(path, [])
    return " " + re.sub(r"[^A-Z0-9 ]+", " ",
                        " ".join(i["t"] for i in items).upper()) + " "


def _samples(rec: dict, n: int = 3) -> list[tuple[float, float]]:
    """(short_t, source_t) at the midpoint of the longest `n` beats."""
    segs = sorted(rec.get("segments") or [], key=lambda s: -s["seconds"])[:n]
    # The one-question opening picture (2 Nov 2026) covers the first second;
    # a sample inside it would read the opener, not the cut.
    lead = float((rec.get("opener") or {}).get("seconds") or 0) + 0.25
    out = []
    for s in segs:
        mid = s["seconds"] / 2
        if rec.get("opener") and s["short_start"] + mid < lead:
            mid = min(s["seconds"] - 0.05, lead - s["short_start"])
        out.append((s["short_start"] + mid, s["source_start"] + mid))
    return out


SRC_FPS = 30          # renders/<slug>-final.mp4 (visuals/assemble.py)
FRAME_SLACK = 2       # V15: master frames either side of t_src each hypothesis may use


def _footage_credit_lines(SH) -> list[str]:
    """Every credit line a footage beat can burn."""
    return SH.footage_credit_lines()


def _credits_the_master_burned(SH, ocr, rec: dict, plan: list, tmp: Path):
    """(credit lines, {beat: why}, [record disagreements]) for the beats a
    Short uses - for a FOOTAGE beat, the credit the MASTER actually burned,
    read off its pixels HERE, independently of the cutter.

    WHY NOT TODAY'S footage.assign(). It re-derives placement from the
    manifest the checkout holds, and the manifest grows and rotates: from
    2026-10-09 V14 failed 08 and 20 short2 for not showing a Cook Islands clip
    the masters never contained. And in a checkout with no manifest it places
    no footage at all - which is how four 14 Oct re-cuts came to credit a
    species engraving over a NOAA clip (visuals/shorts.py, attribution).

    So for EVERY beat the Short uses - not only beats some re-derivation
    calls footage - the master's credit strip (footage.py:_credit_overlay,
    lower left) is read at three points and matched to a known credit line.
    Species and `source` credits come from SH.beat_credits on that record.
    Where the cutter kept a render record (renders/<slug>-final.mp4
    .footage.json) and it disagrees with this read, that is reported: the
    record the Short was credited from is wrong.
    """
    lines, seen, dropped, disagree = [], set(), {}, []
    segs = {int(s["beat"]): s for s in rec.get("segments") or []}
    src = ROOT / rec["source"]
    # Strip-free masters use the assembly's hash-bound shot intervals. V14
    # still reads every resulting credit off the finished Short below.
    if src.exists():
        cut_timeline = [{"i": i, "video_start": seg["source_start"], "video_s": seg["seconds"]}
                        for i, seg in sorted(segs.items())]
        try:
            picture = SH.picture_credits(str(src), cut_timeline)
        except SH.RenderRecordUnreadable as e:
            return [], {int(i): str(e) for i in rec["beats"]}, []
        if picture is not None:
            dropped = {int(i): "no segment or credit in current master record"
                       for i in rec["beats"] if int(i) not in segs or int(i) not in picture}
            assembly = read_json(Path(str(src) + SH.FOOTAGE_RECORD_SUFFIX))
            start = 0
            for i, n in enumerate(assembly.get("beat_frames") or []):
                if i in segs and (abs(segs[i]["source_start"] - start / SH.FPS) > 0.001
                                  or abs(segs[i]["seconds"] - n / SH.FPS) > 0.001):
                    dropped[i] = "cut timeline disagrees with current master; re-cut"
                start += n
            want = []
            for i in rec["beats"]:
                if int(i) not in dropped:
                    for c in str(picture[int(i)] or "").split(" / "):
                        if c and c not in want:
                            want.append(c)
            return want, dropped, []
    known = _footage_credit_lines(SH)
    if not known:
        raise RuntimeError("no footage credit lines known on this machine - "
                           "V14 cannot read what a master burned")
    kept = SH.load_footage_record(str(src)) if src.exists() else None
    x, y, w, h = SH.FOOTAGE_STRIP
    strip = f"crop={w}:{h}:{x}:{y}"

    def add(c):
        k = re.sub(r"[^a-z0-9]+", "", c.lower())
        if k and k not in seen:
            seen.add(k)
            lines.append(c)

    for i in rec["beats"]:
        i = int(i)
        seg = segs.get(i)
        if seg is None or not src.exists():
            dropped[i] = (f"{rec['slug']} beat {i}: no segment or no master "
                          f"to read the burned credit from")
            continue
        burned = None
        for q in (0.25, 0.5, 0.75):
            t = seg["source_start"] + seg["seconds"] * q
            png = _frame(src, t, tmp / f"{rec['slug']}.b{i}.{q}.master.png",
                         strip)
            # the footage strip's own rows only: a species credit drawn just
            # above it can read like a footage line (SH.FOOTAGE_TEXT_TOP)
            read = SH.footage_strip_text(ocr([png]).get(png, []))
            burned = SH.match_credit_line(read, known)
            if burned:
                break
        if kept is not None and i in kept and (kept[i] or None) != burned:
            disagree.append(f"beat {i}: render record {kept[i]!r}, master "
                            f"strip reads {burned!r}")
        try:
            got = SH.beat_credits(rec["slug"], plan, i, {i: burned})
        except SH.CreditUnresolved as e:
            dropped[i] = str(e)
            continue
        for c in got:
            add(c)
    return lines, dropped, disagree


def v14_shorts_attribution() -> Result:
    """HARD. A Short built from a beat whose asset carries a credit SHOWS it.

    The credit is not taken from the Short's own receipt - that would be the
    receipt marking its own homework. For every beat the receipt says was
    used it is read off the MASTER's pixels (footage) or resolved from the
    species manifest, then read back OFF THE PIXELS of the finished Short with
    Apple Vision, inside the credit strip the chrome draws, at every beat. A
    credit the Short claims that the master does not show fails too.

    Stripping or omitting attribution is the one thing this pipeline may not do,
    so this examines every Short that uses credited material and hard-fails if
    it could examine none.
    """
    r = Result("V14 shorts-attribution")
    tmp = ROOT / "loop" / "state" / "_v14"
    try:
        SH, ocr, receipts = _shorts_env()
    except Exception as e:                       # noqa: BLE001
        r.fail(f"visuals/shorts.py or the OCR helper could not be loaded: {e}")
        return r
    if not receipts and not os.path.isdir(SHORTS_DIR):
        r.exempt = True
        r.note("no shorts/ directory on this machine; cut Shorts and their "
               "receipts live on the Mac and in R2 by design. The Mac run "
               "covers this.")
        return r
    if not receipts:
        r.fail(f"no Short receipts in {SHORTS_DIR}/*.mp4.short.json - this "
               f"validator cannot see what it is meant to govern")
        return r
    tmp.mkdir(parents=True, exist_ok=True)
    uncredited = 0
    for mp4, rec in receipts:
        slug = rec["slug"]
        plan_path = ROOT / "plans" / f"{slug}.json"
        if not plan_path.exists():
            r.fail_file(mp4.name, f"{mp4.name}: plans/{slug}.json is gone; the "
                        f"credit its beats require cannot be re-resolved")
            continue
        plan = json.loads(plan_path.read_text())
        try:
            want, dropped, disagree = _credits_the_master_burned(
                SH, ocr, rec, plan, tmp)
        except RuntimeError as e:
            r.fail(f"V14 cannot read the masters' burned credits: {e}")
            return r
        if disagree:
            r.fail_file(mp4.name, f"{mp4.name}: the render record it was "
                        f"credited from disagrees with the master: "
                        f"{'; '.join(disagree)}")
        if dropped:
            r.fail_file(mp4.name, f"{mp4.name}: kept beat(s) {sorted(dropped)} "
                        f"whose credit cannot be resolved: "
                        f"{list(dropped.values())[0]}")
        if not want:
            uncredited += 1
            continue
        r.examined += 1
        # A credit the Short says it drew that the master never showed is a
        # misattribution even when the right one is also on screen.
        norm = lambda c: re.sub(r"[^a-z0-9]+", "", c.lower())   # noqa: E731
        extra = [c for c in rec.get("credits") or []
                 if norm(c) not in {norm(w) for w in want}]
        if extra:
            r.fail_file(mp4.name, f"{mp4.name}: credits {extra} that the "
                        f"master does not show on the beats used (it shows "
                        f"{want})")
        band_y, band_h = rec["band_y"], rec["band_h"]
        strip = f"crop={SH.OUT_W}:{SH.CREDIT_GAP}:0:{band_y + band_h}"
        # EVERY beat of the Short, not one: the credit must be on screen for
        # the whole cut, whichever beat a viewer pauses on.
        for n, (t_short, _t_src) in enumerate(_samples(rec, 10 ** 6)):
            seen = _ocr_words(ocr, _frame(mp4, t_short,
                                          tmp / f"{mp4.stem}.credit{n}.png", strip))
            for c in want:
                words = [w for w in re.findall(r"[A-Z0-9]+", c.upper())
                         if len(w) > 2]
                missing = [w for w in words if f" {w} " not in seen]
                if missing:
                    r.fail_file(mp4.name, f"{mp4.name}: credit {c!r} is not on "
                                f"screen at {t_short:.1f}s - Vision read "
                                f"{seen.strip()!r} in the credit strip, "
                                f"missing {missing}")
            if mp4.name in r.failed_files:
                break                     # one named failure per cut is enough
    if r.examined == 0:
        r.fail(f"examined 0 Shorts that carry credited material ({len(receipts)} "
               f"Short(s) present, {uncredited} using no credited asset) - this "
               f"validator cannot reach what it governs")
    r.note(f"{r.examined} Short(s) with credited material, {uncredited} without")
    return r


def v15_shorts_caption_crop() -> Result:
    """HARD. The burned caption band really is gone from a Short's picture.

    Proven on the artefact in two measurements per sampled beat, because either
    alone is weak:

      BEFORE - Vision OCRs the source rows the burned caption plate occupies.
      They must contain text, and the crop must end at or above the top of that
      plate. A sample where the master was not captioning at that instant proves
      nothing and is not counted; a validator that counted it would pass on an
      empty loop.

      AFTER  - the Short's picture band is compared pixel-for-pixel against two
      hypotheses rebuilt from that same master frame: the CROPPED source scaled
      to the band, and the WHOLE source scaled to the band. The cropped
      hypothesis must fit at least twice as well. It is a relative test, so it
      needs no absolute threshold and survives a change of scaler.

    Together: the caption is in the rows that were removed, and the band is the
    rows that were kept. OCR is used for the first half rather than the second
    because a Short's band legitimately contains the designer's own on-screen
    words, and several of them are the words the narration is speaking - an OCR
    test on the band would fail on a correct Short.
    """
    import numpy as np
    from PIL import Image
    r = Result("V15 shorts-caption-crop")
    tmp = ROOT / "loop" / "state" / "_v15"
    try:
        SH, ocr, receipts = _shorts_env()
    except Exception as e:                       # noqa: BLE001
        r.fail(f"visuals/shorts.py or the OCR helper could not be loaded: {e}")
        return r
    if not receipts and not os.path.isdir(SHORTS_DIR):
        r.exempt = True
        r.note("no shorts/ directory on this machine; cut Shorts and their "
               "receipts live on the Mac and in R2 by design. The Mac run "
               "covers this.")
        return r
    if not receipts:
        r.fail(f"no Short receipts in {SHORTS_DIR}/*.mp4.short.json - this "
               f"validator cannot see what it is meant to govern")
        return r
    tmp.mkdir(parents=True, exist_ok=True)
    for mp4, rec in receipts:
        src = ROOT / rec["source"]
        if not src.exists():
            r.fail_file(mp4.name, f"{mp4.name}: source {rec['source']} is gone")
            continue
        try:
            intervals = [{"i": int(seg["beat"]), "video_start": seg["source_start"],
                          "video_s": seg["seconds"]} for seg in rec.get("segments") or []]
            strip_free = SH.picture_credits(str(src), intervals) is not None
        except SH.RenderRecordUnreadable as e:
            r.fail_file(mp4.name, f"{mp4.name}: {e}")
            continue
        ch, by, bh = rec["source_crop_height"], rec["band_y"], rec["band_h"]
        top = SH.plate_top(rec["cap_lines"])
        plate = f"crop={SH.SRC_W}:{SH.SRC_H - SH.CAP.CAP_BOTTOM - top}:0:{top}"
        if ch > top:
            r.fail_file(mp4.name, f"{mp4.name}: crop keeps {ch} source rows but the "
                   f"{rec['cap_lines']}-line caption plate starts at row {top} - "
                   f"{ch - top} row(s) of burned caption reach the picture")
        for k, (t_short, t_src) in enumerate(_samples(rec)):
            removed = _frame(src, t_src, tmp / f"{mp4.stem}.{k}.cut.png", plate)
            removed_text = _ocr_words(ocr, removed).strip()
            if strip_free and removed_text:
                r.fail_file(mp4.name, f"{mp4.name}: unexpected burned text in strip-free master")
                continue
            if not strip_free and not removed_text:
                continue                 # legacy master not captioning; no evidence
            # Hash-bound strip-free masters must still pass the same pixel
            # comparison below. No OCR-only or receipt-only exemption.
            r.examined += 1
            s = np.asarray(Image.open(
                _frame(mp4, t_short, tmp / f"{mp4.stem}.{k}.short.png")
            ).convert("RGB")).astype(np.int16)[by:by + bh]
            # FRAME ALIGNMENT. `-ss` on two different encodes does not land on
            # the same instant: the Short's beats are concatenated on frame
            # boundaries, so its frame at t_short can be the master's frame one
            # or two away from t_src. On a static picture that is invisible; on
            # an animated counter (how-do-scientists-know-so-much-short2 @15.8s,
            # 2026-10-12: the master read 5,632 and the Short 5,555) the
            # mismatch outweighed the caption and a correct crop read 3.53 vs
            # 6.60. One frame earlier it read 1.43 vs 6.62. So EACH hypothesis
            # is scored at its best alignment over the same +/-FRAME_SLACK
            # master frames - the same freedom for both, so the relative test
            # is exactly as strict about the caption and no longer measures
            # the encoder's frame rounding.
            masters = [np.asarray(Image.open(
                _frame(src, max(0.0, t_src + j / SRC_FPS),
                       tmp / f"{mp4.stem}.{k}.src{j:+d}.png")
            ).convert("RGB")) for j in range(-FRAME_SLACK, FRAME_SLACK + 1)]

            def fit(rows):
                return min(float(np.abs(np.asarray(Image.fromarray(m[:rows])
                           .resize((SH.OUT_W, bh), Image.BICUBIC))
                           .astype(np.int16) - s).mean()) for m in masters)

            cropped, whole = fit(ch), fit(SH.SRC_H)
            if cropped * 2 >= whole:
                r.fail_file(mp4.name, f"{mp4.name} @{t_short:.1f}s: the band fits the UNCROPPED "
                       f"master about as well as the cropped one "
                       f"(cropped {cropped:.2f} vs whole {whole:.2f}) - the "
                       f"burned caption band was not removed")
    if r.examined == 0:
        r.fail("examined 0 captioned samples - every sampled master frame OCRed "
               "empty, so this validator proved nothing")
    r.note(f"{r.examined} captioned sample(s) across {len(receipts)} Short(s)")
    return r


# ------------------------------------------------------- REACH validators
#
# V16-V19 govern what a video looks like ON YOUTUBE after it is published, not
# what a script looks like before it is voiced. They are deliberately NOT part
# of `run_all`: that is the Monday gate in front of the render pipeline, and
# wiring post-publish state into it would let a lagging translation lane halt
# drafting and, through the breaker, publishing. A reach defect must never stop
# the channel shipping. They run as their own group:
#
#     .venv/bin/python loop/validate.py --reach
#
# Every one of them reads COMMITTED STATE rather than calling YouTube, so they
# run offline, in CI, and identically on both. The state files are only ever
# written by a lane that had an API answer in hand.

# Module-level so loop/tests/test_reach.py can point them at doctored copies
# and prove each validator FAILS on the broken state. A guard nobody has ever
# seen fail is a guard nobody knows works.
REACH_LOOP_DIR = ROOT / "loop"
REACH_STATE = ROOT / "loop" / "state"
CAPTIONS_STATE = REACH_STATE / "captions.json"
LOCALIZATIONS_STATE = REACH_STATE / "localizations.json"
UPLOAD_SRC = ROOT / "loop" / "upload.py"
REACH_CAPTIONS_DIR = ROOT / "captions"

CANONICAL_LANGUAGE = "en"
REACH_LANGUAGES = ["de", "es", "hi", "id", "pt-BR"]

# How long a caption gap may be excused by "the quota ran out today". The
# backfill is 450 units a video against a 10,000-unit day shared with uploads,
# so a few days is normal and a week is a stalled lane.
DEFER_GRACE_DAYS = 7


def _days_since(stamp: str | None) -> float | None:
    if not stamp:
        return None
    import datetime as _dt
    try:
        when = _dt.datetime.fromisoformat(stamp)
    except ValueError:
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=_dt.timezone.utc)
    return round((_dt.datetime.now(_dt.timezone.utc) - when).total_seconds()
                 / 86400, 1)


# A caption track must be on the video a full daily-lane cycle before it airs.
# 24h is that cycle plus margin: the reach lane runs once a day, so anything
# tighter cannot be met by the machinery that is supposed to meet it, and
# anything looser lets a video reach the public with no track and no warning.
_TRACK_DUE_HOURS = 24


def _airs_within(row: dict, hours: int) -> bool | None:
    """True if this row airs within `hours`, False if later, None if unknown.

    None means the ledger row carries no readable `scheduled_publish_at`, and
    an unreadable airdate is never an excuse: the caller treats it as due.
    """
    import datetime as _dt                                  # noqa: PLC0415
    stamp = row.get("scheduled_publish_at")
    if not stamp:
        return None
    try:
        when = _dt.datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
    except ValueError:
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=_dt.timezone.utc)
    now = _dt.datetime.now(_dt.timezone.utc)
    return when <= now + _dt.timedelta(hours=hours)


def _live_videos() -> list[dict]:
    sys.path.insert(0, str(ROOT / "loop"))
    import ytmeta                                        # noqa: PLC0415
    return ytmeta.live_videos()


def v16_caption_track() -> Result:
    """Every live video has an English caption track — or a named reason.

    The track is not a courtesy to readers. YouTube Studio: "English subtitles
    are the default source for auto-translation of subtitles and audio." No
    track means no auto-translated subtitles and no auto-dubbed audio, in any
    language.

    A video may be UNACCOUNTED only while the credential is missing
    youtube.force-ssl, which no lane can grant itself. The moment
    loop/state/captions.json records that the scope arrived, "blocked" stops
    being an acceptable answer and this fails — so the exemption cannot outlive
    the thing that justified it.
    """
    r = Result("V16 caption-track")
    state = read_json(CAPTIONS_STATE, default={"videos": {}, "blocked": {}})
    have_scope = bool(state.get("token_has_force_ssl"))
    deferred: list[str] = []
    escalated: list[str] = []
    before_air: list[str] = []
    # Identifiers another lane has ALREADY escalated to the owner, with an
    # issue number to prove it. See loop/held.py: this is not an exemption
    # list, it is yesterday's alarm, and it only ever contains things a human
    # has genuinely been told about.
    covered = _held.covering_hold(_stops_dir())
    for row in _live_videos():
        r.examined += 1
        vid, slug = row["video_id"], row["slug"]
        srt = Path(REACH_CAPTIONS_DIR) / f"{slug}.srt"
        if not srt.exists():
            hold = covered.get(slug)
            if hold:
                # The missing .srt is real and this validator is right about
                # it - but the upload lane already refused this episode, named
                # it, and opened issue #N about it hours ago. Failing here as
                # well is the same news in a second red mail. It goes red again
                # the moment that hold stops covering the slug, which happens
                # if the issue is closed or the lane stops raising it.
                escalated.append(
                    f"{slug}: captions/{slug}.srt does not exist — already "
                    f"escalated by the {hold.get('stage')} lane as "
                    f"[{hold.get('code')}] on "
                    f"{hold.get('first_reported_at')}, tracked by issue "
                    f"#{hold.get('issue')}")
                continue
            r.fail(f"{slug}: captions/{slug}.srt does not exist, so no track "
                   f"can ever be uploaded for it")
            continue
        rec = (state.get("videos") or {}).get(vid) or {}
        if rec.get("caption_id") and rec.get("track_kind") == "asr":
            # YouTube's own speech recognition, not our file. It is a track,
            # so a naive check passes; it is NOT the narration script, and the
            # channel's rule is that nothing invents text. Recorded as a real
            # track once, on 2026-09-02, which is why this is checked here and
            # not only in the lane.
            r.fail(f"{slug} ({vid}) has only YouTube's ASR track, not the "
                   f"timed .srt this repo generated — machine-transcribed "
                   f"text is not what this channel ships")
            continue
        if rec.get("caption_id"):
            continue
        blocked = (state.get("blocked") or {}).get(vid) or {}
        reason = blocked.get("reason")
        if reason == "CAPTIONS_SCOPE_MISSING" and not have_scope:
            r.note(f"{slug}: no track yet — blocked on the owner's force-ssl "
                   f"consent, .srt is ready")
            continue
        if reason == "QUOTA_DEFERRED":
            # captions.insert is 400 units, so a 15-video backfill spans days
            # by design. That is an acceptable reason for a gap TODAY and never
            # an acceptable reason for a permanent one, so the excuse expires.
            days = _days_since(blocked.get("since"))
            if days is not None and days <= DEFER_GRACE_DAYS:
                deferred.append(f"{slug}: deferred {days:.1f}d ago, .srt is "
                                f"ready ({vid})")
                continue
            r.fail(f"{slug} ({vid}) has been waiting for a caption track for "
                   f"{days if days is not None else '?'} day(s) on a "
                   f"QUOTA_DEFERRED excuse that expires at "
                   f"{DEFER_GRACE_DAYS}. The backfill has stalled — check "
                   f"whether the reach lane is running at all.")
            continue
        # NOT YET AIRED. `ytmeta.live_videos()` returns every row in the
        # ledger's `published` list, which since the cloud-upload lane began
        # scheduling includes videos uploaded PRIVATE with a publishAt weeks
        # away. Calling those "published with NO caption track" made this
        # validator red on the afternoon of every upload - CONFIRMED run
        # 34136862505, where xbmIX6n2OI8 was flagged four minutes after it was
        # uploaded private for 2026-09-28, an hour before the daily lane that
        # inserts the track next runs. Nothing was wrong.
        #
        # This is a DEADLINE, not a grace period, and it is stricter than what
        # it replaces: the track must be on the video a full lane cycle before
        # it airs. The moment `scheduled_publish_at` is inside 24 hours - and
        # of course the moment the video is actually public - a missing track
        # is a hard failure again, while there is still a day to fix it.
        due = _airs_within(row, hours=_TRACK_DUE_HOURS)
        if row.get("privacy") == "private" and due is False:
            before_air.append(
                f"{slug} ({vid}): no track yet, .srt is ready, and it does "
                f"not air until {row.get('scheduled_publish_at')} — the daily "
                f"reach lane inserts it before then, and this goes red if it "
                f"has not {_TRACK_DUE_HOURS}h before air")
            continue
        r.fail(f"{slug} ({vid}) is published with NO English caption track, so "
               f"YouTube cannot auto-translate its subtitles or audio"
               + (" — and the scope that used to excuse this is now granted"
                  if have_scope and blocked else ""))
    if escalated:
        r.named_stop(
            "CAPTION_SOURCE_HELD",
            f"{len(escalated)} of {r.examined} live video(s) have no "
            f"captions/<slug>.srt at all — a real gap, and one that only the "
            f"owner can close, because the .srt is derived from narration "
            f"audio that exists on her Mac and nowhere else. Every one of "
            f"them has ALREADY been named by the lane that found it first and "
            f"is tracked by an open issue, so this validator reports them "
            f"rather than raising a second alarm for the same fact. It fails "
            f"outright for any episode NOT covered by an open, issued hold.",
            items=escalated)
    if before_air:
        r.named_stop(
            "CAPTIONS_BEFORE_AIRDATE",
            f"{len(before_air)} of {r.examined} video(s) are uploaded PRIVATE "
            f"with a future airdate and have no caption track yet. Their .srt "
            f"files are ready and the daily reach lane inserts tracks in turn; "
            f"this stops being acceptable, and this validator goes red on its "
            f"own, {_TRACK_DUE_HOURS} hours before each one airs.",
            items=before_air)
    if deferred:
        r.named_stop(
            "CAPTIONS_QUOTA_DEFERRED",
            f"{len(deferred)} of {r.examined} live video(s) have no English "
            f"caption track YET because captions.insert costs "
            f"400 units against a day shared with the upload lane. Every one "
            f"of them has a checked, timed .srt on disk and a dated deferral "
            f"receipt, and the daily reach lane takes them in turn. This is "
            f"the backfill working as designed, not a gap — it stops being "
            f"acceptable, and this validator goes red on its own, "
            f"{DEFER_GRACE_DAYS} days after a video is FIRST deferred.",
            items=deferred)
    if r.examined == 0:
        r.fail("no live video in loop/state/ledger.json — this validator "
               "proved nothing")
    return r


def v17_localizations() -> Result:
    """Every live video carries all five localizations — or a named reason.

    Deliberately the SAME shape as V16, because the bug this fixes was the
    two being different. V16 has always read loop/state/captions.json's
    `blocked` map and stayed green on a video the lane had deliberately put
    off; V17 read only `videos` and had no way to express "put off" at all,
    so a video the localize lane had correctly deferred for quota was
    reported in the identical words as a video that had been published and
    forgotten. One of those needs a human at 10:00 and the other needs
    nobody, and the daily mail could not tell them apart.

    The excuse is bounded exactly as V16's is: `since` is the FIRST deferral
    and is never refreshed, so a stalled lane goes red by itself.

    And the airdate deadline is V16's, for the same reason and in the same
    words: a video uploaded PRIVATE for a date three weeks out is in the
    ledger's `published` list but is not published, and demanding five
    localizations on it within minutes of upload made this red on the
    afternoon of every upload. It is due 24 hours before it airs. Keeping the
    two validators the same shape is the entire point of this one's docstring
    and is not something to fix on one side only.
    """
    r = Result("V17 localizations")
    state = read_json(LOCALIZATIONS_STATE,
                      default={"videos": {}, "blocked": {}})
    deferred: list[str] = []
    before_air: list[str] = []
    for row in _live_videos():
        r.examined += 1
        vid, slug = row["video_id"], row["slug"]
        rec = (state.get("videos") or {}).get(vid) or {}
        got = sorted(rec.get("languages") or [])
        missing = [l for l in REACH_LANGUAGES if l not in got]
        if not missing:
            continue
        blocked = (state.get("blocked") or {}).get(vid) or {}
        if blocked.get("reason") == "QUOTA_DEFERRED":
            days = _days_since(blocked.get("since"))
            if days is not None and days <= DEFER_GRACE_DAYS:
                deferred.append(f"{slug}: deferred {days:.1f}d ago, missing "
                                f"{', '.join(missing)} ({vid})")
                continue
            r.fail(f"{slug} ({vid}) has been waiting for localizations for "
                   f"{days if days is not None else '?'} day(s) on a "
                   f"QUOTA_DEFERRED excuse that expires at "
                   f"{DEFER_GRACE_DAYS}. The lane has stalled — check whether "
                   f"the reach lane is running at all.")
            continue
        if (row.get("privacy") == "private"
                and _airs_within(row, hours=_TRACK_DUE_HOURS) is False):
            before_air.append(
                f"{slug} ({vid}): missing {', '.join(missing)}, and it does "
                f"not air until {row.get('scheduled_publish_at')}")
            continue
        # No localizations and NO STATED REASON. This is the case that must
        # stay red: it is exactly what _fQ3-YI63oQ looked like on 2026-09-03,
        # and it meant a published video nobody could find in five languages.
        r.fail(f"{slug} ({vid}) has no localized title/description for "
               f"{', '.join(missing)} and no recorded reason — it cannot be "
               f"found by a search in those languages")
    if before_air:
        r.named_stop(
            "LOCALIZE_BEFORE_AIRDATE",
            f"{len(before_air)} of {r.examined} video(s) are uploaded PRIVATE "
            f"with a future airdate and are not localized yet. The daily "
            f"localize lane takes them in turn; this validator goes red on "
            f"its own {_TRACK_DUE_HOURS} hours before each one airs, while "
            f"there is still a lane cycle left to fix it.",
            items=before_air)
    if deferred:
        r.named_stop(
            "LOCALIZE_QUOTA_DEFERRED",
            f"{len(deferred)} of {r.examined} live video(s) are not localized "
            f"YET because the day's YouTube allowance could not fund a "
            f"videos.update for them while keeping the upload lane's slot "
            f"back. Each carries a dated deferral receipt written by "
            f"loop/localize.py and the daily lane takes them in turn. This "
            f"validator goes red on its own {DEFER_GRACE_DAYS} days after a "
            f"video is FIRST deferred.",
            items=deferred)
    if r.examined == 0:
        r.fail("no live video in loop/state/ledger.json — this validator "
               "proved nothing")
    return r


def v18_default_language() -> Result:
    """`defaultLanguage` is set, and is exactly `en` everywhere.

    Two failures in one. Unset, and the API rejects localizations outright
    while Studio renders nothing but a "Set language" dropdown — the state all
    16 videos were in on 2026-09-02. Set inconsistently (`en` on some, `en-US`
    on others) and nothing anywhere reports it.
    """
    r = Result("V18 default-language")

    # the source of every future upload
    r.examined += 1
    src = Path(UPLOAD_SRC).read_text()
    payload = re.search(r"def build_payload.*?(?=\ndef )", src, re.S)
    body = payload.group(0) if payload else ""
    if f'"defaultLanguage": "{CANONICAL_LANGUAGE}"' not in body:
        r.fail(f'loop/upload.py build_payload does not set snippet.'
               f'defaultLanguage="{CANONICAL_LANGUAGE}", so every new upload '
               f'lands unable to hold localizations')
    # The VALUE, not the word: the surrounding comment names "en-US" precisely
    # to say it is wrong, and a naive substring search reads that as the bug.
    if re.search(r'"default(Audio)?Language"\s*:\s*"en-US"', body):
        r.fail('loop/upload.py build_payload sets a defaultLanguage of "en-US"; '
               'the canonical value for this channel is "en"')

    # the merge helper every write goes through
    r.examined += 1
    sys.path.insert(0, str(ROOT / "loop"))
    import ytmeta                                        # noqa: PLC0415
    if ytmeta.DEFAULT_LANGUAGE != CANONICAL_LANGUAGE:
        r.fail(f"loop/ytmeta.py DEFAULT_LANGUAGE is "
               f"{ytmeta.DEFAULT_LANGUAGE!r}, not {CANONICAL_LANGUAGE!r}")

    # and what actually shipped
    state = read_json(LOCALIZATIONS_STATE, default={"videos": {}})
    for vid, rec in (state.get("videos") or {}).items():
        r.examined += 1
        if rec.get("default_language") != CANONICAL_LANGUAGE:
            r.fail(f"{rec.get('slug', vid)} shipped with defaultLanguage="
                   f"{rec.get('default_language')!r}, not "
                   f"{CANONICAL_LANGUAGE!r}")
    if r.examined == 0:
        r.fail("examined nothing")
    return r


def v19_snippet_merge() -> Result:
    """No lane may send a partial snippet to videos.update.

    `videos.update` REPLACES the parts named in `part=`. A snippet-bearing
    update built from anything but the live snippet erases the title,
    description, tags and categoryId of a published video — fifteen of them
    here, in one loop, behind a 200 OK.

    Two proofs: no other module issues such a call, and the one helper that
    does refuses a snippet it cannot complete.
    """
    r = Result("V19 snippet-merge-safety")
    allowed = {"ytmeta.py"}
    for path in sorted(Path(REACH_LOOP_DIR).glob("*.py")):
        r.examined += 1
        text = path.read_text()
        for m in re.finditer(r"videos\?part=([A-Za-z,]+)", text):
            if "snippet" in m.group(1) and path.name not in allowed:
                r.fail(f"loop/{path.name} issues videos.update with "
                       f"part={m.group(1)} directly. Every snippet-bearing "
                       f"update must go through ytmeta.update_localizations, "
                       f"which merges onto the live snippet.")

    sys.path.insert(0, str(ROOT / "loop"))
    import ytmeta                                        # noqa: PLC0415

    # it refuses what it cannot complete
    for bad, why in ((None, "no snippet at all"),
                     ({}, "an empty snippet"),
                     ({"title": "x"}, "a snippet with no categoryId"),
                     ({"categoryId": "27"}, "a snippet with no title")):
        r.examined += 1
        try:
            ytmeta.merge_snippet(bad)
            r.fail(f"ytmeta.merge_snippet accepted {why} — it would have "
                   f"wiped a live video's metadata")
        except ytmeta.MergeRefused:
            pass
        except Exception as e:                            # noqa: BLE001
            r.fail(f"ytmeta.merge_snippet raised {type(e).__name__} rather "
                   f"than MergeRefused for {why}")

    # and it carries everything through
    r.examined += 1
    live = {"title": "Why is it dark?", "description": "Because.\nSources",
            "tags": ["deep sea", "ocean"], "categoryId": "27"}
    out = ytmeta.merge_snippet(dict(live))
    for k, v in live.items():
        if out.get(k) != v:
            r.fail(f"ytmeta.merge_snippet lost or changed {k!r}: "
                   f"{out.get(k)!r} != {v!r}")
    if out.get("defaultLanguage") != CANONICAL_LANGUAGE:
        r.fail(f"ytmeta.merge_snippet did not set defaultLanguage="
               f"{CANONICAL_LANGUAGE!r}")
    if r.examined == 0:
        r.fail("examined nothing")
    return r


ROTATION_START = "2026-10-13"     # cadence.rotation came into force


def v20_cadence_schedule() -> Result:
    """The cadence raise cannot disturb anything already scheduled — proven.

    THE FAILURE THIS EXISTS TO CATCH LOOKS EXACTLY LIKE SUCCESS. Fourteen
    episodes are uploaded, private and dated, running Sunday and Tuesday at
    10:00 Central gaplessly through 2026-10-20. A cadence change that re-dated,
    re-ordered or doubled up one of those slots would produce a perfectly
    healthy-looking log and a channel that published twice on a Sunday and went
    silent the following week. Nothing else in the repo would notice.

    So this validator does not assert a policy; it re-derives the schedule and
    compares:

      * **Every dated row keeps its date.** The slot allocator is re-run against
        the real ledger at the CURRENT cadence, and no slot it hands out may
        collide with, precede, or duplicate a date already on the calendar.
      * **The new slots continue the run rather than restarting it.** The first
        newly-allocated slot must fall strictly after the last existing one.
      * **The weekday ladders are long enough for the cadence** — long-form and
        Shorts both — because wrapping round would stack two videos on one
        morning and call it a cadence increase.
      * **No slot lands on a measured-weak day.** Wednesday and Thursday
        underperform for long-form, and no cadence the ceiling allows may reach
        them.
      * **The queue-depth guard actually governs the raise**, and refuses when
        the queue is empty rather than passing an empty loop.

    Hard-fails when it examines zero items.
    """
    r = Result("V20 cadence-schedule")
    sys.path.insert(0, str(ROOT / "loop"))
    import backfill                                      # noqa: PLC0415
    import cadence as C                                  # noqa: PLC0415
    import shorts_lane                                   # noqa: PLC0415
    import ledger as L                                   # noqa: PLC0415
    from datetime import datetime, timezone              # noqa: PLC0415

    per_week = C.effective()
    cfg = config()
    ceiling = int(cfg["cadence"].get("ceiling", 4))

    # ---- the ladders are long enough, and never reach a weak day --------
    # ---- THE ROTATION (owner decision 2026-10-13, cadence.rotation) ----
    # Replaces the old "never Wednesday or Thursday" ladder rule: the owner's
    # three-niche schedule uses every day but Sunday, one domain per day, one
    # long-form a day. Held here exactly as written in docs/CHANNEL-PLAN.md.
    r.examined += 1
    rot_days = backfill.rotation_days(cfg)
    rc = backfill.rotation(cfg)
    if 6 in rot_days:
        r.fail(f"the rotation maps Sunday to {rot_days[6]}; Sunday carries no "
               f"long-form slot (compilations later)")
    if len(rot_days) != per_week:
        r.fail(f"the rotation maps {len(rot_days)} weekday(s) but the cadence "
               f"is {per_week}/week - the pin and the rotation must move together")
    if int(rc.get("per_day", 0)) < 1:
        r.fail(f"rotation per_day is {rc.get('per_day')!r}; at least one")
    try:
        days = backfill.weekdays_for(ceiling)
        if set(days) != set(rot_days):
            r.fail(f"the publish weekdays {days} at the {ceiling}/week ceiling "
                   f"are not the rotation's {sorted(rot_days)}")
    except backfill.CadenceExceedsLadder as e:
        r.fail(f"the rotation cannot carry the {ceiling}/week ceiling: {e}")

    r.examined += 1
    shorts_week = C.shorts_effective()
    try:
        rungs = shorts_lane.slot_ladder(shorts_week)
        if len(set(rungs)) != len(rungs):
            r.fail(f"the Shorts evening ladder repeats a rung at "
                   f"{shorts_week}/week: two Shorts would share one slot")
        outside = sorted({h for _, h in rungs if not 18 <= h <= 21})
        if outside:
            r.fail(f"Shorts slot hour(s) {outside} fall outside the 18:00-21:00 "
                   f"evening peak; a Short on the long-form schedule lands in "
                   f"the worst part of its own day")
        if backfill.PUBLISH_HOUR_LOCAL in {h for _, h in rungs}:
            r.fail("a Shorts slot uses the long-form publish hour")
    except shorts_lane.ShortsCadenceExceedsLadder as e:
        r.fail(f"the Shorts ladder cannot carry {shorts_week}/week: {e}")

    # ---- nothing already dated may move -------------------------------
    tail = C.scheduled_tail()
    taken = {row["scheduled_publish_at"] for row in tail}
    led = L.load()

    # ---- ONE dated row per episode, never a Sunday, no date on a retired row
    # THE GAP (job 2, 2026-10-13): 02-how-deep-sea-creatures-survive-pressure
    # read as scheduled twice - Thu 22 Oct (nv-M6q8h-Lk) and Sun 25 Oct - and
    # this validator passed, because the Sunday row was a retired duplicate
    # (_fQ3-YI63oQ, private, publishAt cleared on the live API 5 Sep) that
    # still carried `scheduled_publish_at`, and every check below skips
    # retired rows. Any reader that does not (cadence.scheduled_tail itself
    # returns it) saw the episode twice and a Sunday slot taken. Now: a
    # retired/superseded row keeps its old date only as `schedule_was`; two
    # live dated rows for one slug fail; a Sunday date fails outright, held
    # or not (the rotation maps no Sunday slot - CHANNEL-PLAN.md).
    retired_ids = {x.get("video_id") for x in led["published"]
                   if x.get("retired_at") or x.get("schedule_cancelled_at")
                   or x.get("status") == "superseded_duplicate"}
    live_dated: dict[str, list[str]] = {}
    for row in tail:
        r.examined += 1
        when_l = row["when"].astimezone(backfill.PUBLISH_TZ)
        if row.get("video_id") in retired_ids:
            r.fail(f"{row['slug']} ({row.get('video_id')}) is retired or a "
                   f"superseded duplicate but still carries scheduled_publish_at "
                   f"{row['scheduled_publish_at']}; keep it as `schedule_was` "
                   f"so no reader sees the episode scheduled twice")
            continue
        if when_l.weekday() == 6:
            r.fail(f"{row['slug']} ({row.get('video_id')}) is dated "
                   f"{when_l:%a %d %b %H:%M %Z}; Sunday carries no long-form slot")
        live_dated.setdefault(row["slug"], []).append(
            f"{row.get('video_id')} {row['scheduled_publish_at']}")
    for slug_, rows_ in sorted(live_dated.items()):
        if len(rows_) > 1:
            r.fail(f"{slug_} is scheduled {len(rows_)} times ({'; '.join(rows_)}); "
                   f"one episode, one dated upload - the other is a superseded "
                   f"duplicate: private, no publishAt, status superseded_duplicate")
    if tail:
        last = tail[-1]["when"]
        # ONE ALLOCATION PER DOMAIN, ON ITS OWN DAYS. This block used to draw
        # from the whole ladder and require every new slot to fall after the
        # LAST dated episode. That was right while one domain held every
        # publish day and became wrong the moment a second was woven in on days
        # the first never uses: a materials Monday in September legitimately
        # precedes the last deep-sea Sunday in October, and the old rule read
        # the weave as the run being reopened.
        #
        # The protection it was really giving is kept and made STRONGER: no
        # allocated slot may collide with a dated one, no slot may go to two
        # domains, each domain's slots must land on its OWN days, the day-sets
        # must be disjoint, nothing may reach Wednesday or Thursday, and the
        # minimum lead time must hold so the owner can still watch an episode
        # through before it airs.
        cfg_now = config()
        try:
            split = backfill.domain_weekdays(cfg_now, per_week)
        except Exception as e:                             # noqa: BLE001
            split = {}
            r.examined += 1
            r.fail(f"domain_weekdays failed at {per_week}/week: {e}")

        live = {d: days for d, days in split.items() if days}
        r.examined += 1
        if not live:
            r.fail(f"no domain holds a publish day at {per_week}/week")
        seen_days: dict[int, str] = {}
        for d, days in live.items():
            for wd in days:
                r.examined += 1
                if wd in seen_days and seen_days[wd] != d:
                    r.fail(f"weekday {wd} is assigned to both {seen_days[wd]} "
                           f"and {d}; two domains sharing a publish day is how "
                           f"they double-book each other")
                seen_days[wd] = d
                if rot_days.get(wd) != d:
                    r.fail(f"{d} is assigned weekday {wd}, which the rotation "
                           f"gives to {rot_days.get(wd)!r}")

        allocated: set[str] = set()
        for d, days in live.items():
            fresh = backfill.schedule_for(led, max(2, per_week), per_week,
                                          domain=d)
            for when in fresh:
                r.examined += 1
                stamp = when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                if stamp in taken:
                    r.fail(f"the allocator handed {d} the slot {stamp}, which "
                           f"{[t['slug'] for t in tail if t['scheduled_publish_at'] == stamp]} "
                           f"already holds — a cadence change must never "
                           f"re-date or double-book a scheduled episode")
                if stamp in allocated:
                    r.fail(f"{stamp} was handed to two domains in one pass")
                allocated.add(stamp)
                wd = when.astimezone(backfill.PUBLISH_TZ).weekday()
                if wd not in days:
                    r.fail(f"{d} was given {stamp}, a weekday ({wd}) outside "
                           f"its own allocation {tuple(days)}")
                lead = (when - datetime.now(timezone.utc)).total_seconds() / 3600
                if lead < backfill.MIN_LEAD_HOURS - 1:
                    r.fail(f"{stamp} is only {lead:.1f}h away, inside the "
                           f"{backfill.MIN_LEAD_HOURS}h minimum lead — the "
                           f"owner cannot watch it through before it airs")
        # EVERY DATED, UNAIRED EPISODE SITS ON ITS OWN DOMAIN'S ROTATION DAY,
        # at a rotation slot time, at most per_day a day. Rows dated before
        # the rotation existed (ROTATION_START) that are off it are a HELD
        # stop until `loop/repackage.py reschedule` re-dates them; a row
        # dated since is a hard failure.
        import domains as _dm                              # noqa: PLC0415
        times = set(rc.get("slot_times_local") or [])
        per_day_seen: dict = {}
        off: list[str] = []
        retired_ = {x.get("video_id") for x in led["published"]
                    if x.get("retired_at") or x.get("schedule_cancelled_at")}
        for row in tail:
            if row.get("video_id") in retired_:
                continue                  # retired: private, schedule cleared
            r.examined += 1
            when = row["when"].astimezone(backfill.PUBLISH_TZ)
            dom_ = _dm.domain_of_slug(row["slug"]) or "deep-sea-ocean-science"
            per_day_seen[when.date()] = per_day_seen.get(when.date(), 0) + 1
            full = next((x for x in led["published"]
                         if x.get("video_id") == row.get("video_id")), {})
            if f"{when:%H:%M}" in times and (
                    rot_days.get(when.weekday()) == dom_
                    # an empty day given to a ready episode of another topic
                    # (backfill.schedule_slugs, 2 Nov 2026) - still a rotation
                    # day, never Sunday
                    or (full.get("borrowed_day") and rot_days.get(when.weekday()))):
                continue
            why = (f"{row['slug']} ({dom_}) is dated {when:%a %d %b %H:%M %Z}, "
                   f"not its rotation day/time")
            if (full.get("rescheduled_at") or full.get("uploaded_at") or "") < ROTATION_START:
                off.append(row["slug"])
            else:
                r.fail(why)
        for day_, n_ in per_day_seen.items():
            if n_ > int(rc.get("per_day", 1)):
                r.fail(f"{n_} long-form episodes are dated on {day_}; the "
                       f"rotation allows {rc.get('per_day', 1)} a day")
        if off:
            r.named_stop("OFF_ROTATION_RESCHEDULE_PENDING",
                         f"{len(off)} episode(s) dated before the rotation sit "
                         f"off it; `loop/repackage.py reschedule` re-dates them",
                         off)
        r.note(f"{len(tail)} episode(s) dated through {last:%Y-%m-%d}; "
               f"{len(live)} domain(s) allocating on disjoint days "
               f"{ {d: tuple(v) for d, v in live.items()} } at {per_week}/week")
    else:
        # No dated tail is legitimate only when the channel has none. Do NOT
        # let that pass silently as zero examined.
        r.examined += 1
        import breaker as _br                                # noqa: PLC0415
        if _br.longform_hold(committed=True):
            r.note("no dated tail: the owner's long-form hold is on "
                   f"({_br.longform_hold(committed=True).get('detail')})")
        else:
            # Historical private rows retain their original dates. Only an
            # active FUTURE row is evidence that the tail reader missed work.
            for row in led["published"]:
                stamp = row.get("scheduled_publish_at")
                if not stamp or row.get("withdrawn_at") or row.get("retired_at") or row.get("privacy") == "public":
                    continue
                try:
                    when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                    future = when > datetime.now(timezone.utc)
                except (ValueError, TypeError):
                    r.fail(f"{row.get('slug')}: unreadable schedule {stamp!r}")
                    continue
                if future:
                    r.fail("the ledger carries a future scheduled row but none resolved "
                           "as a future slot — the tail reader is not reaching what it governs")
        r.note("no episode is currently scheduled ahead")

    # ---- Shorts slots do not collide either ---------------------------
    sled = shorts_lane.load_ledger()
    s_taken = {row["scheduled_publish_at"] for row in sled["published"]
               if row.get("scheduled_publish_at")}
    for when in shorts_lane.schedule_for(sled, max(4, shorts_week)):
        r.examined += 1
        stamp = when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if stamp in s_taken:
            r.fail(f"the Shorts allocator handed out {stamp}, which a Short "
                   f"already holds")

    # ---- the queue-depth guard governs the raise ----------------------
    r.examined += 1
    src = (ROOT / "loop" / "cadence.py").read_text()
    seg = src.split("def effective")[1].split("\ndef ")[0]
    if "queue_supports" not in seg:
        r.fail("cadence.effective() does not consult queue_supports(); the "
               "cadence raise is ungated and would publish faster than the "
               "queue can refill")
    r.examined += 1
    ok, why = C.queue_supports(10_000)      # a cadence nothing could sustain
    if ok:
        r.fail("queue_supports() approved 10,000 videos a week — the "
               "queue-depth guard does not actually bound anything")
    if "floor" not in why and "ZERO" not in why:
        r.fail(f"the queue-depth refusal does not say why: {why!r}")

    if r.examined == 0:
        r.fail("examined ZERO cadence-schedule cases")
    return r


def v26_state_files_readable() -> Result:
    """Every committed loop/state/*.json parses, and carries no conflict marker.

    THE GAP THIS CLOSES. On 2026-09-03 (run 33783829147) a rebase conflict on
    loop/state/quota.json was committed to the working tree as a DIFF -- three
    lines of `<<<<<<<`, `=======`, `>>>>>>>` inside what every lane reads as
    JSON. Nothing in the repo looked at those files as a class, so the defect
    was found by the next lane crashing on it, several steps later, with a
    traceback that named neither the file nor git.

    bin/loop-stage.sh now aborts an unresolved rebase before it can leave that
    behind, which is the fix; this is the guard that proves the fix held. The
    two are deliberately different components -- a lane that stops producing
    corrupt state and a check that no corrupt state exists are not the same
    claim, and only the second one keeps being true after someone edits the
    first.
    """
    r = Result("V26 state-readable")
    state_dir = ROOT / "loop" / "state"
    for path in sorted(state_dir.rglob("*.json")):
        r.examined += 1
        try:
            text = path.read_text()
        except OSError as e:
            r.fail(f"loop/state/{path.relative_to(state_dir)} cannot be read: {e}")
            continue
        rel = path.relative_to(state_dir)
        marker = next((ln for ln in text.splitlines()
                       if ln.startswith(("<" * 7, "=" * 7, ">" * 7))), None)
        if marker is not None:
            r.fail(f"loop/state/{rel} contains a git conflict marker "
                   f"({marker[:12]!r}) — it is a diff, not JSON. Every lane "
                   f"that reads it will crash, and the lane that wrote it "
                   f"pushed a broken file to main.")
            continue
        try:
            json.loads(text)
        except json.JSONDecodeError as e:
            r.fail(f"loop/state/{rel} is not valid JSON: {e}")
    if r.examined == 0:
        r.fail("found no JSON under loop/state/ — this validator proved "
               "nothing, and loop/state/ is never legitimately empty in this "
               "repo")
    return r


def run_reach() -> tuple[bool, list[dict]]:
    """The post-publish reach validators. Separate from the render gate."""
    results = [v16_caption_track(), v17_localizations(),
               v18_default_language(), v19_snippet_merge(),
               v26_state_files_readable(), v41_discovery_metadata()]
    return all(r.ok for r in results), [r.as_dict() for r in results]


def probe(url: str, timeout: int = 20) -> tuple[int, str]:
    """Return (status_code, reason). 0 means the host could not be reached."""
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/125.0 Safari/537.36"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, "ok"
        except urllib.error.HTTPError as e:
            if e.code == 405 and method == "HEAD":
                continue          # some servers reject HEAD; retry with GET
            return e.code, "http error"
        except (urllib.error.URLError, socket.timeout, TimeoutError) as e:
            reason = getattr(e, "reason", e)
            if isinstance(reason, socket.gaierror):
                return 0, "DNS does not resolve - the domain does not exist"
            if method == "GET":
                return 0, f"{type(reason).__name__}"
        except Exception:
            if method == "GET":
                return 0, "unreachable"
    return 0, "unreachable"


# --------------------------------------------------- V21 no-boilerplate

_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


def spoken_parts(path) -> tuple[str, list[str]]:
    """spoken(), split by WHO is speaking: (narrated text, [HUMAN] lines).

    The same line filter as spoken() - headings, bullets and **Label:** lines
    are dropped - but a line carrying the [HUMAN] tag is returned on its own,
    tag stripped, instead of being folded into the narration. The tag in the
    SOURCE decides, never a text match: a narrated sentence that happens to
    echo a bank line is still narration.
    """
    return spoken_parts_of_text(Path(path).read_text())


def spoken_parts_of_text(body: str) -> tuple[str, list[str]]:
    """spoken_parts() over a script's TEXT rather than a path."""
    narrated, human = [], []
    for line in narration_of_text(body).split("\n"):
        s = line.strip()
        if not s or s.startswith("#") or s.startswith(("-", "*", "+")):
            continue
        if re.match(r"^\*\*[^*]+:\*\*", s):
            continue
        if "[HUMAN]" in s:
            human.append(re.sub(r"\s+", " ", s.replace("[HUMAN]", " ")).strip())
        else:
            narrated.append(s)
    return " ".join(narrated), human


def _aired_slugs(now=None) -> set[str]:
    """Slugs whose episode is already PUBLIC: in the ledger and either never
    scheduled or scheduled for a moment that has passed. A private upload
    dated for next month has not aired."""
    import datetime as _dt                                 # noqa: PLC0415
    now = now or _dt.datetime.now(_dt.timezone.utc)
    out = set()
    for row in ledger.load()["published"]:
        when = row.get("scheduled_publish_at")
        if when:
            try:
                at = _dt.datetime.fromisoformat(when.replace("Z", "+00:00"))
            except ValueError:
                continue
            if at > now:
                continue
        out.add(row["slug"])
    return out


def _long_sentences(narrated: str) -> list[str]:
    """The narrated sentences V21 judges: 8+ words, whitespace-normalised."""
    text = re.sub(r"\s+", " ", narrated).strip()
    return [s.strip() for s in _SENT_SPLIT.split(text)
            if len(s.strip().split()) >= 8]


def pending_promotions(items, scripts_dir=None) -> list[Path]:
    """The drafts this run is about to promote into scripts/.

    draft.promote_to_scripts() copies item["script"] to scripts/<slug>.md
    AFTER validate.run_all() passes, and never over an existing file. So a
    draft whose scripts/<slug>.md does not exist yet is exactly a script that
    will be live the moment the gate passes - and V21 must judge it now, at
    the gate, not a run later where nothing retries.
    """
    scripts_dir = Path(scripts_dir) if scripts_dir else ROOT / "scripts"
    out = []
    for it in items or []:
        src = it.get("script")
        slug = it.get("slug")
        if not src or not slug:
            continue
        src = Path(src) if Path(src).is_absolute() else ROOT / src
        if not src.exists() or (scripts_dir / f"{slug}.md").exists():
            continue
        if src.resolve().parent == scripts_dir.resolve():
            continue
        out.append(src)
    return out


def live_narration_index(exclude_slug=None, scripts_dir=None, drafts_dir=None,
                         live=None) -> dict[str, str]:
    """{8+-word narrated sentence: file} over everything V21 will judge.

    Live scripts in scripts/, plus live drafts in loop/drafts/ that have no
    scripts/ copy yet (they are promoted as-is). `exclude_slug` is the script
    being (re)written, which may share its own old sentences.
    """
    scripts_dir = Path(scripts_dir) if scripts_dir else ROOT / "scripts"
    drafts_dir = Path(drafts_dir) if drafts_dir else ROOT / "loop" / "drafts"
    if live is None:
        import batch_queue as _bq                          # noqa: PLC0415
        live = _bq.live_slugs()
    live = set(live)
    files = [p for p in sorted(scripts_dir.glob("*.md")) if p.stem in live]
    have = {p.stem for p in files}
    files += [p for p in sorted(drafts_dir.glob("*.md"))
              if p.stem in live and p.stem not in have]
    index: dict[str, str] = {}
    for p in files:
        if p.stem == exclude_slug:
            continue
        for sent in _long_sentences(spoken_parts(p)[0]):
            index.setdefault(sent, p.name)
    return index


def verbatim_repeat_problems(text: str, slug=None, index=None) -> list[str]:
    """V21's rule applied to a DRAFT's text, for loop/author.py's retry loop.

    The same rule, checked where the model can still rewrite the sentence.
    """
    index = live_narration_index(exclude_slug=slug) if index is None else index
    out = []
    for sent in _long_sentences(spoken_parts_of_text(text)[0]):
        if sent in index:
            out.append(f"narration repeats a sentence verbatim from "
                       f"{index[sent]} (V21 no-boilerplate): {sent[:100]!r} - "
                       f"say it in this topic's own words")
    return out


def v21_no_boilerplate(scripts_dir=None, aired=None, window=None,
                       live=None, items=None) -> Result:
    """No NARRATED sentence may be a verbatim repeat across two scripts, and no
    [HUMAN] line may sit in more unaired scripts than the POV rotation window.

    2026-09-03: ten of twenty scripts carried the identical sentence "The rest
    of this video follows that question through the actual environmental
    constraints described by NOAA, MBARI, Smithsonian, and Woods Hole sources
    in the companion article" - the only verbatim repeat in a 179-heading
    corpus where 169 headings are unique. It pointed at an off-platform
    article the viewer cannot click, and in five episodes it was not even
    true. That is exactly the "generic template / mass production" signal
    YouTube's 15 July 2025 inauthentic-content policy names.

    There was no single generator to patch - `author.py` does not emit this
    text, so the durable fix is this guard, not a template edit. Any narrated
    sentence of 8+ words that is byte-identical across two different scripts
    fails, before it ever reaches a render.

    2026-10-12, run 38272528658 (mon-draft): V21 stopped the Monday lane
    because how-deep-can-a-sperm-whale-go.md and
    what-lives-in-the-depths-of-the-ocean.md both carry the owner's interview
    line "[HUMAN] How do we know an animal behaves a certain way when we've
    seen it three times?". That is not generator boilerplate: [HUMAN] lines
    are verbatim from pov/pov-bank.json, and loop/pov_match.select() reuses a
    transferable line on purpose (least-recently-used, outside its rotation
    window). V21 and pov_match were contradicting each other. So:
      (1) lines TAGGED [HUMAN] in the source are exempt from the verbatim
          check - by the tag, never by text matching; narrated prose keeps
          the full 8-word rule;
      (2) so the exemption cannot become a loophole, the same [HUMAN] line in
          MORE unaired scripts than pov_match.rotation_window() fails. Aired
          = in the ledger and past its scheduled publish time.

    2026-10-13: 12-what-is-a-frilled-shark.md and 11-what-is-a-dumbo-octopus.md
    failed V21 on a shared sign-off the lengthen lane re-opened into both -
    and both are KILLED topics that will never render (the lane stopped
    touching dead topics in #216). V21's job is what reaches a render, so:
      (3) only LIVE scripts are judged - batch_queue.live_slugs(), the batch
          queue (the one notion of "renderable" that lengthen and the batch
          use) plus every aired episode. No second list. A dead script is
          reported by count, never silently dropped, and un-killing it puts it
          straight back in scope.

    2026-10-26, run 40311984912 (loop tests on bb13e6a, mon-draft W44): V21
    passed inside mon-draft, then failed on main one commit later.
    is-damascus-steel-better was validated while it sat in loop/drafts/ and
    promoted to scripts/ only AFTER run_all() passed - so V21, which globbed
    scripts/ alone, never saw it beside why-are-deep-sea-creatures-so-big.md,
    with which it shares "Here is what this evidence does not establish." So:
      (4) `items` - the run's queue rows - adds every draft the run is about
          to promote (pending_promotions()) to what is judged, at the gate;
      (5) loop/author.py applies verbatim_repeat_problems() inside its own
          retries, so a model that writes a stock sentence rewrites it there.

    Hard-fails when it examines zero scripts.
    """
    import pov_match as _pm                                # noqa: PLC0415
    r = Result("V21 no-boilerplate")
    scripts_dir = Path(scripts_dir) if scripts_dir else ROOT / "scripts"
    aired = _aired_slugs() if aired is None else set(aired)
    window = _pm.rotation_window() if window is None else window
    if live is None:
        import batch_queue as _bq                          # noqa: PLC0415
        live = _bq.live_slugs()
    live = set(live)
    seen: dict[str, str] = {}
    human_in: dict[str, list[str]] = {}
    dead: list[str] = []
    pending = pending_promotions(items, scripts_dir)
    if pending:
        r.note(f"{len(pending)} draft(s) judged before promotion: "
               f"{', '.join(p.name for p in pending)}")
    for p in sorted(scripts_dir.glob("*.md")) + pending:
        if p.stem not in live and p not in pending:
            dead.append(p.name)
            continue
        r.examined += 1
        narrated, human = spoken_parts(p)
        for sent in _long_sentences(narrated):
            words = sent.split()
            if sent in seen and seen[sent] != p.name:
                r.fail(f"{p.name} and {seen[sent]} share a verbatim narrated "
                       f"sentence ({len(words)} words): {sent[:100]!r}")
            else:
                seen.setdefault(sent, p.name)
        if p.stem not in aired:
            for line in set(human):
                human_in.setdefault(line, []).append(p.name)
    if dead:
        r.note(f"{len(dead)} dead-topic script(s) not judged - killed or "
               f"refused, never in the batch queue or the ledger, so they "
               f"never render: {', '.join(dead)}")
    if r.examined == 0:
        r.fail(f"no live scripts found in {scripts_dir}, so this examined "
               f"nothing.")
    for line, names in sorted(human_in.items()):
        if len(names) > window:
            r.fail(f"[HUMAN] line in {len(names)} unaired scripts, more than "
                   f"the {window}-video POV rotation window: {line[:80]!r} "
                   f"({', '.join(names[:5])}...)")
    return r


# ------------------------------------------- V23 chapters-yt-compliant

def v23_chapters_compliant() -> Result:
    """Every chapter list this repo would actually SEND to YouTube is legal.

    2026-09-02: `loop/upload.py` built its chapter list by regexing `##
    Chapters` out of the script and sending it as-is. Two defects: the
    timestamps are the script's ESTIMATE, not the render's real timing (ep08
    said 7:48 for a chapter the render actually reaches at 8:45), and 11 of 20
    scripts contained a sub-10-second "Title card" chapter — YouTube discards
    the ENTIRE list, not just the short entry, the moment one chapter is under
    10 seconds. `loop/upload.py:build_chapters()` now prefers
    `captions/<slug>.chapters.txt` (real timing) and falls back to a corrected
    derivation from the script that drops "Title card" and merges any
    remaining sub-10s gap. This validator proves the OUTPUT of that function
    is legal for every script in the repo, not just the code path that
    produces it.

    Hard-fails when it examines zero scripts.
    """
    r = Result("V23 chapters-yt-compliant")
    sys.path.insert(0, str(ROOT / "loop"))
    import upload as up                                   # noqa: PLC0415
    for p in sorted((ROOT / "scripts").glob("*.md")):
        r.examined += 1
        text = p.read_text(encoding="utf-8")
        chapters = up.build_chapters(p.stem, text)
        if not chapters:
            r.note(f"{p.name}: no ## Chapters section (nothing to check)")
            continue
        times = [up._parse_ts(c.split(" ", 1)[0]) for c in chapters]  # noqa: SLF001
        if times[0] != 0:
            r.fail(f"{p.name}: first chapter is not at 0:00 "
                   f"({chapters[0]!r}) — YouTube requires it")
        for a, b, label in zip(times, times[1:], (c.split(" ", 1)[1] for c in chapters)):
            if b - a < up.YT_MIN_CHAPTER_S:
                r.fail(f"{p.name}: {label!r} is only {b - a}s after the "
                       f"previous chapter — under the {up.YT_MIN_CHAPTER_S}s "
                       f"floor that makes YouTube discard the WHOLE list")
        if any(c.split(" ", 1)[1] == "Title card" for c in chapters):
            r.fail(f"{p.name}: chapter list still contains a bare 'Title "
                   f"card' entry")
    return r


# ------------------------------------------------- V24 render-duration-floor

def v24_render_duration_floor() -> Result:
    """No NEW render is under the owner's hard 10-minute floor.

    2026-09-03 decision: every episode from here exceeds 10 minutes, on
    RENDERED DURATION as well as narration word count — a word-count floor
    alone would not have caught the original defect, which was that a word
    count and a render can disagree once the wpm assumption feeding the word
    count is wrong. The existing 20 episodes (7.5-8.9 minutes, rendered
    2026-08-30, before this rule existed) are NOT re-rendered — that is the
    owner's decision, recorded in loop/config.json
    retention.runtime_floor_grandfathered by name, which is what lets this
    validator hold the line going forward without re-litigating the past.

    Exempt (examines zero, does not fail) when every render on disk is
    grandfathered — that is the honest state of a channel with no new
    long-form render yet, not a validator that cannot reach what it governs.
    Shorts are exempt outright: they never had a floor to begin with.
    """
    r = Result("V24 render-duration-floor")
    sys.path.insert(0, str(ROOT / "loop"))
    import durations as D                                 # noqa: PLC0415
    cfg = config()
    floor_min = float(cfg["retention"]["runtime_floor_minutes"])
    grandfathered = set(cfg["retention"]["runtime_floor_grandfathered"])
    any_new = False
    for p in sorted((ROOT / "renders").glob("*-final.mp4")) \
            if (ROOT / "renders").exists() else []:
        slug = p.name[:-len("-final.mp4")]
        if slug in grandfathered:
            continue
        any_new = True
        r.examined += 1
        secs = D.ffprobe_duration(p)
        if secs is None:
            r.fail(f"{slug}: could not read a duration from {p.name}")
            continue
        if secs < floor_min * 60:
            r.fail(f"{slug}: rendered {secs / 60:.2f} min, under the "
                   f"{floor_min}-minute hard floor")
    r.exempt = not any_new
    if r.exempt:
        r.note("every render on disk is grandfathered (predates the "
               "2026-09-03 floor) — nothing new to check yet")
    return r


def v25_domain_abstraction() -> Result:
    """HARD. No rendering path may reach a domain without a declared
    palette, structural device and source allowlist.

    2026-09-03, added when materials-and-manufacturing became a second
    published domain. Before this, `visuals/design.py` hardcoded the ocean
    palette as bare module constants and `loop/author.py` hardcoded the
    NOAA/MBARI source list — there was no domain concept for a validator to
    even check. This examines every domain the CHANNEL actually runs
    (`loop/config.json` `domains.allocation` — not the full 20-domain scored
    taxonomy, which includes niches nobody has decided to publish) and
    confirms three things hold for EACH one:

      1. `visuals/domains.py` declares a palette AND a structural device.
      2. `visuals/design.py`, imported as a subprocess with `HWK_DOMAIN` set
         to this domain, actually resolves to THAT domain's palette — not a
         silent fallback to deep sea's. This is the "no rendering path can
         reach a domain without..." half of the guard: it does not just read
         the registry, it proves the registry is actually wired to what
         renders a frame.
      3. `loop/domain_sources.py` declares a non-empty source allowlist.

    Hard-fails on zero domains examined — an empty `domains.allocation`
    would make this validator vacuously green, which is worse than not
    running it, per this repo's own Rule 0.
    """
    r = Result("V25 domain-abstraction")
    cfg = config()
    sys.path.insert(0, str(ROOT / "loop"))
    sys.path.insert(0, str(ROOT / "visuals"))
    import domains as loop_domains                        # noqa: PLC0415
    import domain_sources                                  # noqa: PLC0415
    active = list(loop_domains.config_domains(cfg)["allocation"])
    if not active:
        r.fail("loop/config.json domains.allocation is empty — no domain "
               "examined. This validator refuses to pass vacuously.")
        return r
    for name in active:
        r.examined += 1
        # 1. visuals/domains.py: palette + device declared.
        vis = subprocess.run(
            [PY, "-c",
             "import sys; sys.path.insert(0, 'visuals'); import domains as d; "
             f"d.require_declared({name!r})"],
            cwd=ROOT, capture_output=True, text=True)
        if vis.returncode != 0:
            r.fail(f"{name}: visuals/domains.py has no declared palette+device "
                   f"— {vis.stderr.strip().splitlines()[-1] if vis.stderr else 'error'}")
            continue
        # 2. visuals/design.py, imported for THIS domain via HWK_DOMAIN,
        #    resolves to this domain's own palette — proves the wiring, not
        #    just the registry.
        probe = subprocess.run(
            [PY, "-c",
             "import design; print(design.DOMAIN); print(design.INK)"],
            cwd=str(ROOT / "visuals"),
            env={**os.environ, "HWK_DOMAIN": name},
            capture_output=True, text=True)
        if probe.returncode != 0:
            r.fail(f"{name}: visuals/design.py failed to import under "
                   f"HWK_DOMAIN={name} — {probe.stderr.strip().splitlines()[-1] if probe.stderr else 'error'}")
            continue
        lines = probe.stdout.strip().splitlines()
        if not lines or lines[0] != name:
            r.fail(f"{name}: visuals/design.py resolved DOMAIN={lines[0] if lines else '?'} "
                   f"instead of {name} — a render for this domain would silently "
                   f"use the wrong palette")
            continue
        try:
            ink_seen = eval(lines[1])  # noqa: S307 -- our own stdout, a tuple literal
        except Exception:
            ink_seen = None
        # A fresh subprocess again, not an in-process import: `loop/domains.py`
        # is already cached in sys.modules under the name "domains" (imported
        # at the top of this file), and `visuals/domains.py` happens to share
        # that filename — an in-process `import domains` here would silently
        # return the WRONG module rather than raise, which is exactly the
        # kind of drift this validator exists to catch, not commit itself.
        expect = subprocess.run(
            [PY, "-c",
             f"import domains as d; print(tuple(d.palette({name!r})['INK']))"],
            cwd=str(ROOT / "visuals"), capture_output=True, text=True)
        expected_ink = None
        if expect.returncode == 0 and expect.stdout.strip():
            try:
                expected_ink = eval(expect.stdout.strip())  # noqa: S307
            except Exception:
                expected_ink = None
        if expected_ink is not None and ink_seen != expected_ink:
            r.fail(f"{name}: rendered INK {ink_seen} does not match the "
                   f"declared palette {expected_ink} — the registry and the "
                   f"renderer have drifted apart")
            continue
        # 3. loop/domain_sources.py: non-empty source allowlist.
        try:
            names = domain_sources.for_domain(name)
        except KeyError as e:
            r.fail(f"{name}: {e}")
            continue
        if not names:
            r.fail(f"{name}: loop/domain_sources.py allowlist is empty")
    return r


def v27_lanes_see_every_domain() -> Result:
    """Every lane that schedules or narrates must see EVERY domain's queue.

    RENUMBERED from V21 on 2026-09-04: main had already taken 21-26. The
    defect it guards is this repo's most persistent - a component reading
    `research/publish_order.json` by name, so a second domain's whole queue is
    invisible to it. It has now been found in six places: bin/batch-session.sh,
    bin/loop-stage.sh, cadence.publish_order() and three sites in
    loop/backfill.py, one of which only surfaced at runtime after a dry run
    had passed. The visible symptom was a runway reading "0 publishable
    episode(s) of 22 on disk" while eighteen scored, scripted and planned
    materials episodes sat on the shelf.

    Asserted BEHAVIOURALLY, not by grepping for the filename: a first attempt
    did grep loop/*.py and produced nine failures that were almost all
    docstring prose, and it would still have flagged cadence.PUBLISH_ORDER,
    which is legitimate - cadence reads the primary file for its staleness and
    shape checks and merges the rest on top. "Does this module name the file"
    is not the invariant. "Can it see a second domain" is.

    Hard-fails when it examines zero items.
    """
    r = Result("V27 lanes-see-domains")
    import json as _json                                   # noqa: PLC0415
    import importlib                                       # noqa: PLC0415

    files = sorted((ROOT / "research").glob("publish_order*.json"))
    r.examined += 1
    if not files:
        r.fail("no research/publish_order*.json files at all")
        return r

    # THE SHORTS LANE WAS THE HOLE. V27 asserted that cadence and backfill see
    # every domain and that no bin/*.sh names a single publish-order file, and
    # it never looked at loop/shorts_lane.py -- which read
    # research/publish_order.json by name. The result was a Shorts library of 51
    # on 2026-09-05, every one deep sea, while eleven rendered materials
    # episodes had none. A guard that governs three call sites out of four is
    # not a guard, so this checks the LANE'S OWN OUTPUT rather than its source.
    r.examined += 1
    try:
        import shorts_lane as _sl                          # noqa: PLC0415
        import domains as _dom                             # noqa: PLC0415
        # `have` is stubbed to True so this measures which slugs the lane can
        # SEE, not which have material cut on this particular machine.
        # SEEN, NOT PENDING. `pending()` excludes every episode whose Short is
        # already published, so a domain whose Shorts are all done - deep sea,
        # from 2026-09-14 - read as a domain the lane could not see, and the
        # breaker tripped on a finished job. What the lane can SEE is what it
        # iterates: its pending set plus the slugs its own ledger says are done.
        seen = {_dom.domain_of_slug(p_.slug)
                for p_ in _sl.pending(have=lambda *_a: True)}
        seen |= {_dom.domain_of_slug(r_["slug"])
                 for r_ in _sl.load_ledger()["published"]}
        seen.discard(None)
        alloc = set(_dom.allocation(config()))
        missing = alloc - seen
        # A domain with nothing published yet legitimately contributes nothing.
        started = {_dom.domain_of_slug(s) for s in _dom.by_slug()}
        missing &= started
        if missing:
            r.fail(f"loop/shorts_lane.py cannot see any episode in "
                   f"{', '.join(sorted(missing))}. It is reading one domain's "
                   f"publish order rather than every domain's, so that niche "
                   f"gets no Shorts at all.")
    except Exception as e:                                 # never mask the rest
        r.fail(f"could not ask loop/shorts_lane.py which domains it sees: {e}")

    # AND THE R2 SHELF. loop/r2.py:_publish_slugs() drives BOTH the render push
    # and the Shorts push, and read one file by name too -- so nothing from
    # materials had ever been shelved, and the two cloud lanes that publish
    # from R2 were structurally incapable of ever seeing that niche. Third
    # instance of this defect in one afternoon, which is why the check is now
    # per-module rather than per-symptom.
    r.examined += 1
    try:
        import r2 as _r2                                   # noqa: PLC0415
        import domains as _dom2                            # noqa: PLC0415
        seen2 = {_dom2.domain_of_slug(s) for s in _r2._publish_slugs()}
        seen2.discard(None)
        # A sample-gated domain has no script in scripts/ BY DESIGN (its
        # drafts wait in scripts/food/ until the owner clears the sample), so
        # the shelf cannot see it yet; it is held, not invisible.
        _c2 = config()
        gap = (set(_dom2.allocation(_c2)) - set(_dom2.sample_gated(_c2))
               - seen2)
        if gap:
            r.fail(f"loop/r2.py cannot shelve anything in "
                   f"{', '.join(sorted(gap))}. Both cloud lanes publish from "
                   f"R2, so that niche can never reach YouTube through them.")
    except Exception as e:
        r.fail(f"could not ask loop/r2.py which domains it shelves: {e}")

    per_file = {}
    for path in files:
        per_file[path.name] = {row.get("slug") for row in
                               (_json.loads(path.read_text()).get("queue") or [])
                               if row.get("slug")}

    # A ROW REFUSED ON READ WAS SEEN. Since 2026-09-25 (#127/#128)
    # batch_queue refuses a row that asks the same question as an episode
    # already made, or another channel's topic, and names every refusal in
    # refused_entries() with its reason. Such a row is absent from the merged
    # queue BY A DECISION, not because a lane reads one file by name - which
    # is the only thing this validator exists to catch. Without this, every
    # refusal read as a blind lane: V27 failed 20 times on 2026-09-26 over
    # rows the queue had correctly refused, and the next Monday would have
    # tripped the breaker on it. Each refused slug must still be NAMED with a
    # reason; a row that is merely missing still fails.
    try:
        import batch_queue as _bq_ref  # noqa: PLC0415 - every V27 probe imports lazily so one module that fails to import fails only its own probe
        refused_rows = _bq_ref.refused_entries()
    except Exception as e:  # noqa: BLE001 - reported as a V27 failure below; one broken probe must never mask the other validators
        refused_rows = []
        r.fail(f"loop/batch_queue.py could not list its refused rows: {e}")
    refused = set()
    for row in refused_rows:
        r.examined += 1
        if not row.get("slug") or not (row.get("why") or row.get("killed_by")):
            r.fail(f"a refused queue row carries no slug or no reason: "
                   f"{ {k: row.get(k) for k in ('slug', 'killed_by', 'why')} }")
            continue
        refused.add(row["slug"])
    per_file = {f: slugs - refused for f, slugs in per_file.items()}

    # ---- no bin/ script names a single publish-order file ----------------
    for sh in sorted((ROOT / "bin").glob("*.sh")):
        r.examined += 1
        bad = [n for n, line in enumerate(sh.read_text().splitlines(), 1)
               if "research/publish_order" in line
               and not line.lstrip().startswith("#")
               and "publish_order*" not in line]
        if bad:
            r.fail(f"{sh.name} line(s) {bad} name a single publish-order file; "
                   f"use loop/batch_queue.py or a publish_order*.json glob.")

    # ---- the merged queue is a superset of every file --------------------
    r.examined += 1
    try:
        import batch_queue                                 # noqa: PLC0415
        merged = set(batch_queue.queued_slugs())
        for fname, slugs in per_file.items():
            missing = slugs - merged
            if missing:
                r.fail(f"{fname}: {len(missing)} slug(s) absent from the merged "
                       f"queue, e.g. {sorted(missing)[:3]}")
    except Exception as e:                                 # noqa: BLE001
        r.fail(f"loop/batch_queue.py could not produce a merged queue: {e}")

    # ---- an empty glob must raise, not report an empty queue -------------
    r.examined += 1
    try:
        import batch_queue as _bq                          # noqa: PLC0415
        real = _bq.ROOT
        try:
            _bq.ROOT = ROOT / "loop" / "__no_such_root__"
            try:
                _bq.queued_slugs()
                r.fail("queued_slugs() returned normally with no publish-order "
                       "files; an empty queue must be distinguishable from a "
                       "missing one")
            except _bq.NoPublishOrder:
                pass
        finally:
            _bq.ROOT = real
    except Exception as e:                                 # noqa: BLE001
        r.fail(f"could not exercise the empty-glob guard: {e}")

    # ---- the SCHEDULING modules can actually see a second domain ---------
    r.examined += 1
    try:
        import cadence as _cad                             # noqa: PLC0415
        importlib.reload(_cad)
        # Visibility, not age, is judged here: read the ranking as of its own
        # generated_at. Its age is the runtime gate's job (cadence.publish_order
        # refuses a stale ranking at publish time; test_cadence_policy.py).
        _gen = _cad.order_generated_at(read_json(_cad.PUBLISH_ORDER, default={}))
        if _gen is None:
            seen = set(_cad.publish_order())
        else:
            with _cad.as_of(_gen):
                seen = set(_cad.publish_order())
        for fname, slugs in per_file.items():
            missing = slugs - seen
            if missing:
                r.fail(f"cadence.publish_order() cannot see {len(missing)} "
                       f"slug(s) from {fname}, e.g. {sorted(missing)[:3]}. "
                       f"Every runway and cadence decision would be made as "
                       f"though that domain's queue did not exist.")
    except Exception as e:                                 # noqa: BLE001
        r.fail(f"cadence.publish_order() raised: {e}")

    r.examined += 1
    try:
        import backfill as _bf                             # noqa: PLC0415
        importlib.reload(_bf)
        for fname, slugs in per_file.items():
            if not slugs:
                continue
            probe = sorted(slugs)[0]
            try:
                _bf.question_for(probe)
            except Exception:                              # noqa: BLE001
                r.fail(f"backfill.question_for({probe!r}) fails for a slug from "
                       f"{fname}. That question becomes the video title, so the "
                       f"upload would fail after the render was paid for.")
    except Exception as e:                                 # noqa: BLE001
        r.fail(f"backfill could not be exercised: {e}")
    return r


def v28_lane_interpreters() -> Result:
    """Each lane is invoked with the interpreter that lane's packages live in.

    THE FAILURE THIS CATCHES READS AS A BROKEN NARRATOR. Voice has had its own
    environment since the lane was built - bin/run-batch.sh calls
    .venv-tts/bin/python, because torch, chatterbox-tts and soundfile are ~1.3
    GB and have no business in the render venv. bin/batch-session.sh called
    `$PY voice/narrate_all.py`, i.e. the RENDER venv, and narration died on
    `ModuleNotFoundError: No module named 'soundfile'`. CLAUDE.md's first named
    trap is exactly this; it has now cost PIL twice, numpy once and soundfile
    once.

    Asserted from the SCRIPT TEXT, not the filesystem: this also runs in
    Actions, where no .venv-tts exists and never should.

    Hard-fails when it examines zero items.
    """
    r = Result("V28 lane-interpreters")
    import re as _re                                       # noqa: PLC0415

    RENDER_VENV = ".venv/bin/python"
    TTS_VENV = ".venv-tts/bin/python"

    for sh in sorted((ROOT / "bin").glob("*.sh")):
        body = sh.read_text()
        lines = [ln for ln in body.splitlines() if not ln.lstrip().startswith("#")]
        r.examined += 1

        varmap = {}
        for ln in lines:
            m = _re.match(r"\s*([A-Z_][A-Z0-9_]*)=(\S*/bin/python\S*)\s*$", ln)
            if m:
                varmap[m.group(1)] = m.group(2)

        def interp(ln):
            m = _re.search(r"(?:\$\{?([A-Z_][A-Z0-9_]*)\}?|(\S*/bin/python\S*))\s+"
                           r"(\S+\.py)", ln)
            if not m:
                return None, None
            name = varmap.get(m.group(1)) if m.group(1) else m.group(2)
            return name, m.group(3)

        for ln in lines:
            path, script = interp(ln)
            if not path or not script:
                continue
            if script.startswith("voice/") and path.endswith(RENDER_VENV):
                r.fail(f"{sh.name} runs {script} with {path}, the RENDER venv. "
                       f"Voice needs torch/chatterbox-tts/soundfile from "
                       f"{TTS_VENV}; this fails as ModuleNotFoundError and "
                       f"reads as a broken narrator.")
            if script.startswith("visuals/") and TTS_VENV in path:
                r.fail(f"{sh.name} runs {script} with {path}, the VOICE venv. "
                       f"Rendering needs PIL and numpy from {RENDER_VENV}.")

        pass

    # ---- no cloud lane may hardcode a venv interpreter -------------------
    # loop/score.py bound `PY = ROOT/".venv"/"bin"/"python"` and ran in
    # Actions, so `loop · Sat 06:00 · score` died every Saturday on
    # FileNotFoundError: .venv/bin/python - a scheduled lane failing not
    # because the ranking was wrong but because it was told to use a binary
    # that only exists on the Mac. The rule is narrow on purpose: a venv path
    # ASSIGNED TO A NAME and handed to subprocess is a bug; the same string
    # inside an unblock message is correct, because that instruction really is
    # for the Mac (see captions_lane.RECONSENT).
    for py in sorted((ROOT / "loop").glob("*.py")):
        if py.name == "validate.py":
            continue
        pybody = py.read_text()
        if "subprocess" not in pybody:
            continue
        r.examined += 1
        if _re.search(r"^\s*[A-Za-z_]+\s*=\s*[^#\n]*\.venv[/\"']", pybody, _re.M) \
           and "sys.executable" not in pybody:
            r.fail(f"loop/{py.name} binds a .venv interpreter and runs "
                   f"subprocess without any sys.executable fallback. That path "
                   f"exists on the Mac and nowhere else, so a scheduled run "
                   f"dies on FileNotFoundError. Resolve it the way "
                   f"loop/tests/run_all.py does.")

    for sh in sorted((ROOT / "bin").glob("*.sh")):
        lines = [ln for ln in sh.read_text().splitlines()
                 if not ln.lstrip().startswith("#")]
        body = sh.read_text()
        varmap = {}
        for ln in lines:
            m = _re.match(r"\s*([A-Z_][A-Z0-9_]*)=(\S*/bin/python\S*)\s*$", ln)
            if m:
                varmap[m.group(1)] = m.group(2)
        if any(ln for ln in lines if "voice/" in ln and ".py" in ln):
            if not any(TTS_VENV in v for v in varmap.values()) and TTS_VENV not in body:
                r.fail(f"{sh.name} runs a voice/ entrypoint but never names "
                       f"{TTS_VENV}. The two environments are separate and the "
                       f"script that drives voice must say so.")
    return r


def v29_material_image_rights() -> Result:
    """No picture reaches a frame without a verified public-domain record.

    HARD, unlike V6. V6 is soft because a missing bibliography line is a
    provenance-record gap and the pipeline still cannot speak a number it was
    not given. This is different in kind: a `material_image` beat puts somebody
    else's photograph on a monetised channel, and CLAUDE.md's one absolute
    imagery rule is that stripping or omitting attribution is the thing this
    pipeline may not do.

    Every material_image beat must resolve to a record with a non-empty
    credit_line, item_url, licence and sha256; the licence must be a
    public-domain or CC0 tag (CC-BY is NOT a public-domain dedication and this
    channel is monetised); the file must still hash to what was rights-checked;
    and the on-screen label must be non-empty, because CONTRACT.md rule 1 is
    that the picture is captioned with a word the viewer is hearing.

    Hard-fails when it examines zero items.
    """
    r = Result("V29 material-image rights")
    import hashlib as _h                                   # noqa: PLC0415

    beats = []
    for path in sorted((ROOT / "plans").glob("*.json")):
        try:
            plan = read_json(path)
        except Exception as e:                             # noqa: BLE001
            r.examined += 1
            r.fail(f"{path.name}: unreadable ({e})")
            continue
        for i, b in enumerate(plan):
            if b.get("segment") == "material_image":
                beats.append((path.name, i, b))

    if not beats:
        r.examined += 1
        r.fail("no material_image beat in any plan, so this validator proved "
               "nothing. Either the materials image lane never ran "
               "(visuals/plan_materials_images.py --all --apply) or the plans "
               "were regenerated over it; an empty loop must not pass.")
        return r

    man_path = ROOT / "channel" / "imagery" / "materials.json"
    if not man_path.exists():
        r.examined += 1
        r.fail(f"{len(beats)} material_image beat(s) reference a manifest that "
               f"does not exist: {man_path}. Every one raises at render, after "
               f"narration was paid for.")
        return r
    man = read_json(man_path)
    by_subject = {}
    for rec in man.get("index", []):
        by_subject.setdefault(rec["subject"], []).append(rec)

    PD_OK = ("public domain", "pd-", "cc0", "no restrictions")
    checked = set()
    for name, i, b in beats:
        r.examined += 1
        args = b.get("args") or {}
        subj = args.get("subject")
        recs = by_subject.get(subj)
        if not recs:
            r.fail(f"{name} beat {i}: subject {subj!r} has no verified record "
                   f"in materials.json; this raises at render.")
            continue
        rec = recs[(args.get("pick") or 0) % len(recs)]
        if not (args.get("label") or "").strip():
            r.fail(f"{name} beat {i}: no on-screen label. The picture must be "
                   f"captioned with a word the narration uses.")
        for field in ("credit_line", "item_url", "licence", "sha256", "local_file"):
            if not rec.get(field):
                r.fail(f"{name} beat {i} [{subj}]: record is missing {field!r} "
                       f"- it may not be shown.")
        lic = (rec.get("licence") or "").lower()
        if lic and not any(k in lic for k in PD_OK):
            r.fail(f"{name} beat {i} [{subj}]: licence is {rec['licence']!r}, "
                   f"which is not a public-domain dedication. This channel is "
                   f"monetised and CC-BY does not qualify.")
        lf = rec.get("local_file")
        if lf and lf not in checked:
            checked.add(lf)
            fp = ROOT / "channel" / "imagery" / lf
            if not fp.exists():
                r.fail(f"[{subj}] {lf} is not on disk")
            elif rec.get("sha256"):
                if _h.sha256(fp.read_bytes()).hexdigest() != rec["sha256"]:
                    r.fail(f"[{subj}] {lf} changed since it was rights-checked "
                           f"(sha256 differs); it may not be shown.")
    return r


def v30_cloud_visibility() -> Result:
    """Every file a lane runs must be TRACKED BY GIT, and so must its imports.

    THE DEFECT THIS EXISTS TO CATCH COST A WHOLE DAY on 2026-09-04, and it never
    once presented as itself. `visuals/footage.py`, `visuals/shorts.py` and
    `visuals/captions.py` existed only on the Mac. Nothing said so. What the
    cloud reported instead was five validators hard-failing on zero items, a
    tripped breaker, a Monday lane that had been red since 31 August, a CI suite
    quietly running nineteen files while the Mac ran twenty-one, and - once
    `assemble.py` was resolved against a copy that never had the local edits -
    a nightly render that would have died on an unrecognised argument after
    paying for narration. Six symptoms, one cause: a file the cloud could not
    see.

    "Check `git status` now and then" is not a fix. It is a habit, it is
    advisory, and it competes with everything else a person could look at. This
    is the deterministic form of the same intent - it derives what the cloud
    NEEDS from what the lanes actually invoke, and asserts git can see all of
    it.

    Two rules, both mechanical:

      A. **The import closure of every entrypoint is tracked.** An entrypoint is
         any `.py` named in `.github/workflows/*.yml` or `bin/*.sh` - the things
         a lane genuinely runs. From each, local imports are resolved against
         this repo's own directories and walked transitively. Every file
         reached must appear in `git ls-files`. Third-party and stdlib imports
         resolve to no local file and are ignored, so the rule needs no
         allowlist to stay quiet.

      B. **A tracked manifest's assets are tracked.** If a rights manifest is in
         git, the files it names must be too - that is exactly how
         `channel/imagery/materials.json` shipped while its twelve images did
         not, leaving V29 to report eleven beats whose file "is not on disk".
         The converse is deliberately NOT asserted: an UNTRACKED manifest means
         the whole subject is machine-local by design - the footage clips are
         hundreds of megabytes and belong on the Mac and in R2 - and V9-V15
         already handle that by going N/A.

         MACHINE-LOCAL BY DESIGN IS NOT MISSING. 2026-10-13: the food lane's
         channel/imagery/food_clips.json is tracked ON PURPOSE with its clips
         under the gitignored channel/imagery/clips/ ("Clips never enter git;
         the manifest and every sha256 do" - research/food_footage.py), and
         this rule failed all 50 rows. Git tracking is the wrong question for
         an asset .gitignore excludes by design; what makes such a manifest
         honest on a machine without the bytes is that each row PINS them. So
         an untracked asset that `git check-ignore` reports ignored must carry
         a 64-hex `sha256` (the bytes R2/the Mac must match); an untracked
         asset that is NOT ignored is still the materials.json defect and
         fails exactly as before.

    Hard-fails when it examines zero items.
    """
    r = Result("V30 cloud-visibility")
    import ast as _ast                                     # noqa: PLC0415
    import subprocess as _sp                               # noqa: PLC0415

    tracked = set(_sp.run(["git", "ls-files"], cwd=ROOT, capture_output=True,
                          text=True).stdout.split())
    r.examined += 1
    if not tracked:
        r.fail("`git ls-files` returned nothing, so this validator cannot tell "
               "tracked from untracked and proves nothing here.")
        return r

    # ---- collect entrypoints from what the lanes actually invoke ---------
    ref = re.compile(r"([a-z_][a-z_0-9]*/[a-z_0-9]+\.py)")
    entry: set[str] = set()
    # THE ROOT ITSELF MUST BE TRACKED, not only what it imports. This walked
    # bin/*.sh to find their Python entrypoints and never asked whether the
    # shell script was in git at all -- so it dutifully verified the import
    # closure of two scripts that existed on one Mac and nowhere else.
    # bin/loop-backfill-daily.sh is the lane that uploads finished videos to
    # YouTube every morning; it had never been committed, and a disk failure
    # would have taken it with no trace of what it did.
    roots: list[pathlib.Path] = []
    for d, pat in ((ROOT / ".github" / "workflows", "*.yml"), (ROOT / "bin", "*.sh")):
        for f in sorted(d.glob(pat)) if d.exists() else []:
            roots.append(f)
            entry |= set(ref.findall(f.read_text()))
    entry = {e for e in entry if (ROOT / e).exists()}

    for f in roots:
        rel = str(f.relative_to(ROOT))
        r.examined += 1
        if rel not in tracked:
            r.fail(f"{rel} is a lane entrypoint and is NOT tracked by git, so "
                   f"it exists on this machine and nowhere else. Whatever it "
                   f"does is unbacked-up, unreviewable, and invisible to every "
                   f"cloud runner.")

    r.examined += 1
    if not entry:
        r.fail("no entrypoint .py was found in .github/workflows or bin/, so "
               "the import closure covers nothing. A guard that examined "
               "nothing has failed, not passed.")
        return r

    # ---- walk local imports transitively --------------------------------
    search = ["loop", "visuals", "research", "auth", "voice", "tests", ""]

    def resolve(name: str) -> str | None:
        head = name.split(".")[0]
        for d in search:
            rel = f"{d}/{head}.py" if d else f"{head}.py"
            if (ROOT / rel).exists():
                return rel
        return None

    seen: set[str] = set()
    queue = list(entry)
    while queue:
        rel = queue.pop()
        if rel in seen:
            continue
        seen.add(rel)
        try:
            tree = _ast.parse((ROOT / rel).read_text())
        except Exception:                                  # noqa: BLE001
            continue                     # syntax is another validator's job
        for node in _ast.walk(tree):
            names = []
            if isinstance(node, _ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, _ast.ImportFrom) and node.module and not node.level:
                names = [node.module]
            for n in names:
                got = resolve(n)
                if got and got not in seen:
                    queue.append(got)

    for rel in sorted(seen):
        r.examined += 1
        if rel not in tracked:
            r.fail(f"{rel} is reachable from a lane this repo runs but is NOT "
                   f"tracked by git, so it does not exist for any cloud runner. "
                   f"Add it, or stop the lane depending on it.")

    # ---- a tracked manifest's assets must be tracked --------------------
    for rel in sorted(t for t in tracked if t.startswith("channel/")
                      and t.endswith(".json")):
        try:
            data = json.loads((ROOT / rel).read_text())
        except Exception:                                  # noqa: BLE001
            continue
        rows = []
        for key in ("index", "assets"):
            v = data.get(key) if isinstance(data, dict) else None
            if isinstance(v, list):
                rows += [x for x in v if isinstance(x, dict)]
        base = str(pathlib.PurePosixPath(rel).parent)
        untracked = []
        for row in rows:
            lf = row.get("local_file")
            if not lf:
                continue
            r.examined += 1
            asset = f"{base}/{lf}"
            if asset not in tracked:
                untracked.append((asset, lf, row))
        if not untracked:
            continue
        ignored = set(_sp.run(["git", "check-ignore", "--stdin"], cwd=ROOT,
                              input="\n".join(a for a, _, _ in untracked),
                              capture_output=True, text=True).stdout.split())
        pinned = 0
        for asset, lf, row in untracked:
            if asset not in ignored:
                r.fail(f"{rel} is tracked and names {lf}, which is not. A "
                       f"rights manifest in git whose asset is not in git is "
                       f"how eleven material_image beats reached the cloud "
                       f"with no file behind them.")
            elif not re.fullmatch(r"[0-9a-f]{64}", str(row.get("sha256", ""))):
                r.fail(f"{rel} names {lf}, which .gitignore keeps machine-"
                       f"local by design, but the row carries no 64-hex "
                       f"sha256 - so nothing pins the bytes a host without "
                       f"them must fetch, and a different file would pass.")
            else:
                pinned += 1
        if pinned:
            r.note(f"{rel}: {pinned} asset(s) machine-local by design "
                   f"(.gitignore), each pinned by sha256 in the manifest")
    return r


def v31_render_has_thumbnail() -> Result:
    """A finished render must carry the thumbnail that lets it be uploaded.

    backfill.local_assets() counts an episode as uploadable only when BOTH
    renders/<slug>-final.mp4 and channel/thumbnails/<slug>.jpg exist. Nothing
    asserted the second, and nothing built it. On 2026-09-05 that left NINE
    fully rendered episodes stuck: com.howweknow.backfill ran at 09:00 every
    morning, found "0 pending", and exited clean. Correct, silent, and useless
    - the whole backlog was waiting on a 200 KB JPEG nobody knew was missing.

    An episode that took ~1.2 hours of narration and a full render is the most
    expensive thing this pipeline makes. Letting one sit invisible behind a
    missing thumbnail is the costliest possible way to be quiet, so this makes
    it loud the same day rather than whenever someone next looks at the upload
    queue.

    Exempt when there are no renders at all - the MP4s live on the Mac and in
    R2, never in git, so a cloud runner has nothing to check. A renders/
    directory that HAS files and is missing a thumbnail still fails.
    """
    r = Result("V31 render-has-thumbnail")
    renders = sorted((ROOT / "renders").glob("*-final.mp4"))
    r.examined += 1
    if not renders:
        r.exempt = True
        r.note("no rendered MP4 on this machine; renders live on the Mac and "
               "in R2 by design. The Mac run covers this.")
        return r

    thumbs = ROOT / "channel" / "thumbnails"
    for mp4 in renders:
        slug = mp4.name[: -len("-final.mp4")]
        r.examined += 1
        if not (thumbs / f"{slug}.jpg").exists():
            r.fail(f"{slug} is rendered but has no "
                   f"channel/thumbnails/{slug}.jpg, so backfill will never "
                   f"count it as pending and it cannot be uploaded. Build it "
                   f"with visuals/thumbs_materials.py, or give its subject a "
                   f"verified public-domain image.")
    return r


def _bank_lines() -> list[dict]:
    try:
        return read_json(ROOT / "pov" / "pov-bank.json")["lines"]
    except Exception:                       # noqa: BLE001 - never break V32
        return []


def _dom_of(slug: str):
    try:
        import domains as _D                                # noqa: PLC0415
        return _D.domain_of_slug(slug, None)
    except Exception:                       # noqa: BLE001
        return None


def _human_beat(slug: str) -> str:
    """The [HUMAN] sentence as narrated, so the message names the actual claim.

    A validator that says "an untraced POV" and does not quote it makes the
    reader open the file to find out what is being asserted in her name.
    """
    try:
        import re as _re                                    # noqa: PLC0415
        t = (ROOT / "scripts" / f"{slug}.md").read_text()
        m = _re.search(r"\[HUMAN\]\s*(.+)", t)
        line = m.group(1).strip() if m else ""
        return (line[:160] + "...") if len(line) > 160 else line
    except Exception:                       # noqa: BLE001
        return ""


def v32_scheduled_pov_is_hers() -> Result:
    """Every SCHEDULED episode's Producer POV must trace to a line she said.

    V4 already checks POV - against `loop/render_queue.json`, which holds the
    two episodes THIS WEEK drafted. Nineteen are scheduled to air. The other
    seventeen were never examined, so V4 stayed green while three materials
    episodes sat on the calendar whose POV traces to nothing.

    WHAT THE RULE ACTUALLY IS, because a first attempt at this got it wrong and
    failed the entire catalogue. The bank is not the finished text. A POV line
    is MATCHED from `pov/pov-bank.json` and then given an editorial pass for
    the episode it sits in - the scripts say so themselves ("matched from POV
    BANK pov-046 before rewriting"). So the check is not whether the final
    sentence appears verbatim in the bank; it is whether the episode has an
    entry in `pov/pov-assignments.json` tracing it to a bank line at all.
    Sixteen scheduled episodes do. Three do not.

    loop/config.json states the reason those three cannot borrow one: entering
    a domain outside deep sea "requires a ~20 minute POV top-up interview
    before first publish, because tier:specific POV lines do not transfer."
    The `[HUMAN]` paragraph is the one beat where a person speaks as
    themselves. An unassigned line there is the channel asserting she said
    something she did not, in a domain she was never asked about.

    Two honest ways to clear it, neither of which a validator may do for her:
    she reads the line and it is recorded as hers, or the episode is re-cut
    without the beat.

    Hard-fails when it examines zero items.
    """
    r = Result("V32 scheduled-pov")
    import datetime as _dt                                 # noqa: PLC0415
    import ledger as _led                                  # noqa: PLC0415

    path = ROOT / "pov" / "pov-assignments.json"
    r.examined += 1
    if not path.exists():
        r.fail("pov/pov-assignments.json is missing, so no scheduled episode's "
               "POV can be traced to the owner's interview.")
        return r
    assigned = {a["video"] for a in read_json(path)["assignments"]}
    # AN ENTRY THAT IS WRONG IS NOT AN ENTRY. This validator asked only
    # whether a row EXISTS, so commit 581feec - three rows whose recorded tier
    # and line text both contradicted the bank - was "traced" as far as V32
    # could tell. The predicate lives in loop/pov_match.py so that this, the
    # pre-upload gate and select() itself all ask the identical question;
    # V40 below reports the same defects across the WHOLE file, including
    # episodes that have already aired and are past this one's horizon.
    import pov_match as _pov                                # noqa: PLC0415
    defective = _pov.defective_assignments()
    assigned -= set(defective)

    now = _dt.datetime.now(_dt.timezone.utc)
    pending = []
    for row in _led.load()["published"]:
        stamp = row.get("scheduled_publish_at")
        if not stamp or row.get("retired_at"):
            continue
        when = _dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if when > now:
            pending.append((row["slug"], row.get("video_id"), when))

    r.examined += 1
    if not pending:
        # THE OWNER'S LONG-FORM HOLD (2026-11-02) empties the calendar on
        # purpose. Only that named, visible reason passes; any other empty
        # calendar still fails.
        import breaker as _br                                # noqa: PLC0415
        hold = _br.longform_hold(committed=True)
        if hold:
            r.note(f"nothing dated ahead: the owner's long-form hold is on since "
                   f"{str(hold.get('since'))[:10]} ({hold.get('detail')})")
            return r
        # THE APPROVAL GATE EMPTIES IT TOO (18 Nov 2026): with
        # longform_owner_approval_required on and every approved cut already
        # out, nothing can be dated until she approves the next render. That
        # is her decision, not a defect, and loop/publish_floor.py emails her
        # the gap every day it lasts.
        drained = _br.longform_approvals_drained()
        if drained:
            r.note(f"nothing dated ahead: {drained} (publish_floor emails the gap)")
            return r
        # THE PEACE BE STILL FILL PAUSE (loop/pbs_pause.py; held until the fill
        # is done, her ruling 21 Nov 2026): nothing new is voiced or rendered,
        # so the dated run drains to zero on purpose. A corrupt record still
        # pauses and its line carries the named stop.
        import pbs_pause as _pb                              # noqa: PLC0415
        pause = _pb.repo_status()
        if pause["paused"]:
            r.note(f"nothing dated ahead: {pause['line']}")
            return r
        transition = _br.longform_dating_pending()
        if transition:
            r.named_stop("LONGFORM_DATING_PENDING",
                         "The hold was lifted within 48 hours; the next approved upload assigns dates. "
                         "POV remains checked before every upload.",
                         ["longform-calendar"])
            return r
        r.fail("no episode is scheduled ahead, so this examined nothing - "
               "either an empty calendar or a ledger it cannot read.")
        return r

    for slug, vid, when in sorted(pending, key=lambda x: x[2]):
        script = ROOT / "scripts" / f"{slug}.md"
        if not script.exists() or "[HUMAN]" not in script.read_text():
            continue                      # no POV beat is a different rule
        r.examined += 1
        if slug in defective:
            # AN ENTRY THAT IS WRONG IS NOT AN ENTRY - but it is also not a
            # MISSING one, and this validator's own rule is to say only what
            # it checked. "No entry" would send the reader to add a row that
            # is already there; the fix here is to correct the row.
            r.fail(f"{slug} airs {when:%Y-%m-%d} with an entry in "
                   f"pov/pov-assignments.json that this repo cannot honour, "
                   f"so its first-person beat still traces to nothing: "
                   + "; ".join(f"[{d['code']}] {d['why']}"
                               for d in defective[slug]))
            continue
        if slug not in assigned and (vid or "") not in assigned:
            # SAY WHY IT IS UNTRACED, AND DO NOT GUESS AT THE REASON. This
            # used to end "its domain has had no POV interview" - true when it
            # was written and STALE the next day: interview 3 landed on
            # 2026-09-05 (pov/answers-3.txt, Q11a-c) and put four
            # materials-and-manufacturing tier:specific lines in the bank
            # (pov-119..122). A failure message that asserts a reason it did
            # not check sends the reader after the wrong fix - here, after an
            # interview that already exists.
            #
            # The real and only claim this validator can make is the one it
            # actually tested: there is no entry. So it says that, names the
            # line, and reports whether the domain has bank lines to draw on.
            dom = _dom_of(slug)
            have = [l["id"] for l in _bank_lines()
                    if l.get("domain") == dom] if dom else []
            r.fail(f"{slug} airs {when:%Y-%m-%d} with a first-person Producer "
                   f"POV that has no entry in pov/pov-assignments.json, so "
                   f"nothing traces it to a line the owner said. Its [HUMAN] "
                   f"beat reads: {_human_beat(slug)!r}. Its domain "
                   f"({dom or 'unknown'}) has "
                   + (f"{len(have)} bank line(s) of its own ({', '.join(have)}) "
                      f"- but a bank line is not an assignment, and this "
                      f"episode is already rendered and uploaded, so the "
                      f"narrated words are the ones that need tracing, not a "
                      f"line that could have been chosen."
                      if have else
                      "no POV lines of its own, and config says tier-specific "
                      "lines do not transfer."))
    return r



def v40_pov_assignment_integrity() -> Result:
    """pov/pov-assignments.json must say only things pov/pov-bank.json agrees with.

    THE HOLE V32 LEFT. V32 asks whether a scheduled episode HAS an assignment.
    It never asked whether the assignment is right, and the file is otherwise
    trusted absolutely: `select()` returns a hand assignment without applying
    the domain rule `score()` applies to every other line, `untraced_pov()`
    counted mere presence as a trace, and `record_assignment()` appends to it
    unchecked.

    CONFIRMED, commit 581feec (2026-09-07): the owner's three approved
    materials lines were recorded under pov-102/103/104, ids that in the bank
    are tier:transferable lines with COMPLETELY DIFFERENT TEXT. Each row was
    wrong twice - a tier the bank contradicts, and a line the bank does not
    hold under that id - so the words that reached YouTube traced to nothing.
    Every presence check called those episodes traced. The one thing that
    caught it was a single hardcoded end-to-end case in
    loop/tests/test_pov_domains.py naming one slug; the same mistake on any of
    the other twenty-eight rows would have passed in silence.

    THE SCOPE IS THE FILE, NOT THE CALENDAR. V32 can only see episodes
    scheduled ahead, which is how three of these reached YouTube before
    anything noticed. This examines every row, including videos already
    public, because a wrong row is wrong whether or not the episode has aired.

    Hard-fails when it examines zero assignments: an empty or unreadable file
    is not a clean one.
    """
    r = Result("V40 pov-assignment-integrity")
    import pov_match as _pov                                # noqa: PLC0415

    path = ROOT / "pov" / "pov-assignments.json"
    if not path.exists():
        r.fail("pov/pov-assignments.json is missing, so nothing traces any "
               "episode's first-person beat to a line the owner said.")
        return r
    rows = read_json(path).get("assignments") or []
    r.examined = len(rows)

    by_video = {}
    for d in _pov.assignment_defects(rows=rows):
        by_video.setdefault(d["video"], []).append(d)
    for video in sorted(by_video):
        for d in by_video[video]:
            r.fail(f"[{d['code']}] {d['why']}")

    if r.examined == 0:
        r.fail("pov/pov-assignments.json lists ZERO assignments \u2014 this "
               "validator examined nothing, which is not the same as finding "
               "nothing wrong.")
        return r
    r.note(f"{r.examined} assignment(s) agree with pov/pov-bank.json on the "
           f"line, its tier and its domain, and no line is used twice")
    return r


def v71_queued_pov_traced(slugs=None) -> Result:
    """Every queued script's [HUMAN] beat traces to its plan AND to one bank
    line no other live episode speaks.

    THE HOLE V32 AND V40 LEFT. V32 looks only at episodes already scheduled
    on YouTube; V40 looks only at rows in pov/pov-assignments.json. A queued
    script whose line was never recorded is invisible to both. CONFIRMED
    2026-10-13: three queued scripts (how-are-microchips-designed,
    what-lives-in-mariana-trench, why-are-deep-sea-creatures-so-big) carried
    lines owned by other live episodes, unrecorded, and the first thing to
    notice was the Mac's POV repair stopping as POV_UNREPAIRABLE.

    Per queued, unpublished script with a [HUMAN] beat:
      1. it has a row in pov/pov-assignments.json;
      2. the beat speaks that row's bank line, verbatim (normalised);
      3. no other live episode is assigned the same bank id;
      4. a beat of the plan the batch will voice carries it - plans/<slug>.json,
         or planner.plan(script) while the episode is pending lengthen bind
         (its frozen plan is the OLD script's by design until the Mac binds).
         No plan yet is a note: the batch builds missing plans first.

    Examining zero is N/A(EMPTY:NO_QUEUED_HUMAN_BEAT) only when every queued
    slug is accounted for (published, no script yet, no beat) - e.g.
    2026-10-16, when the Mac backfill uploaded the last beat-carrying queued
    script and the six left had no script authored. An empty or unreadable
    queue still hard-fails (Result.nothing_to_examine).
    """
    r = Result("V71 queued-pov-traced")
    import batch_queue as _bq                               # noqa: PLC0415
    import ledger as _ledger                                # noqa: PLC0415
    import lengthen as _len                                 # noqa: PLC0415
    import pov_match as _pov                                # noqa: PLC0415
    import pov_repair as _rep                               # noqa: PLC0415

    published = {e["slug"] for e in _ledger.load()["published"]}
    hand = _pov.hand_assignments()
    bank = {l["id"]: l for l in _pov.bank()}
    live = _bq.live_slugs()
    # Every queued slug is accounted for: examined, or the reason it is out
    # of scope. nothing_to_examine() below refuses an empty account.
    out_of_scope: dict[str, str] = {}
    for slug in (slugs if slugs is not None else _bq.queued_slugs()):
        if slug in published:
            out_of_scope[slug] = "published (V32/V40 govern it)"
            continue
        if not (_rep.SCRIPTS / f"{slug}.md").exists():
            out_of_scope[slug] = "queued, no script authored yet"
            continue
        beat = _rep.human_beat(slug)
        if beat is None:
            out_of_scope[slug] = "script carries no [HUMAN] beat"
            continue
        r.examined += 1
        _para, said = beat
        row = hand.get(slug)
        if not row:
            r.fail(f"{slug}: its [HUMAN] beat has no row in "
                   f"pov/pov-assignments.json - run loop/pov_repair.py")
            continue
        line = bank.get(row.get("pov_id"))
        if line is None or _rep._norm(line["line"]) not in _rep._norm(said):
            r.fail(f"{slug}: its [HUMAN] beat does not speak "
                   f"{row.get('pov_id')}'s bank line, which is what its "
                   f"assignment records")
            continue
        others = sorted(v for v, a in hand.items()
                        if v != slug and v in live
                        and a.get("pov_id") == row["pov_id"])
        if others:
            r.fail(f"{slug}: {row['pov_id']} is also assigned to live "
                   f"episode(s) {', '.join(others)} - one POV per video")
        if _len.pending_bind(slug) is not None:
            sys.path.insert(0, str(ROOT / "visuals"))
            import planner as _planner                      # noqa: PLC0415
            plan = _planner.plan(str(_rep.SCRIPTS / f"{slug}.md"))
        else:
            pj = _rep.PLANS / f"{slug}.json"
            if not pj.exists():
                r.note(f"{slug}: no plan yet - the batch freezes one before "
                       f"it narrates")
                continue
            plan = read_json(pj)
        if _rep.plan_index(slug, said, plan) is None:
            r.fail(f"{slug}: no beat of the plan the batch will voice carries "
                   f"its [HUMAN] line - the script and plans/{slug}.json have "
                   f"diverged")
    if r.examined == 0:
        # Legitimately empty only when every queued slug is accounted for; an
        # empty queue (or an unreadable one) still hard-fails inside.
        r.nothing_to_examine(
            "NO_QUEUED_HUMAN_BEAT",
            "no queued, unpublished script carries a [HUMAN] beat",
            out_of_scope)
        return r
    r.note(f"examined {r.examined} queued [HUMAN] beat(s): each must trace to its plan and to "
           f"one bank line no other live episode speaks")
    return r


def v33_every_domain_is_harvested() -> Result:
    """Every domain holding a weekly slot must have something harvesting for it.

    The Saturday harvest lane kept its own hardcoded tuple of two harvesters,
    both deep sea. materials-and-manufacturing went live on 2026-09-03 with
    two of the four weekly slots, and the lane that grows the cleared imagery
    pool never learned the domain existed: research/imagery_materials.py was
    invoked by nothing at all, and neither was research/imagery_species.py.
    That is this repo's named defect "two components each keeping their own
    list with no link between them", and the symptom is silent - the pipeline
    degrades gracefully into an illustrated episode, so a domain publishing on
    an un-topped-up pool looks exactly like one publishing on a full one.

    The fix removed the second list: a harvester declares its own domain in a
    module-level HARVESTER dict, and the lane asks loop/config.json which
    domains are running. This asserts the join BEHAVIOURALLY - it runs the
    lane's own selection over the live allocation - rather than grepping for a
    filename, which would pass on a lane that finds the file and never runs it.

    Also asserts each selected harvester still contains the rights gate it
    declares, because the cheapest way to grow a thin pool is to widen the gate
    and that is the one change this pipeline may not make.

    Hard-fails when it examines zero items.
    """
    r = Result("V33 domain-harvesters")
    import footage_lane as _fl                             # noqa: PLC0415

    cfg = config()
    alloc = _fl.domains.allocation(cfg)
    r.examined += 1
    if not alloc:
        r.fail("loop/config.json has an empty domain allocation, so this "
               "examined nothing.")
        return r

    picked, uncovered = _fl.harvesters_for(cfg)
    for d in uncovered:
        r.examined += 1
        r.fail(f"{d} holds {alloc[d]} weekly slot(s) and no research/"
               f"imagery*.py declares a scheduled HARVESTER for it. Its "
               f"cleared imagery pool cannot grow, so every episode it "
               f"publishes beyond the existing pool is illustrated by default "
               f"rather than by decision.")

    for h in picked:
        r.examined += 1
        if not h.get("gate"):
            r.fail(f"{h['rel']} declares no rights gate. A harvester with no "
                   f"named gate cannot be checked for having lost it.")
            continue
        src = (ROOT / h["rel"]).read_text(encoding="utf-8")
        if h["gate"] not in src:
            r.fail(f"{h['rel']} declares gate {h['gate']}() and no longer "
                   f"contains it. Nothing harvested through it may be used.")
    return r


def v34_niche_lifecycle_is_acted_on() -> Result:
    """A retired niche must change the allocation, not just the report.

    loop/monthly.py computed `exhausted_domains` and `next_domain` every month
    from 2026-08 and wrote them into prose. Nothing read them. A domain could
    decay to an empty queue and keep its weekly slots indefinitely, in a report
    that named it as finished - the "runs but inert" class, one level up: the
    decision was made, correctly, and then discarded.

    Asserted BEHAVIOURALLY on a constructed month, because the live channel has
    no decayed domain and a validator that only checks the healthy case proves
    nothing. It builds evidence in which one allocated domain is measured past
    the floor and its queue is empty, and requires that:

      * domains.lifecycle() returns applied, retiring that domain;
      * the promoted domain is the next-ranked unused one in the taxonomy;
      * the new allocation still sums to cadence.ceiling, so slots_at() cannot
        raise on the split it produced;
      * monthly.review()'s allocation decision IS the lifecycle decision when
        one applies - a retirement outranks a one-slot move, because moving a
        slot between two domains is meaningless if one of them is finished.

    Hard-fails when it examines zero items.
    """
    r = Result("V34 niche-lifecycle")
    import domains as _dom                                 # noqa: PLC0415
    import monthly as _mon                                 # noqa: PLC0415

    cfg = config()
    alloc = _dom.allocation(cfg)
    r.examined += 1
    if len(alloc) < 1:
        r.fail("no allocated domain, so this examined nothing.")
        return r

    victim = sorted(alloc)[0]
    # RESULTS DECIDE (owner rule A, 2 Nov 2026): the constructed month has
    # every domain at the long-video floor and the victim scoring under half
    # the best - the only thing that may retire a domain now.
    need = _dom.results_rule(cfg)["min_long_videos"]
    ev = {d: {"measured": need, "videos": need, "views": 100, "avd_s": 200.0,
              "avp": 30.0, "judgeable": True, "score": 10.0} for d in alloc}
    ev[victim]["score"] = 1.0

    # A queue empty for `victim`, full for everyone else.
    real_depth = _dom.queue_depth
    real_ex = _dom.exhausted
    real_gaps = _dom.onboarding_gaps
    _dom.exhausted = lambda cfg, published=None: [victim]    # noqa: ARG005
    _dom.queue_depth = lambda: {d: (0 if d == victim else 20) for d in alloc}
    try:
        # A replacement nothing can run must NOT be promoted (1 Nov 2026:
        # space-astronomy was, and main went red): with every candidate
        # missing onboarding, the allocation is held under a named stop.
        _dom.onboarding_gaps = lambda name, c: ["planted gap"]  # noqa: ARG005
        held = _dom.lifecycle(cfg, ev)
        r.examined += 1
        if held.get("applied") or held.get("stop") != \
                "REPLACEMENT_NOT_ONBOARDED" or held.get("allocation") != alloc:
            r.fail(f"with no onboarded replacement the lifecycle did not hold "
                   f"the allocation under REPLACEMENT_NOT_ONBOARDED: "
                   f"applied={held.get('applied')} stop={held.get('stop')}")
        # The retirement itself, with the next-ranked domain onboarded.
        _dom.onboarding_gaps = lambda name, c: []          # noqa: ARG005
        d = _dom.lifecycle(cfg, ev)
        r.examined += 1
        if not d.get("applied"):
            r.fail(f"a domain at the {need}-video floor scoring under half the "
                   f"best did NOT produce a retirement: "
                   f"{d.get('stop') or d.get('why', '')[:160]}")
            return r
        r.examined += 1
        if d["retired"] != victim:
            r.fail(f"retired {d['retired']}, expected the decayed domain "
                   f"{victim}")
        r.examined += 1
        expected = _dom.next_unused(list(alloc))
        if d["promoted"] != expected:
            r.fail(f"promoted {d['promoted']}, expected the next-ranked unused "
                   f"domain {expected}")
        r.examined += 1
        # Since the rotation (2026-10-13) the allocation is the REGISTERED
        # rotation days: retirement keeps that total, and the rotation's
        # weekdays move with it - else domains.rotation_counts() raises and
        # takes the whole publishing lane down.
        if sum(d["allocation"].values()) != sum(alloc.values()):
            r.fail(f"the post-retirement allocation sums to "
                   f"{sum(d['allocation'].values())}, not the "
                   f"{sum(alloc.values())} registered rotation days it had.")
        try:
            moved = {**cfg, "cadence": {**cfg["cadence"], "rotation": {
                **(cfg["cadence"].get("rotation") or {}),
                "weekdays": _dom.rotation_after(cfg, d["allocation"])}},
                "domains": {**cfg["domains"], "allocation": d["allocation"]}}
            _dom.slots_at(moved, 2)
        except ValueError as e:
            r.fail(f"the post-retirement rotation disagrees with its "
                   f"allocation: {e}")
        r.examined += 1
        if victim in d["allocation"]:
            r.fail(f"{victim} was retired and still holds slots in the new "
                   f"allocation.")

        # And the review must USE it rather than compute it beside the
        # reallocation and then apply the reallocation.
        real_re = _dom.reallocate
        real_pd = _mon.per_domain
        _dom.reallocate = lambda cfg, per: {                # noqa: ARG005
            "applied": False, "allocation": alloc,
            "why": "SENTINEL: reallocate was used instead of the lifecycle"}
        _mon.per_domain = lambda rows, cfg: ev              # noqa: ARG005
        try:
            rev = _mon.review([], cfg, _mon.month_id())
        finally:
            _dom.reallocate = real_re
            _mon.per_domain = real_pd
        r.examined += 1
        if "SENTINEL" in str((rev.get("allocation") or {}).get("why", "")):
            r.fail("monthly.review() applied the reallocation while a "
                   "retirement was available. A slot move computed against "
                   "the pre-retirement split would be applied on top of a "
                   "split that no longer exists.")
        r.examined += 1
        if not (rev.get("lifecycle") or {}).get("applied"):
            r.fail("monthly.review() did not carry the lifecycle decision, so "
                   "the monthly report cannot say a domain was retired.")
    finally:
        _dom.queue_depth = real_depth
        _dom.exhausted = real_ex
        _dom.onboarding_gaps = real_gaps
    return r


def v35_digest_reaches_her() -> Result:
    """The weekly digest must render, and its delivery must be able to email.

    The owner's instruction is that the system decides and she is told at
    intervals. Before 2026-09-05 the only things that reached her were a NAMED
    STOP and the monthly review, so a healthy week was completely silent - the
    channel could run for a month without saying so.

    Two ways a weekly email quietly stops being one, and both are checked:

      * the digest renders EMPTY, or fails to render at all, and the workflow's
        `if: always()` delivery step posts a file that says nothing;
      * the week never reaches her. Since 1 Nov 2026 that is through Boss OS's
        "Spry Labs weekly" (the spry-weekly-summary artifact), not an @-mention
        on the issue: an un-mentioned issue emails nobody, so the hand-off is
        what must be present.

    Renders the digest for real rather than checking that the file exists,
    because a digest that raises is exactly the case the delivery step's
    `if: always()` would paper over.

    Hard-fails when it examines zero items.
    """
    r = Result("V35 weekly-digest")
    import datetime as _dt                                 # noqa: PLC0415
    import digest as _dig                                  # noqa: PLC0415

    wf = ROOT / ".github" / "workflows" / "loop-sun-digest.yml"
    r.examined += 1
    if not wf.exists():
        r.fail("there is no .github/workflows/loop-sun-digest.yml, so nothing "
               "delivers a weekly digest and a healthy week is silent.")
        return r
    src = wf.read_text(encoding="utf-8")

    r.examined += 1
    if "loop/digest.py" not in src:
        r.fail("the Sunday digest workflow does not run loop/digest.py.")

    # 1 Nov 2026 (owner): the digest reaches her inside Boss OS's ONE "Spry Labs
    # weekly" email, not as its own. So the issue must NOT @-mention her (that is
    # what made GitHub email it), and the week must still reach her: the verdict
    # is proven and uploaded as the `spry-weekly-summary` artifact Boss OS reads.
    # A digest with neither a mention nor the hand-off reaches nobody - that
    # silent week is still the failure this check exists for.
    r.examined += 1
    if "@seq23" in src:
        r.fail("the digest issue @-mentions the owner, which emails her a second "
               "time; the week goes to her in the Spry Labs weekly instead.")
    if ("loop/spry_weekly_summary.py --self-check" not in src
            or "name: spry-weekly-summary" not in src
            or "if-no-files-found: error" not in src):
        r.fail("the digest is not handed to Boss OS (spry_weekly_summary.py and the "
               "spry-weekly-summary artifact), so with no @-mention the week "
               "reaches nobody.")

    r.examined += 1
    if "schedule:" not in src or "* * 0" not in src:
        r.fail("the digest workflow has no weekly Sunday cron, so it only ever "
               "runs when someone remembers to dispatch it.")

    body, counts = _dig.render("V35-probe",
                               _dt.datetime.now(_dt.timezone.utc))
    r.examined += 1
    if len(body.splitlines()) < 12:
        r.fail(f"the digest rendered {len(body.splitlines())} line(s) - it is "
               f"not reporting anything.")
    # "## Next up" became "## The calendar" on 2026-09-14, when the digest
    # gained the sections she asked for: what went INTO the queue this week,
    # the pipeline's health, and every empty slot ahead - with the verdict in
    # the subject line. A digest without those is the old digest, which read
    # a week of nine unshipped episodes as healthy.
    for heading in ("## Aired this week", "## Queued this week",
                    "## Pipeline health", "## The calendar", "## Runway",
                    "## Named stops"):
        r.examined += 1
        if heading not in body:
            r.fail(f"the digest is missing its {heading!r} section.")
    r.examined += 1
    if not (counts["aired"] or counts["scheduled"] or counts["queued"]):
        r.fail("the digest read no episode, no schedule and no queue. Every "
               "source it reads would have to be empty at once for that to be "
               "true, so this is a read failure, not a quiet week.")
    return r



def v37_runtime_target_and_self_heal() -> Result:
    """The runtime target, its tolerance band, and the self-heal that enforces it.

    Owner decision 2026-09-05: aim for 12 minutes, tolerate 15% either side,
    and anything under 10 minutes SELF-HEALS. Four things have to stay true for
    that to be a rule rather than a sentence in a config file, and each one was
    false before it was written:

      * **The band's lower edge must sit above the hard floor.** 15% under 12 is
        10.2, above the 10-minute floor, so "inside the band" and "over the
        floor" cannot disagree. A target set AT the floor is what produced four
        episodes at 8.6-9.7 minutes: authored to 10.5 with a floor of 10, every
        one of them missed low and there was nowhere to land.
      * **One copy of the number.** loop/author.py carried
        RUNTIME_TARGET_MINUTES = 10.5 as a literal while loop/config.json said
        the same thing. Raising the config alone would have left drafting at
        10.5 for ever, which is the duplicated-constant defect that module's own
        docstring describes at length.
      * **Something must run the self-heal.** A stage nothing invokes is the
        "exists but nothing invokes it" class - which is exactly what
        research/imagery_materials.py was.
      * **Something must refuse to ship a short render.** V24 runs where the
        renders are, which is the Mac; the cloud drafting lane that trips the
        breaker cannot see renders/ and exempts itself. Before 2026-09-05 the
        floor was consulted by nothing on the upload path at all.

    Hard-fails when it examines zero items.
    """
    r = Result("V37 runtime-target")
    cfg = config()["retention"]

    r.examined += 1
    target = float(cfg.get("runtime_minutes", 0))
    if target <= 0:
        r.fail("loop/config.json retention.runtime_minutes is missing or zero.")
        return r

    r.examined += 1
    tol = float(cfg.get("runtime_tolerance_pct", 0))
    if tol <= 0:
        r.fail("retention.runtime_tolerance_pct is missing. Without a stated "
               "tolerance, 'about 12 minutes' has no edges and every episode "
               "is either exactly right or a defect.")
        return r

    floor = float(cfg["runtime_floor_minutes"])
    band_min = target * (1 - tol / 100)
    r.examined += 1
    if band_min < floor:
        r.fail(f"the tolerance band starts at {band_min:.2f} min, BELOW the "
               f"{floor} min hard floor. An episode could sit inside the "
               f"allowed band and under the floor at the same time, which "
               f"makes the two rules contradict each other. Raise "
               f"runtime_minutes or narrow runtime_tolerance_pct.")

    import author as _a                                    # noqa: PLC0415
    r.examined += 1
    if abs(_a.RUNTIME_TARGET_MINUTES - target) > 1e-6:
        r.fail(f"loop/author.py drafts to {_a.RUNTIME_TARGET_MINUTES} min while "
               f"loop/config.json says {target}. Scripts would be written to "
               f"the old number indefinitely and nothing would say so.")
    r.examined += 1
    if "RUNTIME_TARGET_MINUTES = 10" in (ROOT / "loop" / "author.py").read_text():
        r.fail("loop/author.py hardcodes a runtime target again. The number "
               "lives in loop/config.json; a second copy is how three call "
               "sites came to agree on a guess.")

    heal = ROOT / "loop" / "extend.py"
    r.examined += 1
    if not heal.exists():
        r.fail("loop/extend.py is missing, so nothing heals a short episode "
               "and the floor is a stop that waits for a person.")
        return r

    # AN INVOCATION, NOT A MENTION. A first version of this searched the raw
    # file for "loop/extend.py". Removing the actual call left the explanatory
    # comment above it AND a print() inside a heredoc that names the file, and
    # the check still passed - so it would have gone on asserting the self-heal
    # was wired long after it had been unwired. It now requires a line that
    # RUNS it.
    batch = (ROOT / "bin" / "batch-session.sh").read_text()
    r.examined += 1
    if not re.search(r"^\s*(\$PY|python3?|\S*/python)\s+loop/extend\.py",
                     batch, re.M):
        r.fail("no lane runs loop/extend.py. A self-heal nothing invokes is "
               "the 'exists but nothing invokes it' defect, and the floor goes "
               "back to being a stop.")
    # THE CHECK LIVES IN loop/render_gate.py NOW (2026-09-13), which runs V24
    # and HOLDS the failing slug rather than refusing the whole batch. So the
    # assertion is behavioural in two halves: the batch must go through the
    # gate, and the gate must really consult V24. Grepping the batch script for
    # the validator's name - what stood here - tripped the breaker on
    # 2026-09-14 the morning after the gate moved, for a check that had not
    # weakened but relocated.
    r.examined += 1
    gate_src = (ROOT / "loop" / "render_gate.py").read_text() \
        if (ROOT / "loop" / "render_gate.py").exists() else ""
    if "v24_render_duration_floor" not in gate_src:
        r.fail("loop/render_gate.py does not run V24. The runtime floor is "
               "consulted by no gate on the upload path.")
    r.examined += 1
    # An INVOCATION, not a mention: a comment naming the gate is not a gate.
    runs_gate = lambda src: bool(re.search(r"^[^#\n]*loop/render_gate\.py", src, re.M))  # noqa: E731
    if not runs_gate(batch) and "v24_render_duration_floor" not in batch:
        r.fail("bin/batch-session.sh does not check V24 before pushing to R2 "
               "(neither directly nor through loop/render_gate.py). V24 runs "
               "only where renders exist - this Mac - and the cloud lane "
               "exempts itself, so without this check nothing on the upload "
               "path consults the runtime floor at all.")
    r.examined += 1
    daily = (ROOT / "bin" / "loop-backfill-daily.sh").read_text()
    if not runs_gate(daily):
        r.fail("bin/loop-backfill-daily.sh does not go through loop/render_gate.py, "
               "so a render that fails V24 can be uploaded from the Mac directly.")

    # And the heal must be able to tell a short episode from one the narrator
    # is halfway through, which is the difference between healing and padding.
    import extend as _e                                    # noqa: PLC0415
    r.examined += 1
    src = heal.read_text()
    if "narration incomplete" not in src:
        r.fail("loop/extend.py does not distinguish an episode that is SHORT "
               "from one the narrator has not finished. Partial audio measures "
               "as a short episode - what-is-concrete-made-of read as 5.09 min "
               "on 1,678 words - and would be padded for no reason.")
    r.examined += 1
    t, bmin, f = _e.band()
    if (t, round(bmin, 2), f) != (target, round(band_min, 2), floor):
        r.fail(f"loop/extend.py computes a different band ({t}, {bmin:.2f}, "
               f"{f}) than loop/config.json states ({target}, "
               f"{band_min:.2f}, {floor}).")
    return r


def v38_no_duplicate_or_zombie_schedule() -> Result:
    """One live row per slug, and a retired video must hold no publish date.

    TWO WAYS THE SAME EPISODE AIRS TWICE, both found live on 2026-09-05 while
    answering the question "when does the last video go out".

    ONE. Two upload lanes write one ledger -- backfill on the Mac at 09:00 and
    cloud-upload at 09:00 CT. On 2026-09-03 both uploaded
    02-how-deep-sea-creatures-survive-pressure, three hours apart, and gave the
    two different video ids the SAME 2026-10-25 15:00 slot. Two identical
    videos would have gone public in the same minute. This had happened once
    before (the ledger counting 16 videos) and the arbitration did not hold.

    TWO. Retiring the duplicate did not fix it. `retire.py` set the video
    private and verified private -- and its publishAt survived untouched, so
    YouTube would have made it public on 25 October anyway. A retired video
    with a live publish date un-retires itself, seven weeks later, with nothing
    watching. Neither omitting publishAt nor sending an explicit null clears
    it; both return 200 and change nothing.

    Checked against the LEDGER, which is cheap and offline. The live API is
    where the second condition was proven, but a validator that needs OAuth
    cannot run in the cloud lane that matters.

    Hard-fails when it examines zero items.
    """
    r = Result("V38 no-duplicate-airing")
    import ledger as _led                                  # noqa: PLC0415

    rows = _led.load()["published"]
    r.examined += 1
    if not rows:
        r.fail("the ledger holds no published rows, so this examined nothing.")
        return r

    live = [x for x in rows if not x.get("retired_at")]
    by_slug: dict = {}
    for x in live:
        by_slug.setdefault(x["slug"], []).append(x)
    for slug, group in sorted(by_slug.items()):
        r.examined += 1
        if len(group) > 1:
            ids = ", ".join(str(g.get("video_id")) for g in group)
            when = {g.get("scheduled_publish_at") for g in group}
            r.fail(f"{slug} has {len(group)} live ledger rows ({ids}). Two "
                   f"upload lanes share this ledger; if they also share a "
                   f"slot ({', '.join(sorted(str(w) for w in when))}) the same "
                   f"episode airs twice in the same minute.")

    # A retired row must not still be holding a future slot.
    import datetime as _dt                                 # noqa: PLC0415
    now = _dt.datetime.now(_dt.timezone.utc)
    for x in rows:
        if not x.get("retired_at"):
            continue
        stamp = x.get("scheduled_publish_at")
        if not stamp:
            continue
        r.examined += 1
        when = _dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if when > now and not x.get("schedule_cancelled_at"):
            r.fail(f"{x['slug']} ({x.get('video_id')}) is retired and still "
                   f"records a publish date of {when:%Y-%m-%d %H:%M}Z. If that "
                   f"date is still set on YouTube the video makes itself "
                   f"public then, undoing the retirement. loop/retire.py now "
                   f"cancels the schedule; this row predates that or the "
                   f"cancellation failed.")

    # And the fix itself must still be in the module, since the API's behaviour
    # here is counter-intuitive enough to be "simplified" away later.
    r.examined += 1
    if "cancel_schedule" not in (ROOT / "loop" / "retire.py").read_text():
        r.fail("loop/retire.py no longer cancels a pending publishAt. Setting "
               "a video private does NOT clear its publish date - it goes "
               "public on that date anyway.")
    return r


def v39_queue_depth_is_remaining_not_scored() -> Result:
    """Queue depth must count what is LEFT, not everything ever scored.

    research/publish_order*.json is the SCORED list, not the remaining list --
    a slug stays in it after its episode is made, because that is where its
    score and its gate verdict live. Counting those as inventory double-counted
    the entire catalogue: on 2026-09-05 deep sea reported 16 queued topics and
    8.0 weeks of runway while every one of those 16 was already uploaded and
    dated. Its true remaining queue was ZERO.

    That is the worst possible direction for this particular number to be wrong
    in. `runway.warn_weeks` exists to say "you are running out" before it
    happens, and it could not see the end coming -- the guard would have stayed
    green until the last scheduled episode aired and the queue was simply
    empty. The same number feeds `domains.exhausted()`, so a decayed niche
    could never be detected either.

    Asserted behaviourally against the ledger: no slug that has been uploaded
    may be counted as remaining inventory.

    Hard-fails when it examines zero items.
    """
    r = Result("V39 queue-depth-remaining")
    import domains as _dom                                 # noqa: PLC0415
    import ledger as _led                                  # noqa: PLC0415

    published = {x["slug"] for x in _led.load()["published"]}
    r.examined += 1
    if not published:
        r.fail("the ledger holds no uploaded slugs, so this examined nothing.")
        return r

    remaining = _dom.queue_depth()
    scored = _dom.queue_depth(include_published=True)
    r.examined += 1
    if sum(remaining.values()) > sum(scored.values()):
        r.fail(f"remaining queue ({sum(remaining.values())}) exceeds the total "
               f"ever scored ({sum(scored.values())}), which is arithmetically "
               f"impossible.")

    # The real check: walk the files and confirm no published slug survives.
    # A slug counts once however many files carry it, exactly as
    # queue_depth() counts it.
    counted, seen_slugs = [], set()
    for path in _dom._publish_order_files():
        for row in (_dom._read(path).get("queue") or []):
            slug = row.get("slug")
            if not slug or slug in seen_slugs:
                continue
            seen_slugs.add(slug)
            if slug in published:
                counted.append(slug)
    # Rows loop/batch_queue.py refuses as the same question as one already
    # made or kept, or as naming another channel (2026-09-25), are not
    # inventory either: no lane can ever pick them. They leave the remaining
    # count exactly as a published slug does, and are asserted the same way.
    import batch_queue as _bq                              # noqa: PLC0415
    refused_by_dom: dict[str, int] = {}
    for row in _bq.refused_entries():
        slug = row["slug"]
        d = (_dom.domain_of_slug(slug) or row.get("domain")
             or _dom._read(_bq.ROOT / "research"
                           / row["_domain_file"]).get("domain"))
        if d in _dom.known():
            refused_by_dom[d] = refused_by_dom.get(d, 0) + 1
    r.note(f"{sum(refused_by_dom.values())} queued row(s) refused as a "
           f"repeated question or another channel's topic: {refused_by_dom}")
    r.examined += 1
    if not counted:
        r.note("no published slug appears in any publish-order file, so the "
               "double-count cannot occur here")
    # Those slugs exist in the files; they must NOT be in the depth. Exact
    # arithmetic per domain: scored = remaining + uploaded + refused.
    by_dom = {}
    for slug in counted:
        d = _dom.domain_of_slug(slug)
        if d:
            by_dom[d] = by_dom.get(d, 0) + 1
    for d in sorted(set(by_dom) | set(refused_by_dom)):
        n, x = by_dom.get(d, 0), refused_by_dom.get(d, 0)
        r.examined += 1
        if remaining.get(d, 0) + n + x != scored.get(d, 0):
            r.fail(f"{d}: {scored.get(d, 0)} scored minus {n} already "
                   f"uploaded minus {x} refused as a repeated question should "
                   f"leave {scored.get(d, 0) - n - x} remaining, but "
                   f"queue_depth() reports {remaining.get(d, 0)}. Something "
                   f"no lane can pick is being counted as inventory.")
    return r


def v41_discovery_metadata() -> Result:
    """Every allocated domain's tags and hashtags are DERIVED, not one list.

    Owner instruction, 2026-09-21: every video carried the same seven
    deep-sea tags and no hashtags — including the 18 materials episodes,
    tagged "marine biology". `loop/discovery.py` now derives both per
    episode, from `loop/config.json`'s `discovery` block plus the script's
    own subject and mined queries actually in its narration.

    Proved for EVERY allocated domain, on a real script of that domain,
    through the real builders — not by reading source text, the way V18
    checks `defaultLanguage`:

      * `loop/config.json` declares non-empty tags and hashtags for the
        domain, and for the channel.
      * `loop/upload.py:build_payload`'s tags carry at least one of this
        domain's own tags and NONE of any other allocated domain's — the
        exact shape of the bug this closes: a materials episode carrying
        "marine biology".
      * the description ends with a recognisable hashtag line of 1-60
        hashtags, in subject, domain, channel order up to HASHTAG_MAX (the
        subject is loop/discovery.subject_hashtags: one, or three for a
        "<Food>, <Food>, <Food>: What's Inside?" series title), and the
        domain's and channel's own hashtag are always on it.
      * the script is found wherever loop/domains.script_of() looks
        (domains.script_paths: scripts/*.md and scripts/food/*.md).
      * loop/tests/test_v41_every_domain_discoverable.py runs this at the
        merge gate and proves it fails on a stripped or script-less domain.
      * `loop/shorts_lane.py:build_payload` for the same episode carries
        "shorts" plus at least one of the domain's own tags.
      * the total tag length does not exceed `TAG_TOTAL_MAX`, and
        `loop/discovery.py` and `loop/upload.py` agree on what that limit is.

    And once, not per domain: `.github/workflows/loop-reach.yml` names
    `loop/tags_backfill.py`, so a future drift self-heals in the cloud
    rather than existing with nothing invoking it.

    Hard-fails when it examines zero allocated domains.
    """
    r = Result("V41 discovery-metadata")
    sys.path.insert(0, str(ROOT / "loop"))
    import discovery as _disc                              # noqa: PLC0415
    import shorts_lane as _sl                               # noqa: PLC0415
    import upload as _up                                    # noqa: PLC0415

    cfg = config()
    alloc = list(domains.allocation(cfg))
    r.examined += 1
    if not alloc:
        r.fail("loop/config.json domains.allocation names no domain — "
               "examined nothing")
        return r

    disc_cfg = cfg.get("discovery") or {}
    if not disc_cfg:
        r.fail("loop/config.json has no `discovery` block")
        return r

    r.examined += 1
    if not (disc_cfg.get("channel") or {}).get("tags"):
        r.fail("discovery.channel has no `tags`")
    if not (disc_cfg.get("channel") or {}).get("hashtags"):
        r.fail("discovery.channel has no `hashtags`")

    if _disc.TAG_TOTAL_MAX != _up.TAG_TOTAL_MAX:
        r.fail(f"loop/discovery.py TAG_TOTAL_MAX ({_disc.TAG_TOTAL_MAX}) != "
               f"loop/upload.py TAG_TOTAL_MAX ({_up.TAG_TOTAL_MAX}) — the "
               f"two must agree on YouTube's own tags-field limit")

    domain_tags = {}
    for name in alloc:
        r.examined += 1
        block = (disc_cfg.get("domains") or {}).get(name) or {}
        if not block.get("tags"):
            r.fail(f"{name}: discovery.domains has no `tags`")
        if not block.get("hashtags"):
            r.fail(f"{name}: discovery.domains has no `hashtags`")
        domain_tags[name] = set(block.get("tags") or [])

    # One real script per allocated domain — the first on disk that carries it,
    # walking every place loop/domains.script_of() resolves a slug (a food
    # episode lives under scripts/food/, 14 Oct 2026).
    script_of: dict[str, Path] = {}
    for p in domains.script_paths():
        d = domains.domain_of_script(p)
        if d in alloc and d not in script_of:
            script_of[d] = p

    for name in alloc:
        p = script_of.get(name)
        r.examined += 1
        if not p:
            r.fail(f"{name}: no script on disk carries this domain — its "
                   f"tags cannot be proved against a real payload")
            continue
        slug = p.stem
        question = slug.split("-", 1)[-1].replace("-", " ")
        item = {"slug": slug, "script": str(p.relative_to(ROOT)),
               "question": question}
        payload = _up.build_payload(item)
        tags = payload["snippet"]["tags"]
        tagset = set(tags)

        r.examined += 1
        if not (domain_tags[name] & tagset):
            r.fail(f"{name}: {slug}'s tags carry none of this domain's own "
                   f"tags {sorted(domain_tags[name])}")
        for other, other_tags in domain_tags.items():
            if other == name:
                continue
            leaked = other_tags & tagset
            if leaked:
                r.fail(f"{name}: {slug}'s tags carry {sorted(leaked)} from "
                       f"{other} — the exact shape of the bug this closes")

        r.examined += 1
        total_len = sum(len(t) + 1 for t in tags)
        if total_len > _disc.TAG_TOTAL_MAX:
            r.fail(f"{name}: {slug}'s total tag length {total_len} exceeds "
                   f"TAG_TOTAL_MAX ({_disc.TAG_TOTAL_MAX})")

        r.examined += 1
        desc = payload["snippet"]["description"]
        last_line = desc.split("\n")[-1] if desc else ""
        if not _disc.is_hashtag_line(last_line):
            r.fail(f"{name}: {slug}'s description does not end with a "
                   f"recognisable hashtag line")
        else:
            hts = last_line.split()
            if not (1 <= len(hts) <= 60):
                r.fail(f"{name}: {slug}'s hashtag line carries {len(hts)} "
                       f"hashtag(s), outside YouTube's 1-60")
            script_text = p.read_text(encoding="utf-8")
            # The subject leads: one hashtag, or the three of a "<Food>,
            # <Food>, <Food>: What's Inside?" series title (owner, 13 Oct
            # 2026) - loop/discovery.subject_hashtags, the builder's own.
            subject_hts = [h for h in _disc.subject_hashtags(slug, script_text)
                           if h]
            domain_ht = ((disc_cfg.get("domains") or {}).get(name) or {}) \
                .get("hashtags") or []
            channel_ht = (disc_cfg.get("channel") or {}).get("hashtags") or []
            want = []
            for h in [*subject_hts, *domain_ht, *channel_ht]:
                if h and h.lower() not in {w.lower() for w in want}:
                    want.append(h)
            want = want[:_disc.HASHTAG_MAX]
            if hts[:len(want)] != want:
                r.fail(f"{name}: {slug}'s hashtags are {hts[:len(want)]}, "
                       f"expected subject/domain/channel order {want} — "
                       f"the first three are the ones YouTube shows above "
                       f"the title")
            # Whatever the subject's width, the domain's and the channel's
            # own hashtag are on the line - never pushed off it.
            for must in (domain_ht[:1] + channel_ht[:1]):
                if must not in hts:
                    r.fail(f"{name}: {slug}'s hashtag line {hts} lacks "
                           f"{must} - the domain/channel hashtag was pushed "
                           f"off by the subject")

        r.examined += 1
        short_payload = _sl.build_payload(slug, question)
        short_tags = short_payload["snippet"]["tags"]
        if "shorts" not in short_tags:
            r.fail(f"{name}: shorts_lane.build_payload({slug!r}, ...) tags "
                   f"do not include 'shorts'")
        if not (domain_tags[name] & set(short_tags)):
            r.fail(f"{name}: shorts_lane.build_payload({slug!r}, ...) tags "
                   f"carry none of this domain's own tags")

    r.examined += 1
    workflow = ROOT / ".github" / "workflows" / "loop-reach.yml"
    if not workflow.exists() or "tags_backfill.py" not in workflow.read_text():
        r.fail("`.github/workflows/loop-reach.yml` does not name "
               "loop/tags_backfill.py — a future drift would never "
               "self-heal in the cloud")

    if r.examined == 0:
        r.fail("examined nothing")
    return r


def v43_queue_asks_distinct_questions(items) -> Result:
    """HARD. The publish queue, and every item this run hands the Mac, asks
    questions the channel has not already answered, once each, and names no
    other channel.

    2026-09-25. Week 2026-W39 picked "what lives in the depths of the ocean",
    "what lives in the deep" and "what lives in the sea" - one question three
    times, and all three already aired as episode 08, "What creatures live
    in the deep sea?". The materials queue held ten phrasings of "how are
    microchips made" (an episode already made), three naming another channel
    ("veritasium", "ted", "branch education"). loop/topic_identity.py is the
    rule; loop/batch_queue.py applies it on read. This checks the OUTCOME
    pairwise rather than re-running the filter, so it fails if the filter is
    removed, bypassed or reordered - not merely if it raises.

    Hard-fails when it examines zero queue rows.
    """
    r = Result("V43 distinct-questions")
    import batch_queue as _bq                              # noqa: PLC0415
    import topic_identity as T                             # noqa: PLC0415

    published = _bq._published_questions()
    anchors = [(q, T.question_key(q)) for q in published.values()]
    rows = [x for x in _bq.queued_entries() if x["slug"] not in published]
    subjects = [(f"queued {x['slug']}", x["slug"], _bq._question_of(x))
                for x in rows]
    for it in items or []:
        if it.get("slug") in published:
            continue
        subjects.append((f"this week's {it.get('slug')}", it.get("slug"),
                         it.get("question") or str(it.get("slug", ""))
                         .replace("-", " ")))
    r.examined += len(rows)
    if not rows:
        r.fail("the publish queue holds no unpublished row, so this examined "
               "nothing")
        return r
    # A chapter of a queued episode is that episode's work, not a second
    # question: the food author takes batch-made food scripts (still listed
    # in render_queue.json, held by the food contract) as an episode's parts
    # (2 Nov 2026: what-is-inside-butter-rice-meat vs its butter part).
    chapter_of = {T.question_key(pq): x["slug"] for x in rows
                  for pq in (x.get("first_video_parts") or [])}
    for i, (label, slug, q) in enumerate(subjects):
        r.examined += 1 if label.startswith("this week") else 0
        ch = T.names_other_channel(q)
        if ch:
            r.fail(f"{label} ({q!r}) names another channel: {ch}")
        key = T.question_key(q)
        hit = T.first_same(key, anchors)
        if hit:
            r.fail(f"{label} ({q!r}) repeats an episode already made, "
                   f"{hit[0]!r}: {hit[1]}")
        for label2, slug2, q2 in subjects[:i]:
            if slug2 == slug:
                continue                  # the same slug, queued and picked
            key2 = T.question_key(q2)
            if chapter_of.get(key) == slug2 or chapter_of.get(key2) == slug:
                continue                  # a chapter and its own episode
            why = T.why_same(key, key2)
            if why:
                r.fail(f"{label} ({q!r}) and {label2} ({q2!r}) are the same "
                       f"question: {why}")
    refused = _bq.refused_entries()
    r.note(f"{len(refused)} queued row(s) refused on read as a repeated "
           f"question or another channel's topic")
    return r


def v44_opening_payoff_first(items) -> Result:
    """HARD. Every script this run hands the Mac that was drafted under the
    opening rule (it carries `**Opening:** <variant>`, stamped by
    loop/author.py) says its answer inside the first 30 seconds, per
    loop/opening.py.problems(). Scripts drafted before the rule carry no
    marker and are exempt - published and pre-rule videos are never re-cut.

    2026-09-25: 6 of 10 measured videos lost the average viewer inside two
    minutes (loop/state/retention_finding.md). The author redrafts a buried
    answer inside its own retries; this is the same check one stage later,
    so a hand-edited or hand-written script cannot route around it.
    """
    r = Result("V44 opening-payoff-first")
    import opening as _op                                  # noqa: PLC0415
    marked = 0
    for it in items or []:
        r.examined += 1
        path = ROOT / it["script"]
        if not path.exists():
            r.fail(f"{it.get('slug')}: script {it['script']} does not exist")
            continue
        text = path.read_text(encoding="utf-8")
        m = _op.MARK_RE.search(text)
        if not m:
            continue
        marked += 1
        if m.group(1) not in _op.VARIANTS:
            r.fail(f"{it.get('slug')}: unknown opening variant {m.group(1)!r}")
            continue
        for p in _op.problems(text, m.group(1)):
            r.fail(f"{it.get('slug')}: {p}")
    if r.examined == 0:
        r.fail("examined nothing")
    elif marked == 0:
        r.note("every item predates the opening rule (no **Opening:** marker); "
               "nothing to hold to it this run")
    return r


def v45_nothing_waits_on_the_owner() -> Result:
    """HARD. Every stop kind is automated, a secret only she holds, or an
    error - and none asks her for a decision.

    Owner's rule, 2026-09-25, verbatim: "Nothing is supposed to wait on the
    owner." loop/stop_classes.py lists every stop kind the source can raise
    and every classified code; this fails on one with no class, an
    owner stop that names no credential/account/external service it holds,
    or decision wording in any policy text or stop message.

    Hard-fails when it examines zero stop kinds.
    """
    r = Result("V45 nothing-waits-on-owner")
    import stop_classes as _sc                             # noqa: PLC0415
    a = _sc.audit()
    r.examined += len(a["rows"])
    if not a["rows"]:
        r.fail("listed zero stop kinds")
        return r
    for p in a["problems"]:
        r.fail(p)
    r.note("stop kinds by class: " + ", ".join(
        f"{k} {v}" for k, v in sorted(a["counts"].items())))
    return r


def v74_nothing_paid_rule(root: Path | None = None) -> Result:
    """HARD. The model route cannot reach a paid model, and its models are the plan's.

    Owner policy, 2026-10-11, verbatim: "nothing should be paid ... cut the
    probes and make them free." Since 5 Dec 2026 the models come from her
    model plan (boss-os chains.json), read by the shared free reader
    (search-loop) that package.json pins. What this holds:
    `config/llm_routing.json` caps cost at 0, has no paid fallback, names
    plan kind 4 (public_bulk) and lists no model of its own; package.json
    pins search-loop to an exact release tag, never a branch.

    `root` is for negative proof on a scratch copy; it defaults to the repo.

    Hard-fails when it examines zero claims.
    """
    r = Result("V74 nothing-paid rule")
    base = Path(root) if root else ROOT
    # ---------------------------------------------------- the config
    cfg_path = base / "config" / "llm_routing.json"
    r.examined += 1
    if not cfg_path.exists():
        r.fail("no config/llm_routing.json")
        return r
    try:
        cfg = json.loads(cfg_path.read_text())
    except Exception as e:                                  # noqa: BLE001
        r.fail(f"config/llm_routing.json is unreadable: {e}")
        return r
    r.examined += 1
    if cfg.get("max_cost_usd") != 0:
        r.fail(f"max_cost_usd is {cfg.get('max_cost_usd')!r}, not 0")
    r.examined += 1
    if cfg.get("paid_fallback") is not False:
        r.fail(f"paid_fallback is {cfg.get('paid_fallback')!r}, not false")
    r.examined += 1
    if cfg.get("plan_kind") != 4:
        r.fail(f"plan_kind is {cfg.get('plan_kind')!r}, not 4 (public_bulk)")
    r.examined += 1
    own = [k for k in ("models", "gemini_route", "subscription_route",
                       "seeded_from_bench") if k in cfg]
    if own:
        r.fail(f"config/llm_routing.json lists {', '.join(own)}; the model "
               f"plan is the only model list")
    # ---------------------------------------------------- the reader pin
    r.examined += 1
    try:
        pin = json.loads((base / "package.json").read_text())[
            "dependencies"]["search-loop"]
    except Exception as e:                                  # noqa: BLE001
        r.fail(f"package.json does not pin search-loop: {e}")
        pin = ""
    if pin and not re.fullmatch(r"github:seq23/search-loop#v\d+\.\d+\.\d+", pin):
        r.fail(f"search-loop is pinned to {pin!r}, not an exact release tag")

    if r.examined == 0:
        r.fail("examined nothing")
    r.note(f"plan kind {cfg.get('plan_kind')}; search-loop {pin or 'unpinned'}; "
           f"max_cost_usd 0, no paid fallback")
    return r


def v42_authored_domain_is_allocated(items) -> Result:
    """HARD. No item this run hands to the Mac names a domain outside
    `loop/config.json` `domains.allocation`.

    2026-09-23 (domain-allocation gap, corrected scope). `loop/draft.py`'s
    `domains.allocation_gate()` now refuses to AUTHOR a topic outside
    `domains.allocation`, and `domains.row_domain()`'s result is threaded
    into every `author.draft(..., domain=...)` call so a generated script's
    own `**Domain:**` line can no longer default silently to deep sea
    (`author.DEFAULT_DOMAIN`) regardless of the topic — which is what
    happened to the four method-evidence/space scripts authored 2026-09-21
    (held in `loop/promotion_holds.json`, a separate, queue-shaped fix).

    This is the second half, guarding the OUTPUT rather than the call site:
    even a hand-authored script promoted straight into `scripts/`, or a
    future caller that bypasses the gate, cannot reach the Mac's render
    queue naming a domain with no publish slot, no
    `loop/domain_sources.py` allowlist and no `visuals/domains.py` palette.
    Every item must also carry a readable `**Domain:**` line at all — a
    script this validator cannot attribute to any domain cannot be proved
    against the allocation either, and is treated as a failure, not a pass.

    Hard-fails on zero items examined — this repo's Rule 0.
    """
    r = Result("V42 authored-domain-allocated")
    cfg = config()
    alloc = domains.allocation(cfg)
    for it in items:
        r.examined += 1
        script = it.get("script")
        p = ROOT / script if script else None
        dom = domains.domain_of_script(p) if p and p.exists() else None
        if dom is None:
            r.fail(f"{it['slug']}: {script or '<no script>'} carries no "
                   f"readable **Domain:** line — cannot be proved against "
                   f"domains.allocation")
        elif dom not in alloc:
            r.fail(f"{it['slug']}: domain {dom!r} is not in "
                   f"domains.allocation ({sorted(alloc)}) — no publish "
                   f"slot, no source allowlist and no palette for it")
    if r.examined == 0:
        r.fail("examined nothing")
    return r


# ------------------------------------------------------------------ runner

HANDOFF_STATE = REACH_STATE / "handoff.json"
PLAYLISTS_STATE = REACH_STATE / "playlists.json"
SHORTS_LEDGER_PATH = REACH_STATE / "shorts_ledger.json"
# A quota deferral recorded by the hand-off lane excuses a missing hand-off
# only while the lane is demonstrably still running: two days covers one
# missed run and the quota day it deferred into.
_HANDOFF_DEFERRAL_FRESH_H = 48


def v46_shorts_handoff() -> Result:
    """Every live Short hands its viewer to its live episode, and every live
    video is in its domain playlist — in the LEDGER-RECORDED state.

    Owner decision 2026-10-03: ~2,400 of the channel's 2,588 views came from
    34 Shorts; the 16 measured episodes had 149. A Short that does not point
    at its episode wastes the only traffic there is. loop/handoff.py writes
    the link, the comment, the Shorts block and the playlist rows and records
    each on the ledger row it served; this reads those rows.

    "Live" here is the ledger's airdate plus `handoff.HANDOFF_GRACE_H` hours:
    the lane runs twice a day and may have deferred a quota day, so a Short
    public for an hour is not yet a finding. A Short whose EPISODE is not yet
    live is correctly `pending` (thirty of the first 36 aired before their
    episode). A missing row that the lane recorded as deferred for quota in
    loop/state/handoff.json within the last two days is a NAMED STOP, green —
    the deferral is the lane working as designed. Everything else is a
    failure, and zero examined is a failure.
    """
    r = Result("V46 shorts-handoff")
    sys.path.insert(0, str(ROOT / "loop"))
    import handoff as _ho                                   # noqa: PLC0415
    import datetime as _dt                                  # noqa: PLC0415
    grace = -int(_ho.HANDOFF_GRACE_H)
    shorts = (read_json(SHORTS_LEDGER_PATH, default={"published": []})
              .get("published") or [])
    episodes = {row["slug"]: row for row in _live_videos()}
    hs = read_json(HANDOFF_STATE, default={})
    deferred: set[str] = set()
    last = hs.get("last_run_at")
    if last:
        try:
            age = (_dt.datetime.now(_dt.timezone.utc)
                   - _dt.datetime.fromisoformat(str(last).replace("Z", "+00:00")))
            if age <= _dt.timedelta(hours=_HANDOFF_DEFERRAL_FRESH_H):
                deferred = set(hs.get("deferred") or [])
        except ValueError:
            pass
    waiting: list[str] = []
    pl = (read_json(PLAYLISTS_STATE, default={}).get("playlists") or {})
    _cfg = config()
    _gated = domains.sample_gated(_cfg)
    for d in domains.allocation(_cfg):
        r.examined += 1
        if d in _gated:
            # Held behind its owner-review sample: no video, so no playlist
            # yet (loop/handoff.py creates it the first run after it clears).
            # A gated domain that already HAS one is not an error either.
            continue
        if not (pl.get(d) or {}).get("id"):
            if d in deferred:
                waiting.append(f"playlist:{d}")
            else:
                r.fail(f"no playlist recorded for domain {d} in "
                       f"loop/state/playlists.json — loop/handoff.py has not "
                       f"created it")

    def settled(row: dict) -> bool:
        return _airs_within(row, grace) is True

    for s in shorts:
        if not s.get("video_id") or s.get("held_by") or not settled(s):
            continue
        ep = episodes.get(s["slug"])
        r.examined += 1
        if not ep:
            r.note(f"{s['slug']}: Short {s['video_id']} has no episode in the "
                   f"ledger; nothing to hand off to")
            continue
        if settled(ep) and s.get("handoff") != "done":
            if s["video_id"] in deferred:
                waiting.append(s["video_id"])
            else:
                r.fail(f"{s['slug']}: Short {s['video_id']} and episode "
                       f"{ep['video_id']} have both been live more than "
                       f"{-grace}h and the Short's description does not open "
                       f"with the episode link (ledger handoff="
                       f"{s.get('handoff')!r})")
        if not s.get("playlist_item_id"):
            if s["video_id"] in deferred:
                waiting.append(s["video_id"])
            else:
                r.fail(f"{s['slug']}: Short {s['video_id']} is live and not in "
                       f"its domain playlist")
    for ep in episodes.values():
        if not settled(ep):
            continue
        r.examined += 1
        if not ep.get("playlist_item_id"):
            if ep["video_id"] in deferred:
                waiting.append(ep["video_id"])
            else:
                r.fail(f"{ep['slug']}: episode {ep['video_id']} is live and not "
                       f"in its domain playlist")
    if waiting:
        r.named_stop("HANDOFF_AWAITING_QUOTA",
                     f"{len(set(waiting))} item(s) deferred by loop/handoff.py "
                     f"for quota at {last}; done on its next run",
                     sorted(set(waiting)))
    if r.examined == 0:
        r.fail("examined nothing: no live Short, no live episode and no "
               "allocated domain — this validator cannot reach what it governs")
    return r


# ===================================================== the repackage job (1 of 3)
# Owner decisions 12-13 Oct 2026. V47 title formula, V48 thumbnail contract,
# V44 (above) carries the stake-then-payoff hook, V49 the ten-minute splice,
# V50 the repackage lane's state. Each examines real state AND a built-in
# self-check, so none can pass on an empty loop.

def v47_longform_title(items) -> Result:
    """HARD. No long-form title ships that fails loop/longform_title.py.

    * every ledger row uploaded from longform_title.RULE_START carries the
      title it went up with, and that title passes the formula and its truth
      guard against today's script;
    * every titles.json proposal marked checks_passed still passes (a script
      edit can make a title untrue; an applied one is then a live defect);
    * every queue item without a passing title is a HELD named stop
      (TITLE_PENDING): the upload lane holds it, the daily proposer fills it.
    Self-check: a "how we know" title and an invented figure are refused.
    """
    r = Result("V47 longform-title")
    import longform_title as _lt                           # noqa: PLC0415
    import ledger as _led                                  # noqa: PLC0415
    r.examined += 1
    probe = ("# what is the midnight zone\n\n## Direct-answer lock\n\nAt "
             "1,000 meters the last sunlight is gone.\n\n## Narration\n\n"
             "No sunlight reaches the midnight zone. It is dark.\n")
    for bad in ("The midnight zone — and how we know",
                "Sunlight is gone at 4,000 meters in the midnight zone",
                # PLAINNESS (owner, 13 Oct 2026): a staked, traceable title
                # that never names the subject is still refused
                "The last sunlight is gone at 1,000 meters"):
        if not _lt.title_problems(bad, probe):
            r.fail(f"self-check: the formula accepted {bad!r}")
    if _lt.title_problems("Why is the midnight zone dark?", probe):
        r.fail("self-check: the formula refused a plain, traceable question: "
               f"{_lt.title_problems('Why is the midnight zone dark?', probe)}")
    # ONE QUESTION PER VIDEO (owner, 2 Nov 2026): a claim no longer ships
    if not _lt.title_problems("The midnight zone has no sunlight", probe):
        r.fail("self-check: the formula accepted a claim title")
    import titles as _T                                    # noqa: PLC0415
    up_at = {row.get("slug"): (row.get("uploaded_at") or "")[:10]
             for row in _led.load().get("published") or [] if row.get("video_id")}

    def _oq(slug):
        # older videos keep their titles: judged without the one-question rule
        return up_at.get(slug, "9999") >= _T.QUESTION_START

    import domains as _dom                                 # noqa: PLC0415

    def script_of(slug):
        # domains.script_of: scripts/<slug>.md, else a food episode's
        # scripts/food/<slug>.md. Reading only the first named the food
        # episode uploaded 2026-10-15 "no script" and failed V47.
        p = _dom.script_of(slug)
        return p.read_text(encoding="utf-8") if p else None

    retitle: list[str] = []
    for row in _led.load().get("published") or []:
        if (row.get("uploaded_at") or "") < _lt.RULE_START or row.get("retired_at"):
            continue
        r.examined += 1
        text = script_of(row["slug"])
        t = row.get("title")
        if not t:
            r.fail(f"{row['slug']}: uploaded {row['uploaded_at'][:10]} with no "
                   f"recorded title")
            continue
        if text is None:
            r.fail(f"{row['slug']}: no script to trace its title to")
            continue
        probs = _lt.title_problems(t, text, row.get("question"),
                                   one_question=_oq(row["slug"]))
        # A LIVE TITLE THAT FAILS IS REPAIRED BY loop/repackage.py apply, which
        # waits on quota. 2026-10-13: the Mac's backfill, running 39 commits
        # behind main from the wrong branch (see loop/mac_sync.py guard),
        # uploaded how-deep-can-a-sperm-whale-go under an old-rule title; the
        # proposer had already queued a passing one. That is HELD by name
        # (TITLE_RETITLE_PENDING) ONLY while a different, checks_passed,
        # unapplied titles.json proposal passes against today's script right
        # now; with no such repair queued it stays a hard failure.
        fix = (_lt.load()["titles"].get(row["slug"]) or {}) if probs else {}
        if (probs and fix.get("checks_passed") and not fix.get("applied_at")
                and fix.get("new_title") and fix["new_title"] != t
                and not _lt.title_problems(fix["new_title"], text,
                                           row.get("question"))):
            retitle.append(row["slug"])
            continue
        for p in probs:
            r.fail(f"{row['slug']}: live title {t!r}: {p}")
    if retitle:
        r.named_stop("TITLE_RETITLE_PENDING",
                     f"{len(retitle)} live video(s) went up under a title that "
                     f"fails the formula; a passing replacement is queued in "
                     f"loop/state/titles.json and loop/repackage.py apply "
                     f"writes it as quota allows", retitle)
    # The video each slug is live as now (the latest ledger row with a video).
    live_vid = {row.get("slug"): row.get("video_id")
                for row in _led.load().get("published") or []
                if row.get("video_id") and not row.get("retired_at")}
    for slug, row in sorted(_lt.load()["titles"].items()):
        if not row.get("checks_passed"):
            continue
        r.examined += 1
        # A row applied to an EARLIER upload of this slug is that video's history,
        # not a title anything will ship: 6 Nov 2026 what-is-concrete-made-of was
        # re-uploaded as -8gyi8oq3zU under its question, and the 17 Oct retitle of
        # the old video (C-5IQ_E_P9k, "Concrete Does Not Dry") failed V47 on main.
        # The live upload's own title is still held by the ledger loop above.
        applied_to = row.get("applied_video_id")
        if applied_to and live_vid.get(slug) and applied_to != live_vid[slug]:
            r.note(f"{slug}: titles.json row was applied to {applied_to}, an earlier "
                   f"upload; the live video is {live_vid[slug]}")
            continue
        text = script_of(slug)
        if text is None:
            r.fail(f"{slug}: titles.json proposes a title for a missing script")
            continue
        pr_ = _lt.title_problems(row["new_title"], text, row.get("question"),
                                 one_question=_oq(slug))
        if pr_ and slug not in up_at and _lt.title_for_upload(slug, text,
                                                              row.get("question"))[0]:
            # Not uploaded yet: the upload takes the question itself
            # (title_for_upload), so a pre-rule draft is superseded, not live.
            r.note(f"{slug}: titles.json draft {row['new_title']!r} predates the "
                   f"one-question rule; the upload uses the question")
            continue
        for p in pr_:
            r.fail(f"{slug}: titles.json title {row['new_title']!r} no longer "
                   f"passes: {p}")
    pending = []
    doc = _lt.load()
    for it in items or []:
        r.examined += 1
        text = script_of(it.get("slug") or "")
        if text is None:
            continue
        t, _why, _src = _lt.title_for_upload(it["slug"], text,
                                             it.get("question"), doc)
        if t is None:
            pending.append(it["slug"])
    if pending:
        r.named_stop("TITLE_PENDING",
                     f"{len(pending)} queued episode(s) have no passing "
                     f"long-form title yet; the upload lane holds them and "
                     f"loop-repackage proposes one daily", sorted(pending))
    return r


def v48_thumbnail_contract() -> Result:
    """HARD. Every long-form thumbnail built under the contract still meets it
    (visuals/thumb_contract.verify: three variants, <=3 words, subject fill
    >= 60% with real subject energy, the one channel grade applied, variant A
    chosen, and - owner, 13 Oct 2026 - three genuinely different pictures,
    every pair >= visuals/thumb_distinct.MIN_PHASH_DISTANCE apart, texts not
    all identical; a "triptych" set is held to visuals/thumb_triptych.py),
    and the grade itself is the channel's one constant.

    On a machine that holds renders, an unpublished render with no contract
    variant set is a HELD stop (THUMB_CONTRACT_PENDING): the builder refuses
    rather than borrow a lookalike, and says so per episode.
    """
    r = Result("V48 thumbnail-contract")
    sys.path.insert(0, str(ROOT / "visuals"))
    try:
        import thumb_contract as _tc                       # noqa: PLC0415
        from PIL import Image as _Im                       # noqa: PLC0415
    except Exception as e:                                 # noqa: BLE001
        r.fail(f"cannot import visuals/thumb_contract.py: {e}")
        return r
    r.examined += 1
    probe = _Im.new("RGB", (64, 36), (40, 160, 90))
    a, b = _tc.grade(probe), _tc.grade(probe)
    if list(a.getdata()) != list(b.getdata()):
        r.fail("self-check: the grade is not deterministic")
    if list(a.getdata()) == list(probe.getdata()):
        r.fail("self-check: the grade changed nothing")
    # 4 = the title echo (owner, 14 Oct 2026: "FISH EAT A HUMAN?"); was 3
    if _tc.MAX_WORDS != 4 or _tc.SUBJECT_FILL_MIN < 0.60 or _tc.CHOSEN != "A":
        r.fail("self-check: the contract constants were loosened "
               f"(MAX_WORDS={_tc.MAX_WORDS}, SUBJECT_FILL_MIN="
               f"{_tc.SUBJECT_FILL_MIN}, CHOSEN={_tc.CHOSEN})")
    # Over MAX_WORDS is trimmed by the builder, never refused (owner, 2 Nov
    # 2026: no petty validation): five words draw exactly the first four.
    _base = probe.resize((_tc.TW, _tc.TH))
    _five = _tc.draw(_base, "ONE TWO THREE FOUR FIVE", "x")[0]
    _four = _tc.draw(_base, "ONE TWO THREE FOUR", "x")[0]
    if _five.tobytes() != _four.tobytes():
        r.fail("self-check: draw() did not trim five words to MAX_WORDS")
    for slug in _tc.contract_slugs():
        r.examined += 1
        for p in _tc.verify(slug):
            r.fail(p)
    renders = sorted((ROOT / "renders").glob("*-final.mp4"))
    if renders:
        import ledger as _led                              # noqa: PLC0415
        done = _led.published_slugs()
        have = set(_tc.contract_slugs())
        missing = [m.name[: -len("-final.mp4")] for m in renders
                   if m.name[: -len("-final.mp4")] not in done
                   and m.name[: -len("-final.mp4")] not in have]
        r.examined += len(renders)
        if missing:
            r.named_stop("THUMB_CONTRACT_PENDING",
                         f"{len(missing)} unpublished render(s) carry no "
                         f"contract variant set (visuals/thumbs_for.py builds "
                         f"it; a refusal names the missing image)", missing)
    return r


def v49_lengthen_splice() -> Result:
    """HARD. The ten-minute extension (loop/lengthen.py) keeps its books.

    * self-check: the budget lands a typical 8-minute body inside the
      10:30-11:30 band at >= MIN_WORDS, and frames_through() reproduces
      visuals/assemble.py's whole-episode frame allocation;
    * every `spliced` episode is over the 10-minute floor, its old render is
      recorded in loop/state/superseded_renders.json by sha256, and it is no
      longer in loop/state/render_hold.json;
    * every `full_rerender` episode that had a render recorded it as
      superseded; unknown states fail;
    * every row is a renderable episode (lengthen.renderable_slugs(), i.e.
      batch_queue.queued_slugs()) or a published one - a killed or
      near-duplicate topic in lengthen.json is a dead row and fails;
    * a cloud re-open (`pending_bind`) still matches the script it wrote, and
      a re-opened queued script still passes the hook rule;
    * queued scripts breaking the hook rule or the floor are a HELD stop
      (QUEUE_HOOK_PENDING), by name, until loop-repackage re-opens them.
    """
    r = Result("V49 lengthen-splice")
    import math as _m                                      # noqa: PLC0415
    import lengthen as _ln                                 # noqa: PLC0415
    r.examined += 1
    b = _ln.budget(480.0, 40, wpm=144.58)
    if not b["in_band"]:
        r.fail(f"self-check: an 8-minute body budgets to {b['total_min']} min, "
               f"outside {_ln.TARGET_MIN}-{_ln.TARGET_MAX}")
    if _ln.MIN_WORDS < round(_ln.TARGET_MIN * 144.58):
        r.fail(f"self-check: MIN_WORDS {_ln.MIN_WORDS} is under "
               f"{_ln.TARGET_MIN} min at 144.58 wpm")
    secs = [3.217, 5.5, 2.768, 7.01, 4.4]
    alloc, emitted = [], 0
    for i in range(len(secs)):
        due = sum(secs[:i + 1])
        want = (_m.ceil(due * 30) if i == len(secs) - 1 else int(round(due * 30)))
        alloc.append(max(1, want - emitted))
        emitted += alloc[-1]
    for k in range(len(secs) + 1):
        if _ln.frames_through(secs, k) != sum(alloc[:k]):
            r.fail(f"self-check: frames_through(k={k}) disagrees with "
                   f"assemble.py's allocation")
            break
    sup = read_json(ROOT / "loop" / "state" / "superseded_renders.json", default={})
    hold = (read_json(ROOT / "loop" / "state" / "render_hold.json",
                      default={"held": {}}).get("held") or {})
    import hashlib                                         # noqa: PLC0415
    published_ln = _ln.published_slugs()
    live_ln = _ln.renderable_slugs()
    for slug, rec in sorted(_ln.load()["episodes"].items()):
        r.examined += 1
        if slug not in published_ln and slug not in live_ln:
            r.fail(f"{slug}: in lengthen.json but {_ln.dead_topic(slug, live_ln)}"
                   f" - a dead row; remove it")
        st_ = rec.get("status")
        if st_ not in ("scripted", "full_rerender", "spliced"):
            r.fail(f"{slug}: unknown lengthen status {st_!r}")
            continue
        old = rec.get("old_render_sha256")
        recorded = {(sup.get(slug) or {}).get("sha256")} | {
            p.get("sha256") for p in (sup.get(slug) or {}).get("previous") or []}
        if st_ in ("spliced", "full_rerender") and old and old not in recorded:
            r.fail(f"{slug}: {st_} but its old render (sha {old[:12]}) is not "
                   f"in superseded_renders.json - the shelf could serve it")
        if st_ == "scripted" and rec.get("mode") == "pending_bind":
            sp_ = _ln.script_path(slug)
            have = (hashlib.sha256(sp_.read_bytes()).hexdigest()
                    if sp_.exists() else None)
            if have != rec.get("new_script_sha256"):
                r.fail(f"{slug}: scripted in the cloud (pending_bind) but "
                       f"the script on disk is not the one it wrote - the "
                       f"Mac would refuse to bind it")
        if rec.get("kind") and slug not in published_ln:
            sp_ = _ln.script_path(slug)
            if sp_.exists():
                for p_ in _ln.hook_problems(sp_.read_text(encoding="utf-8"))[:1]:
                    r.fail(f"{slug}: re-opened ({rec.get('kind')}) but the "
                           f"script breaks the hook rule again: {p_}")
        if st_ == "spliced":
            if (rec.get("new_seconds") or 0) / 60.0 < _ln.FLOOR_MIN:
                r.fail(f"{slug}: spliced render is "
                       f"{(rec.get('new_seconds') or 0) / 60:.2f} min, under "
                       f"the floor")
            if slug in hold:
                r.fail(f"{slug}: spliced past the floor and still held in "
                       f"render_hold.json")
    # THE QUEUE UNDER THE HOOK RULE (owner, 13 Oct 2026): every queued
    # script opens stake-then-payoff and runs ten minutes. What does not yet
    # is a HELD stop by name - the repackage lane re-opens it daily and the
    # upload lanes hold it (loop/lengthen.py upload_hold) meanwhile.
    q = _ln.queue_slugs()
    r.examined += 1
    if q:
        r.named_stop("QUEUE_HOOK_PENDING",
                     f"{len(q)} queued script(s) break the hook rule or the "
                     f"ten-minute floor and are not yet re-opened; "
                     f"loop-repackage re-opens them daily", sorted(q))
    return r


# ---------------------------------------------------------- the food domain
FOOD = "food-science"
FOOD_SAMPLE_SPEC = ROOT / "channel" / "specs" / "food-sample-chocolate.json"
FOOD_SAMPLE_PROOF = ROOT / "channel" / "specs" / "food-sample-chocolate.proof.npz"


def v52_food_domain() -> Result:
    """HARD. food-science is registered everywhere a domain must be, and held.

    Every list that enumerates domains names it (two components each keeping
    their own list is this repo's recurring defect): the taxonomy, the
    allocation and the rotation's Wed/Sat, the source allowlist (>= 3), the
    palette and device, loop/author.py's brief and directive menu, the
    thumbnail builder, the playlist title, a scheduled harvester, a seeded
    publish order. While loop/config.json domains.sample_gate holds it,
    domains.allocation_gate refuses a food row by name and
    batch_queue.publish_queue_gate refuses a food slug. Self-check: a cleared
    copy of the config lets the same row through.
    """
    r = Result("V52 food-domain")
    import domains as _d                                   # noqa: PLC0415
    import domain_sources as _ds                           # noqa: PLC0415
    import author as _au                                   # noqa: PLC0415
    import handoff as _ho                                  # noqa: PLC0415
    import backfill as _bf                                 # noqa: PLC0415
    cfg = config()
    r.examined += 1
    if FOOD not in _d.known():
        r.fail("food-science is not in research/proposed-taxonomy.json")
        return r
    alloc = _d.allocation(cfg)
    days = _bf.domain_weekdays(cfg, int(cfg["cadence"]["videos_per_week"])).get(FOOD)
    paused = (_d.money_test(cfg).get("longform_paused") or {}).get(FOOD)
    if paused:
        # The Money test (owner, 9 Nov 2026): food long-forms are paused and
        # its Wed/Sat go to Money, so food holds no slot and no weekday.
        if alloc.get(FOOD) != 0 or days:
            r.fail(f"food-science long-forms are paused ({paused}) but it still holds "
                   f"allocation {alloc.get(FOOD)} / weekdays {days}")
    elif alloc.get(FOOD) != 2 or days != (2, 5):
        r.fail(f"food-science allocation {alloc.get(FOOD)} / weekdays {days}: the "
               f"rotation gives it Wednesday and Saturday (2, 5)")
    r.examined += 1
    if len(_ds.ALLOWLIST.get(FOOD) or []) < 3:
        r.fail("food-science has fewer than 3 allowlisted sources")
    sys.path.append(str(ROOT / "visuals"))
    import importlib.util                                  # noqa: PLC0415
    spec = importlib.util.spec_from_file_location("vdomains", ROOT / "visuals" / "domains.py")
    vd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vd)
    if not (vd.has_palette(FOOD) and vd.has_device(FOOD)):
        r.fail("food-science has no palette/device in visuals/domains.py")
    if FOOD not in _au.DOMAIN_BRIEF or FOOD not in _au.DEVICE_DIRECTIVES:
        r.fail("food-science has no brief/directive menu in loop/author.py")
    if FOOD not in _ho.PLAYLIST_TITLES:
        r.fail("food-science has no playlist title in loop/handoff.py")
    import thumbs_for                                      # noqa: PLC0415
    if FOOD not in thumbs_for.BUILDERS:
        r.fail("food-science has no thumbnail builder in visuals/thumbs_for.py")
    harv = ROOT / "research" / "imagery_food.py"
    if not harv.exists() or '"domain": "food-science"' not in harv.read_text():
        r.fail("food-science has no HARVESTER declaration (research/imagery_food.py)")
    po = ROOT / "research" / "publish_order_food_science.json"
    r.examined += 1
    if not po.exists():
        r.fail("research/publish_order_food_science.json is missing")
    else:
        doc = json.loads(po.read_text())
        # Every question put to the gate counts, whatever it decided: queued,
        # unmeasured, killed, or a made episode's part. Before the first
        # Saturday score (2026-10-17) all of them sat in `unmeasured`; once
        # measured, killed rows leave the queue and must not shrink the count.
        queue = doc.get("queue") or []
        ep_parts = [list(x.get("first_video_parts") or []) for x in queue]
        asked = {x["query"] for k in ("queue", "unmeasured", "killed",
                                      "parts_of_episodes")
                 for x in (doc.get(k) or [])} | {q for ps in ep_parts for q in ps}
        first = list(doc.get("first_video") or [])
        if len(asked) < 23 or len(first) != 3 or not set(first) <= asked:
            r.fail(f"food queue holds {len(asked)} question(s); the first video's "
                   f"three plus >= 20 more are required")
        if first and first not in ep_parts:
            r.fail(f"the first video's three {first} are not the "
                   f"first_video_parts of any queued episode row")
        import batch_queue as _bq                          # noqa: PLC0415
        dead = [x["slug"] for x in queue
                if (x.get("gate") or {}).get("verdict") in _bq.KILL_VERDICTS
                and not x.get("gate_overridden")]
        if dead:
            r.fail(f"food queue holds {len(dead)} row(s) the gate killed: {dead[:5]}")
        part_rows = [x["slug"] for x in queue if not x.get("first_video_parts")
                     and any(x.get("query") in ps for ps in ep_parts)]
        if part_rows:
            r.fail(f"food queue lists a made episode's part as its own topic: {part_rows}")
    # THE HOLD, and its self-check
    gated = _d.sample_gated(cfg)
    row = {"slug": "v51-probe", "domain": FOOD}
    ok, refused = _d.allocation_gate([row], cfg)
    r.examined += 1
    if FOOD in gated:
        if ok or "sample_gate" not in (refused.get("v51-probe") or ""):
            r.fail("food-science is sample-gated but allocation_gate let a food row through")
        # A note, not a stop: the gate is the channel plan's own step (the
        # sample is reviewed the same day it is rendered), its Wed/Sat stay
        # empty by design and nothing else in the loop waits on it.
        r.note("food-science is registered and scheduled (Wed/Sat); its first "
               "full render follows the chocolate sample (loop/config.json "
               "domains.sample_gate)")
    cleared = json.loads(json.dumps(cfg))
    for d_ in (cleared["domains"].get("sample_gate") or {}).values():
        d_["state"] = "cleared"
    ok2, _ = _d.allocation_gate([row], cleared)
    if not ok2:
        r.fail("self-check: a cleared sample gate still refused the food row")
    return r


def v53_food_preset() -> Result:
    """HARD. The food preset's contract, on the sample's real output.

    channel/specs/food-sample-chocolate.json is the episode spec the render
    wrote (shots, treatments, clip licences, screen time, altered_content) and
    .proof.npz holds, for sampled picture frames, the UNGRADED composite and
    the DECODED final frame. visuals/food.check_spec and check_frames are the
    same functions `visuals/food.py check` runs on the mp4. Owner verdict on
    round 1 (2026-10-13): >= 60 % of screen time real video, every clip with a
    recorded licence, AI stills for the diagram only, 3-5 composites.
    THE FALLBACK CHAIN (research/food_footage.py): with Pixabay unavailable
    (key dir pointed at nothing, env key blank - her file untouched) the
    chocolate shot list still resolves >= 10 real clips from the recorded
    candidates; with every fallback off too, it does not.
    Self-checks: an 8-second opening cut fails; an AI still on a picture shot
    fails; a clip with no licence fails; an ungraded frame fails the grade.
    """
    r = Result("V53 food-preset")
    sys.path.append(str(ROOT / "visuals"))
    sys.path.append(str(ROOT / "research"))
    import food as _f                                      # noqa: PLC0415
    import food_footage as _ff                             # noqa: PLC0415
    if not FOOD_SAMPLE_SPEC.exists() or not FOOD_SAMPLE_PROOF.exists():
        r.fail("the food sample's spec or proof frames are missing from channel/specs/")
        return r
    spec = json.loads(FOOD_SAMPLE_SPEC.read_text())
    import numpy as _np                                    # noqa: PLC0415
    proof = _np.load(FOOD_SAMPLE_PROOF)
    r.examined += len(spec.get("shots") or [])
    for p in _f.check_spec(spec):
        r.fail(f"sample spec: {p}")
    n, probs = _f.check_frames(proof["ungraded"], proof["final"], proof["masks"])
    r.examined += n
    for p in probs:
        r.fail(f"sample frames: {p}")
    # every clip the sample shows is a manifest record that passes the rights fields
    man = {x["subject"]: x for x in _ff.load().get("index") or []}
    for k, lic in (spec.get("clip_licences") or {}).items():
        r.examined += 1
        rec = man.get(k)
        if not rec or rec.get("sha256") != lic.get("sha256"):
            r.fail(f"sample clip {k!r} is not the record in channel/imagery/food_clips.json")
        else:
            for p in _ff.record_problems(rec):
                r.fail(f"clip record: {p}")
    # the fallback chain, offline, with Pixabay unavailable
    saved = {k: os.environ.get(k) for k in ("HWK_FOOTAGE_KEY_DIR", "PIXABAY_API_KEY",
                                             "PEXELS_API_KEY", "HWK_FOOTAGE_DISABLE")}
    try:
        os.environ.update({"HWK_FOOTAGE_KEY_DIR": "/nonexistent-hwk-proof", "PIXABAY_API_KEY": "",
                           "PEXELS_API_KEY": "", "HWK_FOOTAGE_DISABLE": ""})
        res = _ff.resolve(offline=True)
        r.examined += res["count"]
        if res["by_source"].get("pixabay"):
            r.fail("fallback proof: Pixabay answered although its key was made unavailable")
        if not res["enough"]:
            r.fail(f"fallback chain: without Pixabay only {res['count']} real clips resolve "
                   f"(need {_ff.MIN_REAL_CLIPS}); misses {res['misses']}")
        os.environ["HWK_FOOTAGE_DISABLE"] = ",".join(_ff.FALLBACKS)
        if _ff.resolve(offline=True)["count"]:
            r.fail("self-check: with every source off the chain still resolved clips")
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    bad = json.loads(json.dumps(spec))
    first = next(s for s in bad["shots"] if s.get("phase") == "opening" and s["kind"] == "picture")
    first["dur"] = 8.0
    if not _f.check_spec(bad):
        r.fail("self-check: an 8-second opening cut passed the preset")
    bad = json.loads(json.dumps(spec))
    pic = next(s for s in bad["shots"] if s["kind"] == "picture")
    bad["ai_assets"] = sorted(set(bad.get("ai_assets") or []) | {pic["asset"]})
    if not _f.check_spec(bad):
        r.fail("self-check: an AI still standing in for food passed the preset")
    bad = json.loads(json.dumps(spec))
    bad["clip_licences"] = {}
    if not _f.check_spec(bad):
        r.fail("self-check: clips with no recorded licence passed the preset")
    n2, p2 = _f.check_frames(proof["ungraded"], proof["ungraded"], proof["masks"])
    if not p2:
        r.fail("self-check: ungraded frames passed the grade check")
    return r


def v54_food_voice_sound() -> Result:
    """HARD. One voice start to finish; the bed ducks under her.

    Reads the sample's measured audio (voice/food_voice.measure, per beat and
    per third, and visuals/food_sound.measure, recorded in the sample spec when
    it was rendered) against voice/registers.json's contract - a mid-video
    change of pitch or pace FAILS (owner verdict on round 1, 2026-10-13: the
    calm register is gone) - and food_sound.CONTRACT. Self-check, on synthetic
    beats so the ruler itself is proven: a beat lowered 2 semitones and slowed
    fails, and an unducked bed fails.
    """
    r = Result("V54 food-voice-sound")
    sys.path.append(str(ROOT / "voice"))
    sys.path.append(str(ROOT / "visuals"))
    import food_voice as _fv                               # noqa: PLC0415
    import food_sound as _fs                               # noqa: PLC0415
    import numpy as _np                                    # noqa: PLC0415
    regs = _fv.registers()
    if set(regs["registers"]) != {"standard"} or "switch_at" in regs:
        r.fail("voice/registers.json still carries a second register or a switch point")
    if not FOOD_SAMPLE_SPEC.exists():
        r.fail("no food sample spec to read the measured audio from")
        return r
    spec = json.loads(FOOD_SAMPLE_SPEC.read_text())
    meas = spec.get("voice") or {}
    r.examined += len(meas.get("beats") or [])
    for p in _fv.check(meas):
        r.fail(f"voice: {p}")
    snd = spec.get("sound") or {}
    r.examined += 1 if snd else 0
    for p in _fs.check(snd) if snd else ["no sound measurement recorded"]:
        r.fail(f"sound: {p}")
    if meas.get("beats"):
        bad = json.loads(json.dumps(meas))
        b = max(bad["beats"], key=lambda x: x["words"])
        b["median_f0_hz"] = round(b["median_f0_hz"] * 2 ** (-2 / 12), 1)
        b["wpm"] = round(b["wpm"] * 0.75, 1)
        if not _fv.check(bad):
            r.fail("self-check: a beat 2 semitones lower and 25% slower passed one-voice")
    sr = 24000
    t = _np.arange(sr * 2) / sr
    x = (0.3 * _np.sin(2 * _np.pi * 190 * t)).astype(_np.float32)
    a, b_ = _fv._median_f0(x, sr), _fv._median_f0(_fv.shift_down(x, -1.5), sr)
    if not (a and b_) or abs(12 * _np.log2(a / b_) - 1.5) > 0.25:
        r.fail(f"self-check: the pitch ruler read a 1.5-semitone shift as {a} -> {b_}")
    v = _np.zeros(_fs.SR * 4, _np.float32)
    v[: _fs.SR * 2] = 0.2 * _np.sin(2 * _np.pi * 200 * _np.arange(_fs.SR * 2) / _fs.SR)
    bed = _np.full(_fs.SR * 4, 0.01, _np.float32)
    if not _fs.check(_fs.measure(v, bed, v + bed)):
        r.fail("self-check: an unducked bed passed the ducking contract")
    return r


FOOD_EPISODE_FIXTURE = ROOT / "loop" / "tests" / "fixtures" / "food_episode_spec.json"


def _food_mark_hands(spec: dict, share: float) -> dict:
    """A copy of an episode spec with hands on the first `share` of every piece."""
    import food as _f                                      # noqa: PLC0415
    s = json.loads(json.dumps(spec))
    for pm in s["pieces"]:
        tot = sum(x["dur"] for x in pm["shots"]) or 1.0
        acc = 0.0
        for x in pm["shots"]:
            x["hands"] = acc + x["dur"] <= share * tot
            acc += x["dur"]
    shots = [{**x, "start": pm["start_s"] + x["start"]} for pm in s["pieces"] for x in pm["shots"]]
    s["screen_time"] = _f.screen_time({"shots": shots})
    return s


def v55_food_episode() -> Result:
    """HARD. No food episode ships unless it passes the owner's locked contract.

    The contract (owner, 13 Oct 2026, from the approved round-2 sample, plus her
    two notes the same day): one voice at explainer pace across the WHOLE episode
    (V54's ruler); >= 60 % real moving footage; composites from real clips; AI
    stills only under the diagram, altered_content set; the bed ducked under
    speech; captions on; every clip's licence recorded; each segment opening on
    its own question; at least 10 real clips a segment; 28-32 minutes; picture
    never ending before its narration (V13's rule); the credit line read back
    off the pixels (V14's method); the stitch byte-identical to its pieces
    (#191's proof); HANDS visible <= 30 % (a note above 15 %: "limit human
    hands", not a ban); SPECTACLE - slow motion or composites - >= 40 % of every
    segment ("mesmerising"). visuals/food_episode.check_episode is the contract;
    loop/backfill.food_hold runs it in the upload lane (library_pending and
    upload_one both), so this validator checks that every food episode the
    lanes can see is either passing or held by name.
    Self-checks on a synthetic episode spec (loop/tests/fixtures, the real
    script and catalogue with estimated beat lengths): it passes as built, and
    each break below must fail it.
    """
    r = Result("V55 food-episode")
    sys.path.append(str(ROOT / "visuals"))
    sys.path.append(str(ROOT / "voice"))
    import batch_queue as _bq                              # noqa: PLC0415
    import backfill as _bf                                 # noqa: PLC0415
    import domains as _d                                   # noqa: PLC0415
    import food as _f                                      # noqa: PLC0415
    import food_episode as _fe                             # noqa: PLC0415
    import ledger as _lg                                   # noqa: PLC0415
    published = {x["slug"] for x in _lg.load().get("published") or [] if x.get("slug")}
    slugs = [x["slug"] for x in _bq.food_entries()]
    slugs += [s for s in sorted(published) if _d.domain_of_slug(s) == FOOD and s not in slugs]
    if not slugs:
        r.fail("no food episode is queued or published - V55 would govern nothing")
    for slug in slugs:
        r.examined += 1
        spec_p = ROOT / "channel" / "specs" / f"{slug}.json"
        spec = json.loads(spec_p.read_text()) if spec_p.exists() else {}
        if spec.get("kind") == "food-episode":
            probs, waived = _bf.food_problems(slug, spec_p)
            for w_ in waived:
                r.note(f"{slug}: ACCEPTED one-off (channel/specs/acceptances.json): {w_}")
            if probs and slug in published:
                for p_ in probs:
                    r.fail(f"{slug}: on the channel but {p_}")
            elif probs:
                # rendered, failing, not shipped: the contract is met when the
                # upload lane HOLDS it by that same reason (a named hold is a
                # note, never a red main - 26 Oct 2026, chili-coffee-honey 32.6 min)
                why = _bf.food_hold(slug)
                if why != probs[0]:
                    r.fail(f"{slug}: fails the contract ({probs[0]}) but food_hold says "
                           f"{why!r} - it would ship")
                else:
                    r.note(f"{slug}: HELD by the upload lane: {why}")
            st = spec.get("screen_time") or {}
            seg = {pm["piece"]: pm["screen_time"].get("spectacle_share") for pm in spec["pieces"]}
            r.note(f"{slug}: {spec['duration_s'] / 60:.1f} min, real video "
                   f"{st.get('real_video_share', 0):.0%}, hands {st.get('hands_share', 0):.0%}, "
                   f"spectacle by piece {seg}")
            for n in spec.get("hands_notes") or []:
                r.note(f"{slug}: {n}")
        elif slug in published:
            r.fail(f"{slug} is on the channel with no passing food-episode spec")
        else:
            why = _bf.food_hold(slug)
            if not why:
                r.fail(f"{slug}: not rendered as a food episode, yet food_hold lets it ship")
            else:
                r.note(f"{slug}: held by the upload lane until rendered: {why[:120]}")
    # ---- self-checks on the synthetic spec
    if not FOOD_EPISODE_FIXTURE.exists():
        r.fail("loop/tests/fixtures/food_episode_spec.json is missing - the self-checks cannot run")
        return r
    fx = json.loads(FOOD_EPISODE_FIXTURE.read_text())
    r.examined += len(fx.get("pieces") or [])
    base = _fe.check_episode(fx)
    if base:
        r.fail(f"self-check: the fixture itself fails: {base[:3]}")

    def must_fail(why: str, spec: dict) -> None:
        if not _fe.check_episode(spec):
            r.fail(f"self-check: {why} passed the food episode contract")
    must_fail("hands on 35 % of every piece", _food_mark_hands(fx, 0.35))
    mid = _food_mark_hands(fx, 0.20)
    if _fe.check_episode(mid) or not _f.hands_notes({"shots": [x for pm in mid["pieces"] for x in pm["shots"]]}):
        r.fail("self-check: hands on 20 % must pass WITH a note (a preference, not a ban)")
    b = json.loads(json.dumps(fx))
    for pm in b["pieces"]:
        if pm["piece"] == "bread":
            for x in pm["shots"]:
                if x.get("treatment") == "slowmo":
                    x["treatment"] = "play"
    must_fail("a bread segment with its slow motion taken out (spectacle under 40 %)", b)
    b = json.loads(json.dumps(fx))
    b["duration_s"] = 25 * 60
    must_fail("a 25-minute episode", b)
    b = json.loads(json.dumps(fx))
    next(pm for pm in b["pieces"] if pm["piece"] == "steak")["opens_with"] = "The inside of a steak never gets hot."
    must_fail("a segment that does not open on its question", b)
    b = json.loads(json.dumps(fx))
    next(pm for pm in b["pieces"] if pm["piece"] == "chocolate")["clip_licences"] = {}
    must_fail("clips with no recorded licence", b)
    b = json.loads(json.dumps(fx))
    bb = max(b["voice"]["beats"], key=lambda x: x["words"])
    bb["median_f0_hz"] = round(bb["median_f0_hz"] * 2 ** (-2 / 12), 1)
    must_fail("a beat 2 semitones lower (two voices)", b)
    b = json.loads(json.dumps(fx))
    b["stitch"]["byte_identical"] = False
    must_fail("a stitch not proven byte-identical", b)
    b = json.loads(json.dumps(fx))
    b["attribution_ocr"] = {"examined": 20, "read": 5}
    must_fail("credits read back on 5 of 20 frames", b)
    b = json.loads(json.dumps(fx))
    pm = next(pm for pm in b["pieces"] if pm["piece"] == "tail")
    pm["video_s"] = pm["voice_s"] - 1.0
    must_fail("a piece whose picture ends a second before its narration", b)
    return r


def v50_repackage_state() -> Result:
    """HARD. The repackage lane keeps its books, forward only.

    * its quota reserve never drops below the Shorts lane's
      (quota.shorts_reserve()) - the 3,400 the evening Shorts need;
    * the lane has no upload, no delete and no privacy-flip path: a published
      video's title and thumbnail are all it may change, and a scheduled
      one's date (owner decisions 13 Oct 2026, forward only);
    * every applied title's video id is a ledger video;
    * every re-dated ledger row sits on its own domain's rotation weekday,
      at most one a day (the rotation itself is V20's).
    """
    r = Result("V50 repackage-state")
    import repackage as _rp                                # noqa: PLC0415
    import quota as _q                                     # noqa: PLC0415
    import ledger as _led                                  # noqa: PLC0415
    import longform_title as _lt                           # noqa: PLC0415
    import backfill as _bf                                 # noqa: PLC0415
    import domains as _dm                                  # noqa: PLC0415
    import datetime as _dt                                 # noqa: PLC0415
    r.examined += 1
    if _rp.reserve() < _q.shorts_reserve():
        r.fail("the repackage reserve is smaller than the Shorts lane's")
    src = (ROOT / "loop" / "repackage.py").read_text()
    for bad, why in (("resumable_upload", "an upload path"),
                     ('"DELETE"', "an HTTP DELETE"),
                     ('"privacyStatus": "public"', "a path that makes a video public"),
                     ('"public", publish_at', "a path that makes a video public"),
                     ("set_privacy(self.token, vid, privacy", "a free privacy flip")):
        if bad in src:
            r.fail(f"loop/repackage.py carries {why} - published videos are "
                   f"never re-uploaded, deleted or re-privated (forward only)")
    rows = _led.load().get("published") or []
    ids = {x.get("video_id") for x in rows}
    sys.path.insert(0, str(ROOT / "visuals"))
    import thumb_contract as _tc                           # noqa: PLC0415
    try:
        import demand as _dm_                              # noqa: PLC0415
        _demand_videos = _dm_.load().get("videos") or {}
    except Exception:                                      # noqa: BLE001
        _demand_videos = {}
    for slug, row in _lt.load()["titles"].items():
        if row.get("applied_at"):
            r.examined += 1
            if row.get("applied_video_id") not in ids:
                r.fail(f"{slug}: title applied to {row.get('applied_video_id')}, "
                       f"which no ledger row knows")
        # The demand lane owns a thumbnail under a live Studio test or after a
        # second packaging round; this lane's variant A may not land after it.
        vid_ = row.get("applied_video_id")
        dv = ((_demand_videos or {}).get(vid_) or {}) if vid_ else {}
        ts_ = row.get("thumbnail_applied_at") or (row.get("applied_at")
                                                  if row.get("thumbnail_applied") else None)
        if ts_ and dv:
            r.examined += 1
            t_on = (dv.get("thumbnail_test") or {})
            if t_on.get("active") and t_on.get("started") and ts_[:10] > str(t_on["started"])[:10]:
                r.fail(f"{slug}: variant A went up {ts_[:10]} during the Studio "
                       f"thumbnail test started {t_on['started']}")
            reps_ = [x.get("at") for x in dv.get("repackages") or [] if x.get("thumbnail")]
            if reps_ and ts_ > max(reps_):
                r.fail(f"{slug}: variant A went up {ts_[:16]} over the demand "
                       f"lane's round-{dv.get('repackage_round')} thumbnail")
        if row.get("thumbnail_applied"):
            # Only a set whose contract HOLDS may be on a live video: on 13 Oct
            # 2026 a set refused at B left A.jpg behind and it shipped.
            r.examined += 1
            bad = _tc.verify(slug)
            if bad:
                r.fail(f"{slug}: a thumbnail went live from a set whose "
                       f"contract does not hold: {bad[0]}")
    rot = _bf.rotation_days(config())
    per_day: dict = {}
    for x in rows:
        if not x.get("rescheduled_at") or x.get("retired_at"):
            continue
        r.examined += 1
        when = _dt.datetime.fromisoformat(
            x["scheduled_publish_at"].replace("Z", "+00:00")).astimezone(_bf.PUBLISH_TZ)
        dom = _dm.domain_of_slug(x["slug"]) or "deep-sea-ocean-science"
        if rot.get(when.weekday()) != dom:
            r.fail(f"{x['slug']}: re-dated to {when:%a %d %b}, not a {dom} "
                   f"rotation day")
        per_day[when.date()] = per_day.get(when.date(), 0) + 1
    for d, n in per_day.items():
        if n > 1:
            r.fail(f"{n} re-dated episodes share {d}")
    return r


# ===================================================== V51 channel branding
# Owner instruction 13 Oct 2026: the banner said "bottom of the ocean" while
# the channel carried three domains. The banner is now open-ended (a tagline
# about the idea, never a domain list); the About text and keywords name the
# channel's CURRENT domains, generated by loop/channel_branding.py. This fails
# the day a domain is added without re-running that apply.

def v51_channel_branding() -> Result:
    """HARD. What the channel shows carries every channel domain.

    * the live channel (channels.list, 1 unit, when a credential loads and
      LOOP_DRY_RUN is off; otherwise the read-back loop/channel_branding.py
      recorded in loop/state/channel_branding.json) has a banner URL, and its
      description and keywords name every domain channel_branding.
      channel_domains() reads from loop/config.json;
    * the banner's words carry "evidence chain" and "How we know what we
      know" and none of the old deep-sea-only wording;
    * every channel domain has a display name and keywords in
      channel/branding/branding.json.
    Self-check: a fixture missing one domain, and one with an empty banner
    and "bottom of the ocean", must both fail - so the check cannot pass by
    examining nothing.
    """
    r = Result("V51 channel-branding")
    import channel_branding as _cb                         # noqa: PLC0415
    cfg = config()
    try:
        sp = _cb.spec()
        doms = _cb.channel_domains(cfg)
        names = _cb.display_names(cfg, sp)
    except Exception as e:                                 # noqa: BLE001
        r.fail(f"channel branding cannot be composed: {e}")
        return r
    # self-check against fixtures
    r.examined += 1
    good = {"banner_url": "https://yt3.example/banner",
            "banner_text": _cb.banner_text(_cb.candidate(sp)[1]),
            "description": "How we know what we know. " + " / ".join(names),
            "keywords": " ".join(_cb._entry(sp, d)["keywords"][0] for d in doms)}  # noqa: SLF001
    if _cb.check_live(good, cfg, sp):
        r.fail(f"self-check: a complete fixture failed: {_cb.check_live(good, cfg, sp)}")
    short = dict(good, description="How we know what we know. " + " / ".join(names[:-1]))
    if not any(doms[-1] in m for m in _cb.check_live(short, cfg, sp)):
        r.fail(f"self-check: a description missing {doms[-1]} passed")
    old = dict(good, banner_url="",
               banner_text="Following the evidence chain to the bottom of the ocean.")
    got = _cb.check_live(old, cfg, sp)
    if not any("banner URL" in m for m in got) or not any("bottom of the ocean" in m for m in got) \
            or not any("how we know what we know" in m for m in got):
        r.fail("self-check: an empty banner / deep-sea-only tagline passed")
    # the channel itself
    rec, source = None, None
    if os.environ.get("LOOP_DRY_RUN") != "1":
        try:
            import upload as _up                           # noqa: PLC0415
            creds = _up.load_credentials(cfg)
            if creds and not creds.get("unusable"):
                ch = _cb._read_channel(_cb.Client(_up.access_token(creds)))  # noqa: SLF001
                applied = (json.loads(_cb.STATE.read_text()).get("banner_candidate")
                           if _cb.STATE.exists() else None)
                rec = _cb._record_of(ch, sp, None, applied)  # noqa: SLF001
                source = "live channels.list"
        except Exception as e:                             # noqa: BLE001
            r.note(f"live read unavailable ({type(e).__name__}); using the recorded read-back")
    if rec is None:
        if not _cb.STATE.exists():
            r.fail("loop/state/channel_branding.json does not exist - the channel "
                   "branding was never applied (run loop/channel_branding.py)")
            return r
        rec = json.loads(_cb.STATE.read_text())
        source = f"read-back of {rec.get('read_at')}"
    r.examined += 1
    for m in _cb.check_live(rec, cfg, sp):
        r.fail(f"{m} [{source}]")
    r.note(f"{len(doms)} channel domains checked against the {source}")
    return r


def v60_description_search_block() -> Result:
    """HARD. Every long-form description carries the search block (owner,
    13 Oct 2026; loop/describe.py): >= 4 question phrasings people type, the
    title's subject named, the title as the first line, and chapters whose
    timestamps are the render's (upload.build_chapters: captions/<slug>.
    chapters.txt from the real timing). Checked on what WOULD ship - the one
    template, composed now - for every live video and queued script with a
    prepared block. Live videos with no block yet, or whose live description
    is not today's (titles.json description_sha256), are a HELD stop by name
    until loop-repackage prepares and applies them. Zero examined fails.
    """
    r = Result("V60 description-search-block")
    import describe as _ds                                 # noqa: PLC0415
    import ledger as _led                                  # noqa: PLC0415
    import longform_title as _lt                           # noqa: PLC0415
    import repackage as _rp                                # noqa: PLC0415
    import upload as _up                                   # noqa: PLC0415
    r.examined += 1
    probe = _ds.problems("T?\n\nChapters\n0:00 A?\n\nQuestions this video "
                         "answers:\n\u2022 Why?\n", "T?", "what is titanium")
    if not any("question phrasing" in x for x in probe):
        r.fail("self-check: a description with one phrasing passed")
    doc = _ds.load()
    titles = _lt.load()["titles"]
    live = {x["slug"]: x for x in _led.load()["published"]
            if x.get("video_id") and not x.get("retired_at")}
    pending = []
    for slug in sorted(set(live) | set(doc["episodes"])):
        sp = ROOT / "scripts" / f"{slug}.md"
        if not sp.exists():
            continue
        text = sp.read_text(encoding="utf-8")
        q = _lt._question_for(slug, text)                  # noqa: SLF001
        t, _w, _s = _lt.title_for_upload(slug, text, q)
        rec = doc["episodes"].get(slug) or {}
        if len(rec.get("questions") or []) < _ds.MIN_QUESTIONS or not t:
            if slug in live:
                pending.append(slug)
            continue
        r.examined += 1
        try:
            snip = _up.build_payload({"slug": slug, "question": q,
                                      "script": f"scripts/{slug}.md"})["snippet"]
        except Exception as e:                             # noqa: BLE001
            r.fail(f"{slug}: the template could not compose: {e}")
            continue
        for p_ in _ds.problems(snip["description"], t, q,
                               _up.build_chapters(slug, text), script=text):
            r.fail(f"{slug}: {p_}")
        if slug in live:
            meta = _rp.search_meta(slug, q)
            if meta and (titles.get(slug) or {}).get("description_sha256") != meta["sha"]:
                pending.append(slug)
    if pending:
        r.named_stop("DESCRIPTION_PENDING",
                     f"{len(pending)} live long-form video(s) do not carry "
                     f"today's search block yet; loop-repackage prepares and "
                     f"applies it daily", pending)
    if r.examined == 0:
        r.fail("examined ZERO descriptions")
    return r


# ===================================================== V70 demand verdict
# Phase 4 (13 Oct 2026): the loop measured supply and never demand. The daily
# pull, the verdict, the automatic second packaging and the Monday email keep
# their books in loop/state/demand.json; loop/demand.py problems() is the one
# definition of "sound", shared with loop/tests/test_demand.py.

def v70_demand_verdict() -> Result:
    """HARD. The demand books are sound.

    * the last daily pull wrote a history row for EVERY public long-form
      video it saw (Rule 0: zero public ids is a failure, not a quiet day);
    * a retention curve YouTube withheld reads "insufficient", its floor
      "unknown" - never a zero; no click-through floor is judged before a
      Studio ingest;
    * the automatic second packaging never exceeds two rounds, never touches
      a Short or a video under seven days, and never changes a thumbnail
      while a Studio Test & Compare is active;
    * every number, date and title in the last Monday email is in the
      snapshot it was rendered from.
    """
    r = Result("V70 demand-verdict")
    import demand as _dm                                   # noqa: PLC0415
    doc = _dm.load()
    r.examined += len((doc.get("pull") or {}).get("public_ids") or [])
    for m in _dm.problems(doc):
        r.fail(m)
    if not r.examined:
        r.fail("loop/state/demand.json holds no pull - the demand lane has "
               "examined nothing (Rule 0)")
    r.note(f"pull {(doc.get('pull') or {}).get('date')}: "
           f"{(doc.get('channel') or {}).get('counts')}")
    return r


def run_all(items) -> tuple[bool, list[dict]]:
    """Run every validator. Returns (all_passed, report_rows).

    `items` is mutated: validators annotate each queue row with what they
    learned (pov line, source count, beat count), so the queue the Mac receives
    carries its own evidence.
    """
    results = [v1_directive_truth(), v2_planner(), v3_taxonomy(items),
               v4_pov(items), v5_sources_present(items), v6_attribution(items),
               v7_plans(items), v8_source_urls(items),
               v9_footage_window(), v10_footage_crop(), v11_footage_hash(),
               v12_footage_scope(), v13_render_not_clipped(),
               v14_shorts_attribution(), v15_shorts_caption_crop(),
               v20_cadence_schedule(), v21_no_boilerplate(items=items),
               v23_chapters_compliant(),
               v24_render_duration_floor(), v25_domain_abstraction(),
               v27_lanes_see_every_domain(), v28_lane_interpreters(),
               v29_material_image_rights(), v30_cloud_visibility(),
               v31_render_has_thumbnail(),
               v32_scheduled_pov_is_hers(),
               v40_pov_assignment_integrity(),
               v71_queued_pov_traced(),
               v72_food_one_definition(),
               v73_every_lane_has_a_runner(),
               v33_every_domain_is_harvested(),
               v34_niche_lifecycle_is_acted_on(),
               v35_digest_reaches_her(),
               v37_runtime_target_and_self_heal(),
               v38_no_duplicate_or_zombie_schedule(),
               v39_queue_depth_is_remaining_not_scored(),
               v42_authored_domain_is_allocated(items),
               v43_queue_asks_distinct_questions(items),
               v44_opening_payoff_first(items),
               v45_nothing_waits_on_the_owner(),
               v74_nothing_paid_rule(),
               v46_shorts_handoff(),
               v47_longform_title(items),
               v48_thumbnail_contract(),
               v49_lengthen_splice(),
               v50_repackage_state(),
               v51_channel_branding(),
               v60_description_search_block(),
               v52_food_domain(),
               v53_food_preset(),
               v54_food_voice_sound(),
               v55_food_episode(),
               v70_demand_verdict(),
               v75_plan_domain(),
               v76_one_question()]
    rows = [r.as_dict() for r in results]
    return all(r.ok for r in results), rows


def v75_plan_domain(plans_dir: Path | None = None, live: set | None = None) -> Result:
    """V75 - a domain's graphics never appear in another domain's video.

    CONFIRMED 2026-11-01 (the owner's screenshot): the rice Short showed the
    deep-sea "CHALLENGER DEEP ... METRES" depth gauge - the planner chose its
    signal table from HWK_DOMAIN (unset in the batch's plan step, default deep
    sea) and had no food row. Fails any plan of an episode whose long-form is
    not yet uploaded that draws another domain's segment (visuals/plan_domain.py
    SEGMENT_DOMAINS) or an agnostic card on its ocean defaults; a live video's
    plan is a note (forward only). Self-checks the detector on a fixture and
    that the planner plans a non-ocean script with no ocean graphic.
    Hard-fails on zero plans."""
    r = Result("V75 plan-domain")
    sys.path.insert(0, str(ROOT / "visuals"))
    import plan_domain as _pd                              # noqa: PLC0415
    fx = [{"segment": "depth_descent", "args": {}}, {"segment": "text_beat", "args": {}},
          {"segment": "stat_card", "args": {}}]
    if [i for i, _s, _w in _pd.foreign(fx, _pd.FOOD)] != [0, 2]:
        r.fail("self-check: the detector does not see an ocean gauge (or an "
               "ocean-default stat card) in a food plan")
    if _pd.foreign(fx[:2], _pd.DEEP):
        r.fail("self-check: the detector flags deep sea's own gauge")
    import planner as _pl                                  # noqa: PLC0415
    for slug, dom in (("why-does-rice-get-sticky", _pd.FOOD),
                      ("how-hot-does-a-welding-arc-get", _pd.MAT)):
        sp = ROOT / "scripts" / f"{slug}.md"
        if sp.exists():
            r.examined += 1
            bad = _pd.foreign(_pl.plan(str(sp)), dom)
            if bad:
                r.fail(f"self-check: planner.plan({slug}) still draws "
                       f"{sorted({x[1] for x in bad})} in a {dom} video")
    got = _pd.check(plans_dir, live)
    r.examined += got["examined"]
    if not got["examined"]:
        r.fail("no plan examined: V75 cannot reach what it governs")
    for slug, bad in sorted(got["bad"].items()):
        r.fail(f"{slug}: {len(bad)} beat(s) draw another domain's graphics "
               f"({bad[0][2]}, beat {bad[0][0]}) - visuals/plan_domain.py sweep")
    for slug, bad in sorted(got["live"].items()):
        r.note(f"{slug} is live with {sorted({x[1] for x in bad})} (forward only; "
               f"its Shorts drop those beats)")
    return r


ONE_QUESTION_LIVE = "2026-11-03"   # first upload day under the one-question code


def v76_one_question(led: dict | None = None, sled: dict | None = None,
                     record_path: Path | None = None) -> Result:
    """V76 - one plain question per video (owner, 2 Nov 2026).

    Every title path makes one question: titles.title_for for every queued
    query, a rank-2 cut with a statement chapter, and the owner's 19 approved
    titles all pass titles.one_question_problems, while the shapes it replaced
    ("— and how we know", "subject: chapter statement", a claim) fail. Every
    long-form and Short uploaded from ONE_QUESTION_LIVE carries a one-question
    title; the 25 Oct-2 Nov backfill, once run, read back all 19 and the
    ledgers carry the approved titles; a question-photo thumbnail set holds
    its contract. Hard-fails on zero items."""
    r = Result("V76 one-question")
    import titles as _T                                    # noqa: PLC0415
    sys.path.insert(0, str(ROOT / "loop" / "tools"))
    import one_question_backfill as _B                     # noqa: PLC0415
    for bad in ("Why does rice get sticky — and how we know",
                "The deepest part of the ocean: what a depth number leaves out",
                "Damascus steel is not better now",
                "What is a black smoker and why does it not boil?"):
        r.examined += 1
        if not _T.one_question_problems(bad):
            r.fail(f"self-check: {bad!r} passes as one question")
    for _k, slug, t in _B.APPROVED:
        r.examined += 1
        if _T.one_question_problems(t):
            r.fail(f"self-check: the owner's approved {t!r} fails: "
                   f"{_T.one_question_problems(t)[0]}")
    cut = _T.title_for_cut("what is the deepest part of the ocean", "", 2,
                           "What a depth number leaves out")
    if _T.one_question_problems(cut):
        r.fail(f"a rank-2 cut is titled {cut!r}, not one question")
    try:
        import batch_queue as _bq                          # noqa: PLC0415
        qs = [e.get("query") for e in _bq.queued_entries() if e.get("query")]
    except Exception as e:                                 # noqa: BLE001
        qs = []
        r.note(f"queue unreadable ({e})")
    for q in qs:
        r.examined += 1
        t = _T.title_for(q)
        if _T.one_question_problems(t):
            r.fail(f"title_for({q!r}) = {t!r}: {_T.one_question_problems(t)[0]}")
    led = led if led is not None else read_json(ROOT / "loop" / "state" / "ledger.json", default={})
    sled = sled if sled is not None else read_json(ROOT / "loop" / "state" / "shorts_ledger.json", default={})
    for kind, doc in (("long-form", led), ("Short", sled)):
        for row in doc.get("published") or []:
            if (row.get("uploaded_at") or "")[:10] >= ONE_QUESTION_LIVE and row.get("video_id"):
                r.examined += 1
                pr = _T.one_question_problems(row.get("title") or "")
                if pr:
                    r.fail(f"{kind} {row['video_id']} ({row.get('slug')}) uploaded "
                           f"{row['uploaded_at'][:10]} titled {row.get('title')!r}: {pr[0]}")
    rec_p = record_path or _B.RECORD
    if rec_p.exists():
        rec = read_json(rec_p, default={})
        vids = rec.get("videos") or {}
        r.examined += len(vids)
        if len(vids) != len(_B.APPROVED) or not all(v.get("applied") for v in vids.values()):
            r.fail(f"one-question backfill: {sum(1 for v in vids.values() if v.get('applied'))}"
                   f" of {len(_B.APPROVED)} read back the approved title")
        titled = {row.get("video_id"): row.get("title")
                  for doc in (led, sled) for row in doc.get("published") or []}
        for vid, v in vids.items():
            if v.get("applied") and titled.get(vid) != v.get("approved"):
                r.fail(f"{vid} ({v.get('slug')}): ledger says {titled.get(vid)!r}, "
                       f"YouTube read back {v.get('approved')!r}")
    else:
        r.note("the 25 Oct-2 Nov backfill has not run yet "
               "(loop/tools/one_question_backfill.py)")
    sys.path.insert(0, str(ROOT / "visuals"))
    import thumb_contract as _TC                           # noqa: PLC0415
    for slug in _TC.contract_slugs():
        c = read_json(Path(_TC.VARIANTS_DIR) / slug / "contract.json", default={})
        if c.get("layout") == "question-photo-v1":
            r.examined += 1
            for x in _TC.verify(slug):
                r.fail(x)
    if not r.examined:
        r.fail("V76 examined nothing")
    return r


def v72_food_one_definition() -> Result:
    """V72: one definition of a food video, read by producer and contract (#235).

    loop/batch_queue.is_food is the only test of "food". This holds the
    repository to it: no food-science queue row is in the Monday lane's
    unwritten_entries() or the Mac batch's written_entries() (only the food
    pipeline makes a food video, and its stitch writes the episode spec), and
    every food row without a passing spec is held by loop/backfill.food_hold
    by name - so the producer and the upload contract cannot disagree about
    which slugs are food again. Zero food rows is a hard fail, never a pass.
    """
    r = Result("V72 food-one-definition")
    import batch_queue as _bq                               # noqa: PLC0415
    import backfill as _bf                                  # noqa: PLC0415
    monday = {x["slug"] for x in _bq.unwritten_entries()}
    batch = {x["slug"] for x in _bq.written_entries()}
    rows = [x for x in _bq._raw_entries() if _bq.is_food(x)]
    for x in rows:
        s = x["slug"]
        r.examined += 1
        if s in monday:
            r.fail(f"{s}: a food row is the Monday lane's to author (unwritten_entries)")
        if s in batch:
            r.fail(f"{s}: a food row is the Mac batch's to render (written_entries)")
        if _bq.food_batch_made(s) and not _bf.food_hold(s):
            r.fail(f"{s}: made by the batch, and the food contract would ship it")
    if not rows:
        r.fail("no food-science queue row found: V72 cannot reach what it governs")
    return r


def v73_every_lane_has_a_runner(lanes: dict | None = None, workflows_dir: Path | None = None,
                                installer: Path | None = None, config: dict | None = None,
                                loaded: set | None = None) -> Result:
    """V73: every scheduled lane has a runner, every runner is a listed lane,
    and every rotation domain is authored AND rendered by one (loop/lanes.py).

    THE DEFECT CLASS: "exists but nothing invokes it". 2026-10-25: food had its
    rotation days, its pipeline and its upload contract, and NO runner - its
    episodes appeared only when a session made one by hand. Asserted from the
    files that actually schedule things (the workflow YAML, the plists the
    installer writes), never from prose. On this Mac each launchd lane's agent
    must also be LOADED (`launchctl list`); elsewhere (CI) that half is a note.
    Arguments exist for the negative proofs (loop/tests/test_every_lane_has_a_runner.py).
    Hard-fails when it examines zero lanes.
    """
    import plistlib                                         # noqa: PLC0415
    import re as _re                                        # noqa: PLC0415
    import subprocess as _sp                                # noqa: PLC0415
    r = Result("V73 every-lane-has-a-runner")
    if lanes is None:
        import lanes as _lanes                              # noqa: PLC0415
        lanes = _lanes.LANES
    wf_dir = workflows_dir or ROOT / ".github" / "workflows"
    inst = installer or ROOT / "bin" / "loop-install-launchd.sh"
    cfg = config if config is not None else read_json(ROOT / "loop" / "config.json")
    if not lanes:
        r.fail("loop/lanes.py lists no lanes: V73 cannot reach what it governs")
        return r

    def crons(text: str) -> list[str]:
        return [m.group(1) for m in _re.finditer(r"^\s*-\s*cron:\s*['\"]([^'\"]+)['\"]", text, _re.M)]

    itext = inst.read_text() if inst.exists() else ""
    m = _re.search(r'^AGENT_NAMES="([^"]*)"', itext, _re.M)
    agents = set(m.group(1).split()) if m else set()
    if not m:
        r.fail(f"{inst.name}: no AGENT_NAMES line - the launchd runners cannot be read")
    if loaded is None and sys.platform == "darwin" and os.environ.get("HWK_V73_LOADED", "1") != "0" \
            and (Path.home() / "Library" / "LaunchAgents").exists():
        out = _sp.run(["launchctl", "list"], capture_output=True, text=True).stdout
        loaded = {ln.split()[-1].removeprefix("com.howweknow.") for ln in out.splitlines()
                  if "com.howweknow." in ln}

    for name, lane in sorted(lanes.items()):
        r.examined += 1
        entry = lane.get("entry") or ""
        if not entry or not (ROOT / entry).exists():
            r.fail(f"{name}: entry {entry!r} does not exist")
        if lane.get("runner") == "workflow":
            wf = wf_dir / lane.get("file", "")
            if not wf.exists():
                r.fail(f"{name}: runner {wf.name} does not exist - a lane nothing invokes")
                continue
            text = wf.read_text()
            if not crons(text):
                r.fail(f"{name}: {wf.name} has no uncommented schedule cron - nothing fires it")
            if entry and entry not in text:
                r.fail(f"{name}: {wf.name} never invokes {entry}")
        elif lane.get("runner") == "launchd":
            ag = lane.get("agent", "")
            if ag not in agents:
                r.fail(f"{name}: agent {ag!r} is not in {inst.name} AGENT_NAMES - never installed")
                continue
            try:
                raw = _sp.run(["bash", str(inst), "--plist", ag], capture_output=True,
                              text=True, timeout=30).stdout
                pl = plistlib.loads(raw.encode())
            except Exception as e:                          # noqa: BLE001
                r.fail(f"{name}: the {ag} plist does not parse ({str(e)[:80]})")
                continue
            if not (pl.get("StartCalendarInterval") or pl.get("StartInterval")):
                r.fail(f"{name}: the {ag} plist has no schedule - nothing fires it")
            cmd = " ".join(pl.get("ProgramArguments") or [])
            if entry and entry not in cmd:
                r.fail(f"{name}: the {ag} plist runs {cmd[-60:]!r}, not {entry}")
            if entry and (ROOT / entry).exists() and not os.access(ROOT / entry, os.X_OK):
                r.fail(f"{name}: {entry} is not executable - launchd cannot run it")
            if loaded is not None and ag not in loaded:
                r.fail(f"{name}: com.howweknow.{ag} is not loaded on this Mac - installed in "
                       f"the repository, invoked by nothing (bin/loop-install-launchd.sh --install)")
        else:
            r.fail(f"{name}: unknown runner {lane.get('runner')!r}")
    if loaded is None:
        r.note("launchd load state not checked off the Mac")

    # both ways: a runner the list does not name is a lane nobody governs
    listed_wf = {x.get("file") for x in lanes.values() if x.get("runner") == "workflow"}
    for wf in sorted(wf_dir.glob("*.yml")):
        r.examined += 1
        if crons(wf.read_text()) and wf.name not in listed_wf:
            r.fail(f"{wf.name} is scheduled and is not a lane in loop/lanes.py")
    listed_ag = {x.get("agent") for x in lanes.values() if x.get("runner") == "launchd"}
    for ag in sorted(agents - listed_ag):
        r.fail(f"launchd agent {ag!r} is installed and is not a lane in loop/lanes.py")

    # every rotation domain is authored AND rendered by a scheduled lane
    rot = ((cfg.get("cadence") or {}).get("rotation") or {}).get("weekdays") or {}
    doms = sorted({d for d in rot.values() if d})
    if not doms:
        r.fail("cadence.rotation names no domain: the coverage half examined nothing")
    for d in doms:
        r.examined += 1
        for need in ("author", "render"):
            if not any(x.get("makes") == need and d in (x.get("domains") or [])
                       for x in lanes.values()):
                r.fail(f"{d} has rotation days and no scheduled lane that {need}s it - "
                       f"its episodes exist only when someone makes one by hand")
    return r


def main() -> int:
    argv = [a for a in sys.argv[1:] if a != "--reach"]
    if "--reach" in sys.argv:
        ok, rows = run_reach()
    else:
        q = read_json(Path(argv[0]) if argv
                      else ROOT / "loop" / "render_queue.json")
        items = q["items"]
        ok, rows = run_all(items)
    for row in rows:
        print(f"{row['status']:<16} {row['validator']:<22} "
              f"examined {row['examined']}")
        for f in row["failures"]:
            print(f"    ✗ {f}")
        for st_ in row.get("stops") or []:
            print(f"    ■ NAMED STOP [{st_['code']}] {st_['message']}")
            for item in st_["items"]:
                print(f"        - {item}")
        for n in row["notes"]:
            print(f"    · {n}")
    print(json.dumps({"all_passed": ok}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
