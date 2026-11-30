# RUNBOOK

> **Nothing waits on the owner. A finding becomes an action with a measurement, never a question. Only a secret or an account she alone holds may stop, and that stop is green and self-explaining.**

**Say "runbook howweknow" and this is the page.** Everything you personally have to do for
How We Know, and nothing else. Reference detail lives in
[`docs/OPERATING-MANUAL.md`](docs/OPERATING-MANUAL.md); the locked strategy lives
in [`docs/CHANNEL-PLAN.md`](docs/CHANNEL-PLAN.md).

Last true: 2026-09-23.

---

## The whole loop, plainly

```
0.  Cloud scores/refills the queue every Saturday          you: nothing
1.  Cloud writes scripts every Monday                       you: nothing
2.  The Mac narrates and renders every night, unattended    you: nothing
3.  Cloud uploads, schedules and publishes                  you: nothing
```

**Nothing here is a step you take.** `com.howweknow.batch`
(`~/Library/LaunchAgents/com.howweknow.batch.plist`) fires on this Mac every
night at **23:00** and runs `bin/batch-session.sh` itself — narrates whatever
has no audio, renders whatever has audio but no video, and pushes the results
to R2 for the cloud to upload. This changed on 2026-09-04, when materials
became a second domain and the batch first needed to run unattended overnight
rather than whenever she happened to start it; before that date step 2 really
was a command she ran. As of this writing (2026-09-23) it is loaded, valid
(`plutil -lint` on both installed plists passes) and running: last night's
`batch.log` shows it fired at 23:00 and completed its pass.

**At 22:55 the Mac quits Chrome, Signal and Spotify by itself** (`com.howweknow.nightquit`, your decision of 2026-10-03): this is an 8 GB machine and the voice model was swapping behind Chrome on five of seven nights. Reopen them in the morning; Chrome restores your tabs.

**All you have to do is leave the Mac open at night, plugged in.** A launchd
*Agent* (not a daemon) only fires while a user session is logged in — asleep or
shut down, it does not run. This Mac's `pmset` sleep timer is already set to
`0` on both AC and battery, so it stays awake as long as the lid is open; a
*closed* lid still sleeps it regardless of that setting. If the lid is closed
at 23:00, the batch simply skips that night — nothing breaks, nothing is
lost, and `bin/batch-session.sh` resumes wherever it left off the next time it
gets to run, because it is resumable by construction.

You can still run it by hand any time — to catch up after a few closed-lid
nights, to preview what it would do, or to render a specific week early:

```bash
cd ~/GitHub/how-we-know
bin/batch-session.sh                 # same thing the 23:00 timer runs
bin/batch-session.sh --dry-run       # preview: is there work for me?
bin/batch-session.sh --max-episodes 4   # just this week, not the whole queue
```

Step 1 draws from whatever Saturday's scoring pass (step 0) ranked. If a
domain's queue ever runs fully dry, step 0 is also what refills it — see "A
domain's scored queue running completely dry" below.

---

## The nightly batch, in detail

What the 23:00 timer (or a by-hand run) does:

- It narrates every script that has no audio, renders every episode that has
  audio but no video, and pushes the results out for uploading.
- **~1.2 hours narration + ~12 minutes render per episode.** A full 16-episode
  batch is about **22 hours** — spread automatically across as many nights as
  it takes, since it is resumable and simply picks up where it left off.
- It holds the Mac awake itself (`caffeinate -dimsu`) for the run, and stops
  needing it once it is done for the night.
- It **skips whatever is already done**, so an interrupted run is re-run, not
  restarted. A closed lid one night is survivable; it just continues the next.

When it finishes it prints `V13 ... CLEAN`. That means no video ends before its
own narration does. If it prints failures, tell Claude — do not upload.

### If the Mac restarts or runs flat mid-batch, the night resumes on wake

`com.howweknow.batch-resume` checks every 5 minutes (and at login). If tonight's
batch was cut off — a reboot, the battery ran out — it **continues from the
last completed step**: narration, renders, captions, Shorts, the R2 push and
the footage harvest that already finished are skipped, and a render that was
killed half-written is moved to `renders/interrupted/` and redone. If the Mac
was off at 23:00, it starts the night's batch when it comes back, up to 06:00.

- **Cutoff 09:00.** After that it does not resume — the cloud lanes own the
  day. The unfinished night is noted in the heartbeat and as
  `BATCH_NIGHT_INCOMPLETE` (self-resolving: tonight's 23:00 batch carries on
  from the same place). Narration never runs past 07:00 on a resume.
- **Where it lives:** `loop/state/_local/batch_progress.json` on the Mac (not in
  git); the agent's log is `~/Library/Logs/how-we-know/batch-resume.log`.
  Landed in PR #175.
- **The Mac never sleeps on AC** (owner, 12 Oct 2026: "no sleep and restart on
  wake, I need both"): `sudo pmset -c disablesleep 1` (`pmset -g` shows
  `SleepDisabled 1`), lid closed included. On battery a closed lid still
  sleeps it, which is what resume-on-wake is for.
- The CI sweep's own resume-on-wake (`com.seq.ci-sweep-resume`) lives in
  `seq-bin`, not here.

### If a runway-warning email ever arrives, it means the nightly batch has fallen behind

The warning fires at **four weeks of runway**, not at zero, so the channel keeps
publishing right through it — there is no rush and no gap. But since rendering
is automatic every night, this email should be rare: it means several nights
in a row the Mac was asleep, shut, or the batch is failing. Check
`launchctl list | grep howweknow` and `tail ~/Library/Logs/how-we-know/batch.err`
first; running `bin/batch-session.sh` by hand catches it up regardless of cause.

---

## Shorts run themselves

**51 Shorts cut, no approval step.** All three ranked chapters per episode
publish automatically in the evening slot. You do not review them.

**They now go out at 9 a week, not 4** (your decision, 2 September). That is
about **five to six weeks of runway** rather than twelve. The Mac's nightly
batch cuts Shorts from every newly rendered episode, so the shelf refills
itself; Shorts stay in the current cut format (decided 2026-09-25 and logged,
not pending on you). `SHORTS_INVENTORY_EXHAUSTED` is a green note, not a
question.

If you ever spot a bad one, that is the only manual lever:

```bash
.venv/bin/python loop/shorts_approval.py reject <file.mp4>
```

That keeps it off the channel permanently. Nothing needs approving for Shorts to
publish — the veto is the exception, not the workflow.

**Every Short hands its viewer to its episode — nothing for you to do.**
Decided 3 October: almost all of the channel's views come from Shorts, so each
one now points home. Twice a day, after the morning upload lane and the evening
Shorts lane, `loop/handoff.py` reads what is public on the channel and makes
sure that:

- every public Short's description **opens with `Full episode: https://youtu.be/…`**
  and the episode's question (a Short that goes out before its episode airs
  waits as `pending` and is finished the run after the episode goes public);
- every public Short carries **one comment from the channel** with the same
  question and link — once, never pinned, recorded so it is never repeated;
- every public episode's description ends with a **"Shorts from this episode:"**
  list;
- every public video is in its domain playlist — **Deep Sea Science** or
  **Materials & Manufacturing** — and each playlist has a channel section.

It spends YouTube quota only after the day's upload and Shorts are safe, so a
big day finishes the next morning (`HANDOFF_QUOTA_DEFERRED`, green).
`HANDOFF_UP_TO_DATE` is the normal quiet result. Validator V46 fails only when a
Short and its episode have both been public for a day and a half with no link.
To see the plan without writing anything:

```bash
.venv/bin/python loop/handoff.py --dry-run
```

---

## You should never get a "named stop" email again

Changed 2026-09-08, on your instruction. A named stop used to arrive as a **red
build in your inbox**, whatever it was about. Some of those were worth sending
and most were not — the worst one asked you to open the laptop and type a
command to produce a file the server was already holding every ingredient for.

Every halt this system can take is one of three things (`loop/stop_classes.py`,
validator V45, checks every one):

| | What happens | You see |
|---|---|---|
| **Automated policy** | The loop acts on a written rule and logs it | nothing, or a line in the Sunday email |
| **A key or account only you hold** | The run stays **green** | one line at the top of the Sunday email, under **🔑 Needs your key or account** |
| **Something is actually broken** | The run goes red | an email |

**Nothing waits on a decision from you.** A finding becomes an action with a
measurement: the 2026-09-25 retention finding became the opening rule
(`loop/opening.py`: the payoff in the first 30 seconds of every new script,
compared against the old videos after four weeks, switched automatically if it
does not win).

**What is genuinely yours, and nothing else is:** a YouTube consent that has
expired or been revoked, a channel-level flag from YouTube itself, an API key
or account with no credit, a repository secret a new lane needs, and the Mac
being awake with its lid open at 23:00. That is the whole list.

**The one email you did get, and what it meant (2026-10-03).** GitHub mailed you
an issue titled `loop: shorts-cloud needs you` after the cloud Shorts lane found
an empty shelf seven nights running (`NO_SHORTS_SHELVED`). That is the third row
of the table: something was actually broken, and it was on the Mac. The nightly
batch was dying at its captions step for six nights and never reached the step
that cuts and shelves Shorts (fixed at source in #137: a caption failure is now
one episode's gap, never the night's). An empty shelf always means the Mac did
not get that far — `grep 'shorts: cut what is rendered' ~/Library/Logs/how-we-know/batch.log`
shows which nights did. The stop clears itself the first night the batch gets
through; the issue is closed by hand once it has.

### What now fixes itself, that did not before

- **Captions.** Every episode's subtitle file is built automatically, in the
  cloud, from what is already in the repository — no laptop involved. The
  batch you run also builds them for anything it narrates, in the same pass.
- **Thumbnails.** A finished episode without one used to be invisible to the
  uploader forever. Any render missing a thumbnail now gets one.
- **The producer POV beat.** Where a script's first-person line was written by
  the model rather than taken from your own interviews, it is swapped for a
  real line from your bank and the episode is rebuilt. Nothing is ever added to
  that bank without you — matching is automatic, approving is not.
- **The circuit breaker.** It re-tests its own cause and closes as soon as the
  cause has passed. It also reports one problem once, however many lanes it halts.
- **A corrupted internal file.** Restored from the last good copy, silently.
- **A domain's scored queue running completely dry** — every stage of
  `research/publish_order*.json` empty for that domain, not just thin. This is
  worse than the runway warning below (which means "scripts exist, nothing is
  rendered yet") and worse than `CADENCE_SCALE_WITHHELD` (which means "not
  enough runway to raise the rate") — total exhaustion means there is nothing
  queued at any stage for that domain, so `bin/batch-session.sh` has nothing to
  act on even if you run it. `loop/score.py:score_new_domains()`, added
  2026-09-17, fixes this on its own every Saturday: it mines real
  YouTube-autocomplete candidates for any allocated domain with zero queue
  depth and scores them through the same gate every other topic goes through —
  no shortcut for being empty. Since 2026-09-25 it also refills a domain
  whose queue is merely THIN — fewer than 4 unwritten topics that are not
  repeats of episodes already aired — and keeps widening its sources until
  it clears 4, or names `DOMAIN_QUEUE_THIN` (green, three Saturdays before
  it goes red). It retries automatically for up to three
  Saturdays on a quota stop (`NEW_DOMAIN_QUOTA`) before it becomes your
  problem; see "If a domain's queue can't refill itself" below.

### If a domain's queue can't refill itself

`score_new_domains()` retries a stuck domain for up to **three consecutive
Saturdays** (`loop/stop_policy.json`, `NEW_DOMAIN_QUOTA.max_consecutive`) —
green every time, nothing in your inbox, because a YouTube Data API quota stop
is a normal outcome, not a defect (search costs 100 of the 10,000 free daily
units, and this pass can legitimately run out). If the **same code** stops it
a **fourth** week in a row, `loop/common.py:disposition()` escalates it to a
red build and it finally does reach you: the target is too large to mine
within one Saturday's quota, and the fix named in that email is to run
`research/publish_order_domain.py --domain <name>` by hand with a lower
`--budget`, spreading the mine over two weeks instead of one.

**Re-checked 2026-09-23** — still mid-cycle, not stuck, and unchanged since
the 22 Sep audit: the current streak (`loop/state/stops/_streaks.json`) is
`weekly-score` stopping on `NEW_DOMAIN_QUOTA` for `deep-sea-ocean-science`
twice within ISO week 2026-W38 — a `workflow_dispatch` run on **2026-09-18
23:44 UTC** and the scheduled run on **2026-09-19 10:09 UTC** (count 2 of the
3 allowed). An earlier, separate occurrence on 2026-09-12 (`2026-W37`,
consecutive 1 at the time) does not count toward this streak; something
between the two — most likely the 2026-09-17 `sweep/score-refresh-before-
domain-gate` dispatch — ran clean and reset it, which is exactly how a
self-resolving stop is supposed to behave. Nothing has run since 2026-09-19
10:09; the next Saturday run (2026-09-26) is attempt 3 of 3, still green
either way. **One correction to how this looked in the 22 Sep audit:** the
2026-09-19 stop's own recorded tail is a Python `KeyError: 'median_subscribers'`
in `research/publish_order.py`, not an actual 403/quota response from YouTube —
it was classified as `NEW_DOMAIN_QUOTA` because `loop/score.py`'s
`QUOTA_MARKERS` regex matched the word "quota" somewhere else in that run's
combined output, the same false-positive class the code's own comments warn
about for `KEY_ABSENT_MARKERS`. That means the real cause may not clear on
its own the way a genuine quota reset would — worth a look if `weekly-score`
is still stopping on this after 2026-09-26.

---

## Everything else happens without you

| | |
|---|---|
| Choosing topics, writing scripts | GitHub, weekly |
| Uploading, scheduling, thumbnails | GitHub *(migrating from the Mac now)* |
| Cutting Shorts | GitHub *(migrating from the Mac now)* |
| Publishing on the day | **YouTube itself** |
| Captions + translated titles | GitHub, daily *(new — see below)* |
| Measuring, monthly review + advice email | GitHub, weekly / monthly |

**Videos already uploaded and dated air on their own.** Your laptop can be shut
for a month and everything scheduled still goes out.

### If the Mac is holding something back

**One bad episode no longer stops the others.** A render that fails its check —
too short, or clipped — is **held by name** and everything else still uploads.
The short one heals itself (more sourced narration, re-voiced, re-rendered on
the next batch). You see it as one line in the Sunday email:
`RENDER_HELD: why-is-steel-so-strong — 9.90 min, under the floor`. Nothing for
you to do unless the same line is still there a week later.

**A held episode's Short waits with it** (since 2026-10-03, #138 and #140). The
Shorts lane used to ignore the hold, so a Short could go public days before the
episode it points back to existed on the channel. Now a held episode's Short is
skipped, and if one was already uploaded it sits **private with no date**,
flagged in the Shorts ledger. The evening after the episode's hold lifts, the
lane dates that Short into its next slot by itself. Nothing is deleted and
nothing is yours to do.

**The Mac now reports in.** If it has finished episodes and has not shipped
any for three days, the Sunday email says `MAC_NOT_SHIPPING` and names why.
Before 13 September that silence reached nobody.

**"Nothing shelved" names what it can see** (since 2026-10-03, #143). The
cloud's 09:00 CT upload lane says `NOTHING_SHELVED` when queued episodes are
neither uploaded nor on the R2 shelf. For a week it blamed "narration, render
or push" while the real gap was a finished deep-sea episode pushed **without a
thumbnail** — the batch only knew how to build materials thumbnails. Every
domain builds its own now (`visuals/thumbs_for.py`, one table, tested), and the
stop's **first line** is the blocker the cloud can prove: `N render(s) shelved
without a thumbnail: <slugs>` when that is the case, then the Mac's own
heartbeat (when the batch last ran, how many renders are finished, what the
gate holds), then whatever is genuinely still being narrated or rendered. A Mac
that is producing but behind the queue reads as behind, not stuck. Still
nothing for you to do; it tells whoever reads it where to look.

### What is on the Mac right now

Six timers, all `launchctl`-loaded and `plutil -lint`-valid (batch-resume added 2026-10-12, food and food-resume 2026-10-25):

| Agent | When | What it does |
|---|---|---|
| `com.howweknow.batch` | **daily 23:00** | `bin/batch-session.sh` — narrates, renders, shelves to R2. This is step 2 of "The whole loop, plainly" above; see "The nightly batch, in detail". |
| `com.howweknow.batch-resume` | every 5 min | `bin/batch-session.sh --resume-if-interrupted` — resumes a night a restart or flat battery cut off, until 09:00; otherwise does nothing. |
| `com.howweknow.food` | Tue + Thu 22:58 | `bin/food-session.sh` — renders the week's food episode, holding the batch's lock (one narrator). |
| `com.howweknow.food-resume` | every 5 min, and at login | `bin/food-session.sh --resume-if-interrupted` — a food night that died (a restart, a crash, a kill) is written to `food.log` as `FOOD_RUN_DIED` and resumed while its 07:00 window lasts, at most 3 times; otherwise does nothing. A deliberate stop that must not resume: `.venv/bin/python loop/food_lane.py resume-cancel`. |
| `com.howweknow.nightquit` | daily 22:55 | Quits Chrome, Signal and Spotify before the batch. |
| `com.howweknow.backfill` | daily 09:00 | Uploads the last few of the original 16 pre-cloud-upload episodes. It **stops by itself** when they are done; it does not narrate or render. |

Check any time:

```bash
launchctl list | grep howweknow          # what is scheduled on this Mac
bin/batch-session.sh --dry-run           # is there work for me?
tail ~/Library/Logs/how-we-know/batch.log    # did last night's run finish?
```

---

## Reaching people who do not speak English — nothing for you to do

Added 2026-09-02. Two lanes run after a video is up, both free apart from API
quota:

- **The English subtitle file goes to YouTube.** It was always sitting in
  `captions/`, burned into the picture but never uploaded, so YouTube could not
  read it. It matters more than "some viewers turn subtitles on": Studio says
  *"English subtitles are the default source for auto-translation of subtitles
  and audio."* No track meant no auto-translated subtitles and no auto-dubbed
  audio, in any language.
- **The title and description are rewritten in Spanish, Brazilian Portuguese,
  Hindi, Indonesian and German** — as the phrase someone would really type into
  YouTube, not a word-for-word translation. That is what makes an episode
  findable outside English at all.

Both are aimed at one thing: **long-form watch hours before the Partner
Programme threshold doubles from 4,000 to 8,000 on 2027-02-01.** (Corrected
2026-09-03 — this page said 2026-02-01, a year early; that date has already
passed and nothing changed, which is itself proof it was a typo, not a real
deadline.) Channels admitted before that date keep the 4,000-hour bar. See
"Monetisation, both gates" below for the nearer one.

A third lane, added 2026-09-21, keeps every video's tags and hashtags derived
from its own domain rather than one fixed list — a materials episode no
longer carries "marine biology". Nothing for you to do; it runs daily and
self-heals a future drift on its own.

If you ever want to run them by hand:

```bash
.venv/bin/python loop/captions_lane.py     # upload the subtitle files
.venv/bin/python loop/localize.py          # translated titles + descriptions
.venv/bin/python loop/tags_backfill.py     # derived tags + hashtags
```

All three are safe to re-run: they skip everything already done and cost
nothing on a second run.

---

## One question per video — nothing for you to do

Your rule of 2 November 2026, built as code (mock-up approved that day).

- **Title = one plain question**, nothing else — no "— and how we know", no
  second clause. Shorts and long-form alike; a compilation takes its strongest
  single question. Every title path, including the automatic repackage, obeys it.
- **Thumbnail = a free photo of the subject** (public domain, CC0, or since
  2 Nov a Pixabay/Pexels/Mixkit photo under its free licence; always credited)
  with the question in big white type, "HOW WE KNOW" small at the top.
- **Every new Short opens on that same picture for one second**, then your
  captions carry on.
- **Every video gets a picture the same night:** an episode with
  no free photo of its subject is held (`THUMB_NO_SUBJECT_PHOTO` /
  `SHORT_NO_SUBJECT_PHOTO`), never given the old text card, and every night
  `research/subject_photo.py` searches Pixabay, then Wikimedia Commons, for
  one (free licences only, CC-BY never; credited). Pexels needs a key it does
  not have yet (`PEXELS_KEY_MISSING`); Mixkit has no photos. It never waits for you: it **picks the best
  photo the same night**, or a **drawn card** (a plain illustration of the
  subject in the channel's colours, labelled as one) when there is none. The
  weekly digest lists every photo it picked — reply with the episode to change one.
- **The 19 videos of 25 Oct–2 Nov** were retitled to your approved list
  (`loop/state/one_question_backfill.json`); everything older is untouched.

## Long-form picture: only footage of the subject — nothing for you to do

Your ruling of 3 November 2026: a long video shows **only moving footage or
photos of what its title names**, and nothing else — no text cards, diagrams,
title cards, particle filler, engravings or burned-in captions. The narration
plays over it.

- **Picture first:** each episode gets a shot list once (the filmable subjects
  of its title, free model route, `channel/imagery/shot_lists.json`); the
  footage and photo harvests look for those subjects.
- **Never held for a shortfall:** real clips first, then the same clips slowed
  and re-framed (each at most 3 times), then photos of the subject with a slow
  pan. Only zero footage AND zero photos stops it (`NO_SUBJECT_PICTURE`).
- **Checked before it counts as done:** one frame every 20 s is read for text
  (Apple Vision) and judged by a free vision model; any failing frame stops it
  as `PICTURE_CHECK_FAILED` with the timestamps, and the file is set aside.
- **Captions** go to YouTube as a subtitle track; **credits** go in the description.
- **Low disk:** under 15 GB free the render stops as `LOW_DISK` before writing.

## Long-form repackage — nothing for you to do

Your decisions of 12–13 October 2026, built as code. **Long-form only; Shorts are
untouched. Forward only:** a published video is never re-rendered, re-uploaded,
extended or made private — its title and thumbnail are the only things that change.

- **Titles** (`loop/longform_title.py`): one plain question since 2 Nov (see
  above), at most 40 characters, never "how we know", every word in the
  script. No passing title, no upload — the slug waits a day while
  `loop-repackage` drafts one.
- **Thumbnails** (`visuals/thumb_contract.py`): since 2 Nov the photo + question
  picture above; three variants (different photo or crop, same question), A goes up.
- **New titles and thumbnails on what is already up** (`loop/repackage.py apply`),
  public and scheduled alike, within the day's YouTube allowance.
- **Openings** (`loop/opening.py`): the first sentence is a hook of 15 words or
  fewer; the answer still lands inside 30 seconds.
- **Under ten minutes** (`loop/lengthen.py`, queued scripts only): a new hook is
  spliced onto the untouched body of the render, plus a warm, sourced tail
  ending on the next episode — 10:30 to 11:30 in all.
- **Channel banner, About text, keywords and home shelves** (`loop/channel_branding.py`,
  13 Oct 2026): your original logo and words, three domain pictures underneath;
  candidate B is live, A and C sit in `channel/branding/candidates/`. To switch:
  `.venv/bin/python loop/channel_branding.py --candidate A`. A new domain needs only a
  display name in `channel/branding/branding.json`; validator V51 fails until it is applied.
- **The queue under the hook rule** (`loop/queue_reopen.py`, daily in
  `loop-repackage`): every script not yet uploaded that opens the old way gets
  a new hook-first cold open (the rest untouched); one under ten minutes also
  gets the tail. The Mac's batch binds each one before it narrates
  (`loop/lengthen.py bind`) and re-renders; until then the upload lanes hold
  the episode (`HOOK_REOPEN_PENDING`). Per-slug record:
  `loop/state/lengthen.json`.

---

## The publishing rhythm

- **Long-form: one a day, Monday to Saturday, 10:00 Central** — your three-niche
  rotation of 13 October 2026: Monday and Thursday deep sea, Tuesday and Friday
  materials, Wednesday and Saturday food (empty until the food domain is set
  up), Sunday none. Pinned in local time. `loop/config.json` `cadence.rotation`
  holds it; `per_day` (1) is yours to change.
- **Shorts: 18:00–21:00 local.** Nearly the inverse window — Shorts peak in
  the evening, long-form in the morning.
- **Shorts do not count toward monetisation.** YouTube's 4,000 watch hours come
  from long-form only. Shorts exist to be found; episodes exist to be watched.

---

## The step up to 4 a week, and when it happens

You raised the cadence to **4 long-form and 9 Shorts a week** on 2 September.
Two things are worth knowing and nothing here needs doing.

- **Nothing already scheduled moves.** Fourteen episodes are uploaded, dated and
  airing through **20 October**. The loop only ever hands out dates *after* the
  last one on the calendar, so the first 4-a-week slot is **Friday 23 October** —
  no gap, no double post, nothing re-dated.
- **It starts itself, when the queue can carry it.** There is no date to
  remember and no switch to flip. The loop goes to 4 a week once it has enough
  finished episodes in hand to keep publishing at that rate for a month. Until
  then it keeps publishing at the lower rate and emails you once, saying so.

If you get an email titled **CADENCE_SCALE_WITHHELD**, that is the loop telling
you it is holding at the lower rate because there are not yet enough *finished*
episodes, only scripts. Nothing is broken and nothing has stopped — the same
nightly `com.howweknow.batch` run above closes this on its own as soon as it
renders enough of the backlog. There is nothing to run by hand; if you want to
speed it up, the same batch command works a week at a time:

```bash
bin/batch-session.sh --max-episodes 4
```

**Rendering is faster now regardless:** it overlaps with narration rather than
waiting for it to finish, so a full batch is about 19 hours instead of 22.

## A second domain, on top of deep sea

Added 2026-09-03, live since 2026-09-07. **Materials-and-manufacturing runs ON
TOP of deep sea, not instead of it** — deep sea keeps Sunday and Tuesday,
materials takes Monday and Friday. Nothing for you to do; the loop decides the
split monthly and writes its reasoning to `loop/state/monthly/<month>.md`.

- **Why a second domain at all.** `research/proposed-taxonomy.json` scored 20
  candidate domains; materials ranks lower on demand than deep sea but has
  roughly 4x the commercial-intent share (`research/commercial.json`) — the
  honest trade is **about 3x slower subscriber acquisition** than deep sea in
  exchange for a category advertisers pay more to reach.
- **Each domain needs its own source allowlist and visual identity.** Deep
  sea's approved organisations (NOAA, MBARI, Woods Hole, ...) publish nothing
  about materials science; a new domain names its own public bodies before it
  can cite anything, and gets its own palette so a materials episode does not
  read as the wrong channel.
- **The loop will not scale to 4/week on an empty second queue.** If materials
  has no scored topics yet, the ceiling holds at whatever deep sea alone can
  carry — it will not "average" the two domains' inventory together and scale
  early on a queue that is not really there.
- **Each lane is judged at 30 days** (your call 9 Nov, replacing the 2 Nov
  "30 long videos per topic" rule): watch hours and subscribers per lane, in the
  weekly digest's "Lanes, 30-day check" table. A number not yet measured says
  "not read", never 0.

## Money, the 12-video test — nothing for you to do

- **Both How We Know nights (Mon, Fri) narrate Money** (your call 9 Nov). The cloud writes the next
  of the 12 topics every day at 11:00 (two waiting at most; a topic the free models cannot write that day
  is skipped for the next one and tried again tomorrow); the Mac voices and renders it that night;
  it uploads into the Wednesday or Saturday slot (food's, while food long-forms rest; materials keeps
  Tuesday and Friday for the episodes already dated there). A night with no Money script narrates deep sea instead.
- **Every Money video says "This is not financial advice."**; a draft that gives a tip or promises
  money is refused and redrafted. Pictures are money footage only (trading floors, Wall Street,
  banknotes, vaults, courthouses), never deep sea.
- **Paused meanwhile:** food long-forms and new materials long-forms. Deep sea and materials
  Shorts keep going. Judged on 10 Dec 2026 (30 days) in the digest's lane table.

## Food, the third domain — approved, running

- **It runs itself now (25 October).** Monday the cloud writes the next food episode — three queued
  topics as one "<Food>, <Food>, <Food>: What's Inside?" video (first: **Chili, Coffee, Honey**) — and
  this Mac renders it on **Tuesday and Thursday nights** (`com.howweknow.food`, 22:58, in place of the
  batch on those two nights). **One food episode a week**, shelved by Friday, uploaded private and
  dated into the next Wednesday or Saturday food slot. Nothing to run. The six food videos the
  ordinary batch made stay on the shelf, held, never uploaded and never deleted.

- **You approved the chocolate sample on 13 October** ("MUCH better"); the gate is open
  (`loop/config.json` `domains.sample_gate`). The first full video, **"Bread, Steak, Chocolate:
  What's Inside?"**, is rendered on this Mac in five pieces and stitched, and the cloud upload lane
  schedules it into the first Wednesday or Saturday slot at least 24 hours after it goes up.
- **Your two notes are rules now, measured on every food render:** hands kept rare (a note above
  15 % of screen time, a failure above 30 %) and mesmerising imagery (at least 40 % of every segment
  in slow motion or impossible-scale walls and mirrors). A food video that fails either, or any other
  line of the approved sample's contract, is held by the upload lane by name, never shipped.
- **Thumbnail F** is the published one; D and E are the B and C variants for Test & Compare.
- **Your food interview is the one thing still open, and nothing waits on it:** until the three
  drafted food POV lines are yours (`pov/pov-bank.json`, `pending_approval`), food videos simply have
  no producer-POV line.
- **Real footage keys:** Pixabay reads `~/.config/how-we-know/pixabay.key`. Mixkit's *restricted*
  clips are refused by the footage module (most of its bread clips are restricted); a Pexels key, when
  Pexels issues them again, goes in `pexels.key` beside it - no code change.

## Whisper Almanac, the second channel — 1 step for you, once

The sleep channel (@whisperalmanac) runs on this same machine: scripts in
the cloud for $0, her own cloned whisper on the Mac at night, dim moving
footage, and the same checks. How it works: [`docs/WHISPER_ALMANAC.md`](docs/WHISPER_ALMANAC.md).

| You do, once | Where | Why only you |
|---|---|---|
| **Record 20–30 seconds of steady whispering** (iPhone Voice Memos is fine) and save it as `~/.boss-os/asmr-voice/whisper-sample.m4a` | her Mac | it is your voice; it never goes in a repo |
| **Click Allow** for the channel: `.venv/bin/python auth/whisper_youtube_auth.py`, pick Whisper Almanac | her Mac | your Google sign-in |
| **Click Allow** for the Drive overflow (safety net only): `.venv/bin/python auth/drive_auth.py` | her Mac | your Google sign-in |
| **Turn on monetisation** when YouTube says the channel is eligible | YouTube Studio → Earn | your AdSense and tax details |

- **Nights:** 5 Almanac, 2 How We Know (Mon, Fri); the supply gates decide
  first; without your sample the Almanac nights go to How We Know. Re-check
  6 Dec 2026 with both channels' real views.
- **Uploads:** every night the Mac uploads a finished, checked episode as
  private with a 20:00 Central publish date: **Mon Neville · Tue food history
  · Wed Money · Thu Neville · Fri Psalm Nights** (Psalm Nights took the ocean
  documentary's Friday on 18 Nov 2026: whispered King James scripture, KJV
  only, word for word from `config/kjv/kjv.json`; a finished ocean video goes
  up on a free Tuesday; rotating lane paused; re-check 9 Dec 2026). Titles never say "no AI"
  or "human voiced"; the description says the voice is your own, cloned. If the sign-in ever stops working you get one morning line; the fix is
  `.venv/bin/python auth/whisper_youtube_auth.py`, pick Whisper Almanac.
- **Until the sample exists** the digest shows `WHISPER_SAMPLE_MISSING`
  (green) with the exact place to save the file. Nothing else waits on you.
- **The channel's numbers (since 30 Nov 2026).** `loop/whisper_scorecard.py`
  writes `loop/state/whisper_channel.json` every night, whether or not YouTube
  answers: subscribers, views and per-1,000 (Data API), watch hours, lanes and
  the median views per long episode in its first 14 / 28 days (Analytics).
  A part YouTube refuses keeps its last numbers, stamped `as_of`, with
  Google's own words under `not_read`. If Google says the Analytics API is
  switched off on the Almanac's Cloud project, or the sign-in lacks the
  analytics permission, the Sunday digest's **🔑 Needs your key or account**
  line shows `WHISPER_ANALYTICS_ACCOUNT_NOT_GRANTED` (green) with the one step:
  open the activation link Google returns and click Enable, or re-run
  `.venv/bin/python auth/whisper_youtube_auth.py` and click Allow. Quota or a
  server error is `WHISPER_ANALYTICS_NOT_READ` (retried, red after 7 nights);
  a refusal the code does not know is `WHISPER_ANALYTICS_REFUSED` (red).
- **The Almanac's own Google Cloud project** (`whisper-almanac-uploads`, its
  OAuth client since 16 Nov 2026, PR #393) must have **all three** enabled:
  **YouTube Data API v3** (uploads, `/channels` totals), **YouTube Analytics
  API** (watch hours, lanes, medians, the paint trial) and **YouTube Reporting
  API** (thumbnail click rates). #393 moved the client and recorded none of
  this; 17-30 Nov 2026 Analytics answered 403 every night as a result
  (read 30 Nov: Google's reason `SERVICE_DISABLED` for both Analytics and
  Reporting; the sign-in itself does carry `yt-analytics.readonly`).

## Monetisation, both gates

There are two Partner Programme tiers, not one, and the loop now tracks both
— nearest first:

| | subscribers | long-form hours | unlocks |
|---|---|---|---|
| Expanded YPP | 500 | 3,000 | fan funding (memberships, Super Thanks) — no ads |
| Standard YPP | 1,000 | 4,000 → **8,000 on 2027-02-01** | ads, plus everything Expanded unlocks |

Expanded is the nearer gate — half the subscribers, three-quarters of the
hours — and channels admitted before 2027-02-01 keep the lower 4,000-hour
Standard bar for good. **3,000,000 Shorts views in 90 days is a SEPARATE path
to either tier — Shorts views never add into the long-form hours total.**
`loop/ypp.py` reports progress against both tiers and both routes every
monthly review, nearest gate first.

## The circuit breaker

One flag, `loop/state/breaker.json` (`loop/breaker.py`), halts **publishing**:
every upload to YouTube and the Friday public flip. Mining, ranking, drafting,
narrating and rendering carry on, so nothing has to be rebuilt when it closes.

- **What trips it:** a failing validator in the Monday draft (`validator`),
  retention below the floor for consecutive videos (`retention`), one subject
  area below its floor while others hold (`domain`), a channel strike
  (`strike`), or you by hand (`manual`).
- **One channel per trip (16 Nov 2026).** A trip belongs to How We Know unless
  thrown with `--channel whisper-almanac`; it halts only that channel's lanes.
  A How We Know trip never stops Whisper Almanac's `whisper-upload`
  (`loop/tests/test_breaker_channel_scope.py`).
- **Every cause halts every lane below, Shorts included, with one scope.** A
  retention trip holds the daily Shorts as well as the episodes (decided
  2026-10-12). A `domain` trip (one subject area below its floor while others
  hold) holds back only THAT domain's episodes and Shorts in `cloud-upload`,
  `shorts-cloud` and `backfill`; every other domain keeps publishing (18 Nov
  2026: the materials trip of 13 Nov had stopped deep sea and food for five
  days, and a halted niche could never be re-measured to clear it).
  `breaker.DOMAIN_SCOPED`, `loop/tests/test_breaker_domain_scope.py`.
- **Your publishing floor (18 Nov 2026).** Every channel: at least 7 public
  videos in any 7 days and one every day, Shorts included
  (`config/publish_floor.json`). Checked every day after the 09:00 CT upload
  against YouTube's own public feed (`loop/publish_floor.py`). Below it, you
  get one red **STOPPED** issue per channel (GitHub emails it) naming the gap
  and what is stopping it; it mentions you again every day it lasts and
  closes itself the day the floor is met.
- **What it leaves alone:** anything already uploaded and scheduled on YouTube
  still goes public at its slot. Nothing is un-scheduled.
- **The lanes that honour it** — each calls `breaker.guard()` before it
  touches YouTube and, while it is tripped, ends in the named stop
  `BREAKER_TRIPPED` (the first lane to hit a trip goes red; the rest take
  `BREAKER_TRIPPED_ALREADY_REPORTED` and stay green, because it is one
  problem). One list in code, `breaker.GUARDED`;
  `loop/tests/test_cloud_lanes_honour_breaker.py` proves each lane really
  stops and that this list matches it:
  - `cloud-upload` — `loop-upload-cloud`, daily 09:00
  - `shorts-cloud` — `loop-shorts-cloud`, daily 18:00
  - `fri-publish` — `loop-fri-publish`, Fri 08:00
  - `thu-upload` — `loop/upload.py` on the Mac
  - `backfill` — the Mac's daily backfill upload (`bin/loop-backfill-daily.sh`)
  - `shorts` — the Mac's Shorts upload (`bin/loop-shorts-daily.sh`)
  - `tue-render` — the old weekly render script (`bin/loop-tuesday.sh`); the
    nightly batch renders regardless, as above

  Until 2026-10-12 the two daily cloud lanes and the two Mac upload lanes did
  not ask, so the digest's "Publishing is halted" was true of Friday's flip
  only. It is now true of every lane that publishes.
- **How it closes:** by itself. A validator trip closes at the top of the next
  guarded lane once every validator passes again (and the Monday draft closes
  it the moment its own re-run passes); a retention or domain trip closes on
  the next weekly measurement that no longer sees the breach. Only a strike or
  a manual trip needs `python loop/breaker.py reset --note "<what you fixed>"`.

## Lanes

Every scheduled lane, in the order of a week. Times are Central daylight time
(one hour earlier in winter, CST); the UTC cron the workflow actually carries is
in brackets. "Calls a model?" follows the call graph of `loop/*.py` to
`llm_router.complete()` that `loop/tests/test_claude_subscription_route.py` walks.

Every cron below is written in Central time and carries `timezone: America/Chicago`
(GitHub Actions honours it), so the clock change in March and November no longer
moves a lane. Rebalanced 1 Nov 2026: the entity backlink watch moved Mon → Thu 07:00 CT.

| Lane | When | What it does | Calls a model? |
|---|---|---|---|
| `loop-sat-score` | Sat 05:00 (`0 5 * * 6`) | Runs the research agent's demand/competition pass so the publish order is re-derived on current data every week. | no |
| `loop-sun-rank` | Sun 05:00 (`0 5 * * 0`) | The brain half of the loop: mines demand, ranks it, and proposes the week. | no |
| `loop-sun-digest` | Sun 11:00 (`0 11 * * 0`) | The one email a week, whatever the week was: its subject is one plain sentence, worst problem first (see "Digest" below). | no |
| `loop-mon-draft` | Sun night 00:00 (`0 0 * * 1`) | Builds `loop/render_queue.json` (the only handoff to the Mac), authors any topic that has no script yet (480-minute authoring budget, 500-minute job ceiling, pinned by `loop/tests/test_mon_draft_authoring_budget.py`; done by 08:20 CT, before the 09:00 CT upload lane), promotes validated drafts to `scripts/`, and rebuilds the dashboard. | yes |
| Mac render batch | daily 23:00 on her Mac (launchd, `bin/loop-install-launchd.sh` → `bin/batch-session.sh`) | Narrates every script that has no audio, renders every episode that has audio but no video, and pushes the results out for uploading; it reads `loop/render_queue.json`. | yes — `loop/extend.py` heals short episodes; the $0 route only, the Mac holds no subscription token |
| `loop-food-author` | Mon 14:00 (`0 14 * * 1`) | The food lane's cloud half: writes the next food episode (three queued food topics as one "<Food>, <Food>, <Food>: What's Inside?" script), a footage kit per food and its queue row; one episode in flight at a time (`loop/food_author.py`). | yes — the same $0 route as mon-draft |
| Mac food nights | Tue + Thu 22:58 on her Mac (launchd `com.howweknow.food` → `bin/food-session.sh`) | Footage, voice, render and stitch of that food episode, held to the food contract, then shelved for the upload lane. Holds the batch's lock, so the batch stands down those two nights. | no |
| `loop-upload-cloud` | daily 09:00 (`0 9 * * *`) | Pulls the next pending episode's render and thumbnail from Cloudflare R2 and uploads it to YouTube as private with its publish date. Halts while the circuit breaker is tripped (`BREAKER_TRIPPED`). | no |
| `loop-reach` | daily 10:00 (`0 10 * * *`) | Non-English reach plus discovery metadata: English captions, localized titles and descriptions, tags. | yes (localization) |
| `loop-shorts-cloud` | daily 18:00 (`0 18 * * *`) | Pulls a verified Short from R2 and uploads it to YouTube as private with its evening slot. Halts while the circuit breaker is tripped (`BREAKER_TRIPPED`). | no |
| `loop-repackage` | daily 18:30 (`30 18 * * *`) + apply-only 03:30 (`30 3 * * 0,2-6`, first in the PT quota day) | Long-form repackage (your decisions of 12-13 Oct 2026), forward only: drafts a passing long-form title for every script not yet uploaded and puts new titles and contract thumbnails on videos already up (public or scheduled). Dispatched with `reschedule=true` it re-dates scheduled videos onto the rotation. Never uploads, deletes or privates anything. | yes (long-form titles) |
| `loop-demand` | daily 08:30 (`30 8 * * *`); the email Mondays in the same run | Phase 4: per-video demand for every public long-form video, the verdict against your floors, an automatic second title and thumbnail for a video failing every bar after 7 days (two rounds at most), and the Monday demand email (see "Demand" below). | yes (a second-packaging title) |
| `loop-fri-publish` | Fri 08:00 (`0 8 * * 5`) | Flips private uploads to public, but only against a receipt proving the upload happened. Halts while the circuit breaker is tripped (`BREAKER_TRIPPED`). | no |
| `loop-fri-measure` | Fri 16:00 (`0 16 * * 5`) | Pulls retention and RPM, writes measurement, and can trip the circuit breaker. | no |
| `loop-imagery-harvest` | Fri 23:00 (`0 23 * * 5`) | Grows the rights-cleared footage pool ahead of demand. | no |
| `loop-quarterly-taxonomy-refresh` | 1st of Jan/Apr/Jul/Oct 03:00 (`0 3 1 1,4,7,10 *`) | Refreshes the ranked candidate-niche taxonomy the next domain is drawn from. | no |
| `loop-override` | manual (an issue opened or edited) | The veto path: a row dropped from the dashboard opens a prefilled issue and this ingests it. | no |
| `loop-monthly-review` | 1st 02:12 (`12 2 1 * *`) — its own `main-automation` queue | Reads a month of measurement, says what to change, and sends the monthly email (see "Monthly email" below). | yes (the advisory and the email's paragraph) |

Every lane above except the Mac batch and the monthly review shares the one
`loop-state` concurrency queue, and GitHub keeps only one waiting run per group,
so a long lane can push the next waiting one out of the queue. That is why the
Monday authoring budget ends well before the 09:00 upload lane.

## Model route

The order, decided in code (`loop/llm_router.py`, `config/llm_routing.json`):

1. **Gemini free tier first**, with your AI Studio key (`GEMINI_API_KEY`).
   Strongest current free models seed the order in `gemini_route.models`.
   Failures move to the next model. Never enable billing on this project.
   **Data rule:** free-tier prompts may improve Google's products: channel
   scripts only, never confidential data (LP names, deal terms).
2. **Curated $0 OpenRouter models second**, from `config/llm_routing.json`.
   The dated `why` fields explain the benchmark evidence for each selection.
   Standing ranks models within each tier; Gemini always precedes OpenRouter.
3. **Claude subscription last**, via `CLAUDE_CODE_OAUTH_TOKEN` and the
   headless CLI (`claude -p --model opus`, never `--bare`). Asked only after
   the available free models fail or their drafts fail validation. Prepaid,
   no per-call bill. Failed drafts are excluded from subsequent draft calls.
4. **No paid fallback.** `max_cost_usd: 0`, `paid_fallback: false`, OpenRouter
   max price 0 and its $0 key limit remain enforced. Named stops remain.

**Why:** owner 2026-11-02: "free models first, claude last -- but let's be
picky about which free models, like gemini and good ones." Supersedes the
12 Oct subscription-first ruling.

**Request shape (PR #171):** every OpenRouter request caps hidden reasoning at
2,000 tokens (`reasoning_max_tokens`) inside `max_tokens` 24,000, so reasoning
models stop thinking and write. When a draft's only problems are dead source
links, the next attempt is a citation-repair turn ("replace these N URLs,
change nothing else") instead of a full rewrite. The config's first model is
not a preference (`effective_preference()`, PR #167): only an explicit
`$OPENROUTER_MODEL` jumps the queue, so Gemini always runs before OpenRouter.

**Which lanes carry it:** every workflow whose stage can reach the router. The
list is not kept here; `loop/tests/test_claude_subscription_route.py` derives it
from the code and fails if any such lane lacks the pinned CLI or either secret
(`CLAUDE_CODE_OAUTH_TOKEN`, `GEMINI_API_KEY`), or if any other lane passes one. The "Calls a model?" column above is the
same derivation.

**Rotating the token** (valid one year; the current one was created 12 Oct
2026, so it expires **12 Oct 2027**):

```bash
claude setup-token
gh secret set CLAUDE_CODE_OAUTH_TOKEN -R seq23/how-we-know
```

**When it is missing or expired** nothing breaks and nothing emails you: every
call falls through to the $0 route on its own. The trace is one
`[claude-route] … — falling back to the $0 route` line in the stage log, and the
print-only step **"Probe the Claude subscription tier"** in each lane shows
`success is_error=False 'ok'` when the token works.

### Fallback standing

The order of the free models (Gemini when keyed, then the OpenRouter list) is
**measured, not guessed**. `config/llm_routing.json` is the roster; the ledger
only reorders it and never adds a model.

- **What is recorded:** every free-model call outcome (answered, empty, error,
  rate-limited, timeout) and every Monday draft verdict (passed, failed
  validation) lands in `loop/state/llm_route_ledger.json`, last 20 per model,
  with time, latency and lane. Never a prompt, draft, key or the subscription.
- **How it ranks** (last 12 events per model; pass rate = passed ÷ judged,
  where judged = passed + failed validation + empty + error + timeout +
  rate-limited; an answer with no verdict yet counts as neither):
  1. **MEASURED-GOOD** — at least 4 judged, pass rate ≥ 0.5: best pass rate
     first, then fastest.
  2. **UNMEASURED** — fewer than 4 judged: config order.
  3. **MEASURED-BAD** — at least 4 judged, pass rate < 0.5: best pass rate first.
  No data at all = exactly the config order. A lane's preferred model (the one
  that answered the last attempt on a topic) still goes first unless it is
  MEASURED-BAD; then it keeps its measured place.
- **See it:** `python3 loop/llm_router.py standing`. The Monday lane prints the
  same table (`[free-route standing]` lines) at stage start, so each run log
  shows the order it used.
- **Seed (12 Oct 2026, PR #171):** the ledger was seeded from the free-model
  bench (`research/free_model_bench/2026-10-12.md`) plus that day's production
  runs. Standing at the end of 12 Oct (`standing` with the Gemini key set):

  | # | Model | Bucket | Judged | Pass rate |
  |---|---|---|---|---|
  | 1 | `gemini/gemini-2.5-flash-lite` | UNMEASURED | 1 | 0.00 |
  | 2 | `gemini/gemini-3-flash-preview` | MEASURED-BAD | 5 | 0.20 (best) |
  | 3 | `gemini/gemini-2.5-flash` | MEASURED-BAD | 8 | 0.00 |
  | 4 | `gemini/gemini-3.5-flash-lite` | MEASURED-BAD | 4 | 0.00 |
  | 5 | `gemini/gemini-3.5-flash` | MEASURED-BAD | 5 | 0.00 |
  | 6 | `nvidia/nemotron-3-ultra-550b-a55b:free` | MEASURED-BAD | 8 | 0.00 |
  | 7 | `nvidia/nemotron-3-super-120b-a12b:free` | MEASURED-BAD | 9 | 0.00 |
  | 8 | `google/gemma-4-31b-it:free` | MEASURED-BAD | 5 | 0.00 |
  | 9 | `google/gemma-4-26b-a4b-it:free` | MEASURED-BAD | 5 | 0.00 |

  Every free model is MEASURED-BAD except the one not yet measured: no $0
  model writes a passing script yet, so the subscription tier is the writer
  and the free list is a fallback. Read the live order from the command, not
  this table.
- **The pin:** `loop/tests/test_measured_fallback.py`. Concurrent lanes'
  ledger commits merge as a union (`loop/tools/merge_route_ledger.py`).

**The Monday authoring budget** (PRs #159, #161, #171): `AUTHORING_BUDGET_MIN` in
`loop/draft.py` is the wall-clock budget for everything the Monday lane
authors (480 minutes since the lane moved to 05:00 UTC); no draft attempt
starts past it, and what is left becomes a brief (`AUTHORING_BUDGET_EXHAUSTED`).
The job ceiling in `loop-mon-draft.yml` is that budget + 20 minutes (500).
`loop/tests/test_mon_draft_authoring_budget.py` pins the two together. The
budget must end before the 09:00 upload lane, which waits behind it in the
`loop-state` queue. Read the numbers from those two files; this page describes,
the code decides.

## Digest

`loop-sun-digest` (Sun 11:00 CT) opens one issue labelled `weekly-digest`
(the workflow creates the label if missing). Since PRs #177 and #182:

- **The subject is one plain sentence**, worst problem first, counts as
  "X of Y" against target. `— needs you: <action>` appears only when a
  needs-human or owner-action stop is open; `— watching` for yellow; `— not
  fixed yet` for red with no stop; green names the counts. The emoji and
  sentence in the subject are the body's first line, pinned by a test that
  renders the digest and compares them.
- **Every stop code has a `plain` sentence** in `loop/stop_policy.json`, and
  the digest prints it wherever it used to print a code
  (`test_every_stop_is_classified` check F hard-fails a missing one).
- **Why:** the W39–W41 digests were red but read "🟢 Stalled …", because
  `render()` reused the verdict's `mark` variable in the runway loop.
- **W42, 12 Oct 2026:** issue #183, "🔴 Publishing is halted: the safety
  switch tripped Mon 12 Oct because a quality check failed — needs you: check
  the Mac's nightly batch — 2026-W42" (#181 was the same sentence under 🟢,
  the bug #182 fixed).

## Monthly email

`loop/monthly_email.py` (PR #176), sent by `loop-monthly-review` on the 1st as
an issue that @-mentions you. A manual dispatch (`mode: email-to-date`, the
default) sends the month to date. Four sections: what was published, by
format and domain with titles; what the data says; every keep/change/pivot
rule with its numbers, triggered or not; what needs you. Subject:
`Monthly: N episodes + M Shorts published in <Month>; <rule clause>`. The one
advisory paragraph comes through the router (free models first, subscription last) and is
refused if it carries a number the email did not print. The pivot research
reaches you through this email. First one, 12 Oct 2026: issue #179, "Monthly:
7 episodes + 4 Shorts published in October so far (to 12 Oct); no pivot rule
triggered".

## Demand — the Monday email (nothing for you to do)

Phase 4, 13 Oct 2026. `loop/demand.py`, run by `loop-demand` (daily 13:30 UTC =
08:30 Central in summer time; the email Mondays, in the same run). Long-form only.

- **Daily pull:** for every public long-form video, views, average view
  percentage and duration, watch minutes, subscribers gained, the traffic split
  (browse / suggested / search / external) and the **30-second hold** from
  YouTube's audience-retention curve. YouTube withholds the curve on low-view
  videos; that reads `insufficient`, never 0. Snapshot `loop/state/demand.json`,
  one row per video per day in `loop/state/demand_history.jsonl`.
- **Verdict** on the CURRENT title and thumbnail (since they went up): PASS /
  WATCH / FAIL against the channel’s own click-through median, 30-second hold > 70 %,
  watched > 40 %. Known click-through needs 100 impressions; unknown needs 30 views.
- **Second packaging, automatic:** a video failing every bar it can be judged on,
  7+ days after its current packaging, gets a new title (the long-form proposer)
  and thumbnail B, later C. Two rounds at most, then it is listed as
  NEEDS_REVIEW in the email. A video with a running Studio thumbnail test gets
  the new title only.
- **The email** (issue labelled `demand-weekly`, like the digest): is packaging
  working (yes / no / too early), the counts, this week's new titles, hooked vs
  older openings, best and worst three by watch minutes per view, the day-30
  check. Refused, not sent, if any number in it is not in the snapshot
  (`DEMAND_EMAIL_UNTRACED`).

### Reach reporting (automatic; Studio CSV fallback)

The daily demand pull lists reporting jobs, creates `channel_reach_basic_a1`
only when absent, and ingests new reports before judging. It totals the last
28 days with impression-weighted click-through. First reports can take 48h;
no reports yet is a note. There is no weekly Studio chore.
Missing scope: re-run `.venv/bin/python auth/youtube_auth.py`.
Judging needs 100 impressions and compares click-through to the topic median
when five videos qualify, otherwise the channel median. Unknown click-through
keeps the 30-view fallback. Retention and watch-percentage floors remain.

If API reports are unavailable, use this manual fallback:

1. Chrome, signed in to the channel: `studio.youtube.com` → **Analytics** →
   **Advanced mode** → **Content** tab, Content type **Videos** (not Shorts),
   period **Last 28 days**, metrics include **Impressions** and **Impressions
   click-through rate (%)**.
2. **Export current view → Comma-separated values (.csv).** It downloads a zip;
   the file is `Table data.csv`.
3. `.venv/bin/python loop/demand.py ingest-studio "<path>/Table data.csv" --as-of <the period's end date>`
   — it merges only long-form ids, skips the Total row and Shorts, and refuses
   (exit 1) if nothing merged.
4. `git add loop/state/demand.json loop/state/demand_history.jsonl`, commit
   `demand: Studio click-through <date>`, `git pull --rebase && git push`.

Stop at the first sign-in, 2-step or consent prompt (that is her account only):
skip the week. Click-through then reads "not known yet" in the email; nothing
blocks and nothing is asked of her.

### Thumbnail tests (Studio Test & Compare)

After starting a test in Studio: `.venv/bin/python loop/demand.py mark-test <video_id> --start --variants A B C`;
after it ends: `... mark-test <video_id> --end`. Commit the snapshot as above.
While a test is active the second packaging changes the title only, because a
thumbnail change cancels the test; the email says so. V70 fails if a thumbnail
ever changed during an active test.

---

## If something looks wrong

- **A video published at the wrong time** — check `loop/state/ledger.json` for its
  `scheduled_publish_at`, then the video in YouTube Studio. The two must agree.
- **A workflow emailed you a failure** — that is the system working. Named stops
  are how it asks for help; each one says what to do in its `unblock:` line.
- **Nothing published when it should have** — check the video is `SCHEDULED` and
  not `private only` in Studio. Private-with-a-date is scheduled; private
  without one never airs.
- **You want a video taken down** — never delete it:
  ```bash
  .venv/bin/python loop/retire.py --slug <slug> --reason "..."
  ```
  It sets the video private, verifies YouTube applied it, and keeps the record so
  the loop does not re-queue it. There is deliberately no delete path.

---

## Things that are true and easy to forget

- **Claude is not part of the running system's decisions.** A model (your
  free models first, Claude last — see *Model route*) writes and translates scripts,
  but nothing calls a model to decide whether to publish. Close the terminal and the channel keeps going.
- **"Agent" here means a macOS timer**, not an AI. Three were removed on
  2026-09-01; one remains.
- **Upload day is not publish day.** A video can be uploaded weeks before it airs.
- **Uploading straight to public would not work, and would not say so.** The
  Google Cloud app is *in production but not verified*, and YouTube forces
  every upload from an unverified app to PRIVATE. That is exactly why the loop
  uploads private and flips public later against a receipt. It is a
  requirement, not a preference — anyone who "simplifies" it by uploading
  public will find YouTube quietly ignoring them. *(Checked in the Cloud
  console 2026-09-02.)*
- **Three episodes have no footage and never will** — colossal squid, whale fall,
  and surviving pressure. No public-domain video of them exists. They stay
  illustrated rather than mislabelled.
- **Every video from 2026-09-03 on has a hard 10-minute floor**, checked
  against the RENDERED file, not just the word count. The first 20 episodes
  predate the rule and run 7.5–8.9 minutes; they are deliberately not
  re-rendered — they're already made, and re-rendering wastes money. Six of
  them are under 8:00 (no mid-rolls run under 8:00 at all): episodes 01, 02,
  04, 05, 14 and 16. Five of the six are already uploaded and dated; that is
  not being changed either.
- **Chapters come from the timed caption file, not the script.** The script's
  own `## Chapters` timestamps are an estimate and drift from the real render
  by anywhere from 2 to 58 seconds; `loop/upload.py` now reads
  `captions/<slug>.chapters.txt` when it exists, which is the same file
  `visuals/captions.py` derives from the actual audio timing.
- **The "What to notice in the edit" narration talks to you, not about the
  channel.** It used to describe production strategy in the third person
  (engagement, monetisation, the pinned comment) — the same transparency is
  still there, rewritten to address the viewer directly.
- **The `## Direct-answer lock` in a script is never spoken.** It feeds the
  description's first line, the thumbnail brief and the Shorts scorer —
  `## Narration` is the only section a viewer ever hears.

## Free model bench

- **What it measures:** which $0 models can actually write a script. `loop/bench_free_models.py`
  sends two real topics that need authoring (one per allocated domain) to each candidate with the
  real prompt (`author.build_prompt`) and judges them with the real checks (`author.shape_problems`,
  `author.dead_urls`, finish_reason): one draft, one correction turn built exactly as `author.draft()`
  builds it, then up to 6 "go 2x" expansion turns on the best draft that failed on length alone.
  Every request is pinned to the model under test (no fall-through), carries max price 0, and
  stops the bench if a cost above 0 is reported. Gemini (Google AI Studio free tier,
  `.secrets/gemini_key.txt`) is benched alongside the OpenRouter `:free` models.
- **How to run:** `.venv/bin/python loop/bench_free_models.py` (the judges need numpy; the venv has
  it, and a zero-cost preflight stops before any request if it is missing). `--dry-run` prints the
  plan; `--rerank <json>` rewrites the outputs with 0 requests. Hard cap 60 OpenRouter requests
  plus 8 Gemini per run. The key is not on OpenRouter's free tier (`is_free_tier` false: credits
  were bought once, so `:free` models allow 1,000 requests/day, 20/min).
- **When to re-run:** whenever `config/llm_routing.json`'s roster changes, or a new `:free` model
  appears at https://openrouter.ai/api/v1/models.
- **Results:** `research/free_model_bench/<date>.{json,md}`, also copied to
  `~/GitHub/.wt/free_model_bench_latest.json`. `loop/tests/test_free_model_bench.py` pins them.
- **Verdict, 12 Oct 2026:** nothing at $0 passed: no draft failed on length alone, so lengthening
  is not the fix; the drafts that clear the 1,446-word floor fail on dead citations and unparseable
  directives. Closest is `gemini-2.5-flash` (~19 s, two dead URLs from a pass); six of eleven models
  never returned a script, mostly because hidden reasoning ate the whole 16,000-token budget.

### Hostile-review repairs (2 Nov 2026)

Withdrawn cuts remain in the audit ledger but return to the upload queue. Runtime
repairs preserve narration and add quiet picture time toward 15 minutes; the
rendered 10-minute floor still applies. Food Shorts wait for their combined
long episode's active publish date, and rendered but undated food episodes
still occupy the two-episode authoring limit.

The launchd installer now prepares `~/GitHub/.hwk-runner` with clone or
fast-forward pull and points all six jobs there. Run the installer only when
ready to change the Mac jobs; this PR does not install or reload them. The
installer links existing `.venv`, `.venv-tts` and `.secrets` directories from
`~/GitHub/how-we-know` (override with `HWK_RUNTIME_SOURCE`); these local runtimes
and credentials are never committed. Preview with
`bin/loop-install-launchd.sh --plist batch`.
