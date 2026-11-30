# Whisper Almanac — master plan and how the lane works

**Current plan: 9 Nov 2026, option "a"** (her rulings: "i want to reach monetization fastest", "build the neville lane", then her option "a" the same day: 2 Neville, 1 Money, food history and ocean documentary from How We Know's own fact-checked scripts, the rotating lane paused). **Re-check on 9 Dec 2026** (day 30) with real views per lane. The 6 Nov plan below it is kept for the how-it-works detail; its cadence is **Superseded**.

**The week (18 Nov 2026):** **Mon Neville · Tue food history · Wed Money · Thu Neville · Fri Psalm Nights.** Psalm Nights took the ocean documentary's Friday (her yes 18 Nov 2026, spry brain "PSALM NIGHTS LANE"); ocean has no weekly slot, and a finished ocean video goes up on a free Tuesday. Rotating lane paused. Never "no AI" or "human voiced" in a title or description (the voice is her own voice, cloned; the description says so). Evidence: [demand research, 9 Nov 2026](https://claude.ai/artifact/Ja6ppnQDz2JJTgQWVwacmB).

## The plan (9 Nov 2026)

**Goal:** YouTube monetisation as fast as possible: **1,000 subscribers + 4,000 watch hours** (12 months).

### The lanes, per week, until monetised

| Lane | Per week | Length | What it is |
|---|---|---|---|
| **Neville** (Mon, Thu) | 2 | 1 h | A guided whisper built on one Neville Goddard technique (whisper method / inner conversation, SATS, law of assumption, living in the end, revision, feeling is the secret, self-concept, bridge of incidents, imagination creates reality) |
| **Money** (Wed) | 1 | 1 h | Affirmations in her whisper: billionaire, rich woman, manifest money while you sleep; steady/monthly income as lines inside them |
| **Rotating** | **0, paused** | 1 h | In turn: Florence Scovel Shinn, specific person, Shinn, love, Shinn, self-concept. A love or specific-person wish inside a Neville video is **not built** (the Neville author has no wish input) |
| **Food history** (Tue) | 1 (floor 1) | 2 h | How We Know's fact-checked food scripts told as history; title e.g. "ASMR whispered food history for deep sleep · how we learned why bread rises (2 hr)" |
| **Psalm Nights** (Fri) | 1 (floor 1) | 1 h | Whispered King James scripture for sleep (Psalm 91, Psalm 23, other psalms and scripture for sleep). **KJV only, word for word from the bundled public-domain text `config/kjv/kjv.json`** (`loop/tools/kjv_bundle.py`, from eBible.org), never from a model's memory, never NIV/ESV/NLT. A night = welcome, main passage, reflection, companion passages, reflection, main passage again, rest; only the framing is written by the free model, with no health claim and no promised result. 14 nights in `psalms.nights`, never one repeated within 12 Psalm scripts. Titles e.g. "Psalm 91 whispered for sleep (KJV) · under his wings, Bible verses for sleep (1 hr)". Calm night footage, outside the paint trial. Rules in `loop/psalms.py`, guarded by `loop/tests/test_psalm_lane.py` |
| **Ocean documentary** (no slot since 18 Nov; finished videos on a free Tue) | 0 | 2 h | How We Know's deep-sea scripts framed around a PLACE (midnight zone, ocean floor, trench), never single-animal facts; title says "deep sea documentary"; NOAA Ocean Exploration footage first |
| **Materials** | 0, not in rotation | 2 h | One test later (history of an everyday thing), then judge |
| **Shorts** | **1 a day** (3 cut per long video) | ≤ 58 s | Her rulings 9 Nov ("Shorts from each") and 16 Nov (daily). `loop/whisper_shorts.py`, in the batch right after `whisper-upload`: each uploaded long video is cut into 3 distinct moments (chapter starts first), centre-cropped 1080×1920, no words on screen; the cut files queue on the Mac and one is dated per day at 19:00 CT, never more than 14 days out (WHISPER_SHORTS_HOLD). Private with a publish date, altered-content box ticked, the AI line first, a link to the full video. 1,601 units each, only above How We Know's reserves (`quota.deferrable_reserve`). A render is kept until it is cut. OUTPUT line every run; WHISPER_SHORTS_QUEUE_EMPTY, WHISPER_SHORT_FAILED (red). Config `shorts` |

- **Where it lives:** `config/whisper_almanac.json` (`lanes`, `mix`, `teachings`, `affirmations.topics`), read by `loop/whisper_lane.py` (which script the Mac voices next) and `loop/whisper_author.py` (what gets written). No new job: the 23:00 batch and the Wednesday author.

### What the Mac can really make (measured, not guessed)

| Item | Measured / computed | Source |
|---|---|---|
| History episode, voice | **6.8 h** (407.5 min) for 49.5 spoken minutes = 8.2 Mac-min per spoken minute | batch log, night of 7 Nov 2026 |
| History episode, render | **2.7 h** (05:48 to 08:30) for a 1 h 43 min video | file times, 8 Nov |
| 1-hour manifesting video | about **3.3 h** (affirmations: 13 spoken min) to **4.6 h** (teaching: ~22 spoken min) of voice + render | computed from the two rows above |
| Almanac nights | 5 a week (5:2 split with How We Know); voice until 07:00, render after | `loop/night_split.py` |

- **Realistic weekly total: 5 videos (3 manifesting + 2 food/ocean)**, one per Almanac night, on a quiet Mac. Under load (20.4 Mac-min per spoken minute, measured 6 Nov) a history episode takes two nights: **4 a week**.
- The supply gate (no new video of a format while 14+ days of it wait) and the storage caps are unchanged.
- **8 Nov blocker, fixed 9 Nov:** the first history render failed How We Know's every-frame documentary gate on dim open-water frames. The Almanac now has its own sleep picture gate (`visuals/whisper_frame_check.py`, below), and renders dim each cut only to a luma floor (`visuals/whisper_reel.dim_for`), never to black.

### How a video is made (0 steps for her)

1. **Script ($0 free models, daily 14:00 CT):** history from fact-checked How We Know scripts; affirmations line by line; **teaching = a plain explanation in our own words → 2–4 of the teacher's own lines → a long guided section to fall asleep in the wish fulfilled**.
2. **Checks in code:** plain words, no promise, length, distinct; teaching adds the rights and straight-reading checks (`loop/teachings.py`).
3. **Voice:** her cloned whisper (Chatterbox) on the Mac, the lane furthest behind its weekly count first.
4. **Picture:** dim moving footage (food and ocean: each part's own subject, NOAA first for ocean; manifesting: the calm night or Money set).
5. **Upload:** private with a 20:00 CT publish date (Mon Neville, Tue food history, Wed Money, Thu Neville, Fri Psalm Nights since 18 Nov 2026; a finished ocean video on a free Tuesday; Shinn Sat unused while rotating is paused; a finished food or ocean video takes the other lane's day when that lane has nothing rendered, so a finished video never waits for a planned one), altered-content box ticked. Only one food script is fact-checked today; more come with the How We Know restart on Fri 13 Nov 2026.

### Monetisation-safe rules (all in code)

- **Every script different:** an 8-word-run overlap check across all scripts; teaching scripts also differ in **structure** (one of 4 shapes × 12 scenes, never repeating a recent one).
- **Affirmations, never promises:** no amounts, dates, "will make you", "guaranteed", nothing another person will do, no health claims (risk brain ADV; R-ADV-05 no income claims). Titles never say "no ads", "no AI" or "human voiced", or promise anything; a food title must say "history", an ocean title "deep sea documentary" and no animal-facts words (`titles.lane_rules`).
- **Public-domain quotes only** (`config/teacher_rights.json`): Neville's books 1939–1961 checked against the US renewal records on 9 Nov 2026, none renewed; Shinn's 1925 and 1928 books are public domain (pre-1930 rule). *Resurrection* (1966), *The Power of Awareness* (later edition with new matter), his lectures and his voice are **never quoted**. Each quote must match a verified line word for word; the book's own text outside a quote is refused.
- **Credit, no endorsement:** "Techniques from the public-domain writings of Neville Goddard (1905–1972)" (or Shinn), the quoted books, and "Not affiliated with or endorsed by any estate, publisher or organisation."
- **Altered-content box** and the AI-voice line in the first 3 description lines, every upload.

### Weekly re-weighting, the 48-hour click-rate check, and the shift after monetisation

- **Every night** (`loop/whisper_scorecard.py`, in the upload step): the channel's own views, watch hours and subscribers per lane, last 28 days, into `loop/state/whisper_channel.json`. A number YouTube did not return reads "not read", never 0.
- **Every Monday from week 3** (her yes 11 Nov 2026, replacing the single 30-day check): at the first read on or after Monday, 14+ days after the first public upload, the lane with the most watch hours per video over 28 days gets the next week's spare night. 5 a week in total, every lane with a slot keeps 1, Neville 1 or more (`config/whisper_almanac.json` `mix.reweight`, `loop/whisper_lane.reweight`). No measured video, no move.
- **48-hour click-rate check** (same yes): a video public 48+ hours with a thumbnail click rate under 4% on 100+ impressions gets one line in her morning email's Notices, once: swap the thumbnail in Test & Compare (`click_rate`; impressions come from the YouTube Reporting API, whose first reports arrive up to 48 hours after the first run).
- `python loop/whisper_scorecard.py report` prints the lanes, the week's mix and the click rates from the last read.
- **Once monetised** (her channel reads 1,000+ subscribers and 4,000+ watch hours): the mix moves to **ocean 2 + food 1 + money 2** (ocean takes Thu, which Neville frees); the watch-hour rule still applies.

### The slow painting (her ruling 16 Nov 2026)

- **Every NEW manifesting video (Neville, Money) shows a slow abstract painting** made in code (`visuals/whisper_paint.py`, $0): one soft warm stroke every 4–8 s fading in over 2–3 s, no cuts, 10–20 % brightness, amber/ochre/umber/deep rose (Money since 19 Nov 2026: its own luxury palette of deep black, gold, champagne and a touch of deep wine, config `paint.palettes`), no blue, no pure white; a different painting per video, seeded by its topic; our own marks, never copied from anyone's paintings.
- **Forward only:** a video already rendered keeps its picture; nothing is re-rendered (her words: "we wont go back and redo anything if it passes the test only move forward"). Sleep history, ocean and food keep their subject footage. `loop/whisper_lane.picture_for` decides; the kit records `picture` and the measured `render_s`.
- **Its own frame gate** (`visuals/whisper_frame_check.check_paint`): no words, no black bars, brightness band, no white, no blue, all measured in code.
- **Day 30** from the first paint video going public, `loop/whisper_scorecard.paint_verdict` judges once on the channel's own numbers (average % viewed, average view duration, share still watching at 5 min, paint vs footage manifesting videos) and puts one line in her morning email. Footage returns for new videos only if paint is under 0.8× footage on both % viewed and view duration (config `paint`).

### Channel face (16 Nov 2026)

- **Avatar, banner, About, keywords:** `loop/whisper_branding.py build` draws the avatar (800×800, the flame in a dark circle) and banner (2560×1440, the wordmark with its flame inside the 1546×423 safe area) from the approved brand; `apply` sets the banner, About text and keywords (`config/whisper_almanac.json` `about`) by API. The profile picture has no API: uploaded once in YouTube Studio from `channel/whisper/branding/avatar.png`.
- **Breaker:** How We Know's circuit breaker no longer halts the Almanac (a trip names its channel; `loop/tests/test_breaker_channel_scope.py`). On 14 and 15 Nov a How We Know domain trip had stopped `whisper-upload`.

### Description links

- **Money videos only**, one plain line, her own products, no affiliate framing: Billionaire High Performance Coach (billionairehighperformancecoach.com) and A Player Mode (aplayermode.com).

### What she does

- **Nothing per video.**
- **Once eligible:** apply for the YouTube Partner Program in YouTube Studio (her account).

### Paused for the Peace Be Still library fill (18 Nov 2026, active while the fill runs)

Her words: "we can put the YouTube videos on pause while we fill our library for the app and then add the app into the cadence".

- **The switch is one file** on her Mac: `~/.peace-be-still/library-fill.active` (JSON: started, expected_end, reason). The Peace Be Still fill job creates and removes it; this repo never does.
- **While it exists:** no new How We Know or Whisper Almanac video is voiced or rendered. The 23:00 batch prints `PAUSED_FOR_PBS_FILL` and runs only what costs no voice time: the Almanac upload and its Shorts, captions, cutting and shelving Shorts from finished renders, the report. The food night stops at its start. The 09:00 backfill upload and the cloud upload lanes run unchanged. Exit 0 every time: a note, not a failure.
- **The floor alarm:** the daily publishing-floor check files no STOPPED issue for either channel; its line says "Paused for the Peace Be Still library fill since <date>" and an open STOPPED issue is closed with that line. The Mac mirrors the pause to `loop/state/pbs_fill.json` (dates only) so the cloud check can see it.
- **The pause holds until the fill is done** (her ruling 21 Nov 2026: "YT channels still on pause until PBS audio fills are done!!!"): there is no age limit. It ends only when the file is removed: by the fill itself, the run that finds every priority 1-2 file shelved (peace-be-still `audio/fill.py`), or by her say-so. It is never silent: every gate and floor line says "Paused for the Peace Be Still library fill since <date>, <n> days" (past 21 days it adds that it is long-running), and the Sunday digest names it. A record that cannot be read still pauses, with `NAMED STOP [PBS_FILL_RECORD_CORRUPT]` in the line (`loop/tests/test_pbs_pause.py`).
- **While paused, no Almanac render either:** a voiced script waits; the upload of renders already finished and their Shorts still run (`loop/whisper_upload.render_ready`). The Mac's footage harvest rests too, so a stale harvest stamp is a note, not `DELEGATED_HARVEST_STALE`.
- **When the file is removed** everything resumes the next night. The fill job keeps running every 15 minutes (content scripts, Hush Harbor), so each unpaused 23:00 batch and food night holds the fill's own lock (`~/.peace-be-still/library-fill.lock`) until it ends: a fill run already going finishes, later ones wait for morning, and Chatterbox never voices beside it on the 8 GB Mac (`loop/pbs_pause.py hold`). Code: `loop/pbs_pause.py`.

### PROPOSED, not active: the cadence after the Peace Be Still launch

- **Mac narrator nights, 7 a week:** Whisper Almanac 3, Peace Be Still app 3, How We Know long-form 1.
- **How We Know Shorts:** daily, unchanged (cut from finished renders, no narrator).
- **Re-check at day 30** after the app joins the cadence, with real views and app numbers.
- Not in code: `config/whisper_almanac.json` `split` stays at the 5:2 ruling until she approves this and the app's lane exists on the Mac.

---

_Below: the 6 Nov 2026 master plan (how the flow, the Mac, storage and uploads work)._

Written 6 Nov 2026 from measured facts (the plan page shown to the owner, in Markdown). The lane's rules, files and stops follow the plan.


Every number here is measured on 6 Nov or computed from a measurement; nothing is uploaded or published.

_Her rulings, 6 Nov_

- Lead lane: sleep science from How We Know's deep sea, food and materials topics; history second. **Superseded 9 Nov 2026** by the four lanes above.

- Dim, moving footage under the How We Know footage rules, never a dark screen.

- The scorecard counts subscribers per 1,000 views, checked at day 30, 60 and 90.

- Nights split 5 Almanac : 2 How We Know long-form; Shorts keep going; re-check 6 Dec 2026.

- No new video of a format while 14+ days of it wait to upload (12 Oct rule, now in code).

## Plan · 1. The flow, script to scheduled upload

Ongoing human steps per video: **0**. One-time steps: the sample, two Allow clicks, monetisation.

| Step | Where | Status | Human |
|---|---|---|---|
| Write the sleep script from fact-checked How We Know scripts ($0 free models) | GitHub Actions, daily 14:00 CT | New, built | none |
| Plain-words, fact, length and distinct checks | code, every script | New, built | none |
| Whose night: 5 Almanac : 2 How We Know, supply gates first | her Mac, 23:00 batch | New, built | none |
| Voice in her cloned whisper (Chatterbox, $0) | her Mac, narrator lock | New, built | once: record the sample |
| Dim moving footage under the How We Know footage rules | her Mac | New, built | none |
| Title, description (AI line in the first 3), thumbnail, altered-content flag | code | New, built | none |
| Shelve to R2 under the free cap (Drive overflow) | her Mac | Built (shared with How We Know) | once: Drive Allow (safety net) |
| Upload and schedule, straight from the Mac (`loop/whisper_upload.py`) | her Mac, nightly batch step `whisper-upload` | Built 7 Nov 2026 | none (Allow clicked 7 Nov) |
| Measure, scorecard, weekly digest | GitHub Actions + Boss OS | Runs for How We Know; Almanac row added | none |
| Turn on monetisation when eligible | YouTube Studio | her account | once |

## Plan · 2. Her Mac (8 GB, one narrator at a time)

### Measured: Chatterbox on a real 5-minute sleep passage

- Passage: a 582-word sleep passage in the slow register (exaggeration 0.3, cfg 0.3), the How We Know test voice, never her sample; stopped after 91 words because the Mac was shared.

- Pace: **170 words a minute**, faster than a sleep pace, so every chunk is slowed to 0.82 (pitch kept) and long pauses are added in code: 139 words a minute, at no Mac cost.

- Compute: **20.4 minutes of Mac time per spoken minute under load** (load average 9.6 on 8 cores, other agents running). How We Know's own quiet-night measurement is **7.1** (71 minutes for a 10-minute episode); the batch runs alone at night.

### Projected for one episode

- A written episode is about 9,900 words, 1.0 h of speech plus about 0.9 h of pauses (pauses cost no Mac time).

- Voice time: **6.9 hours on a quiet night** (about 0.9 of a 23:00–07:00 night); 20 hours at today's loaded rate.

- Footage render: about 2.4 hours more (computed from How We Know's 12-minute render of a 10-minute video; not yet measured on a whisper reel).

- Weekly affirmations (1,900 words): about 1.3 hours of voice.

### Cadence the Mac can really sustain

- 5 Almanac nights a week, voice plus render: **at most about 4 sleep episodes a week** on quiet nights, plus the affirmation; about 1 a week at today's loaded rate.

- No fix is needed at a quiet-night pace: an episode is under one night of voice. If her own whisper voices slower, keep the 2–3 hour length with longer pauses (free) rather than more words, and never loops; the supply gate stops the Mac making more than 14 days of either channel.

- One narrator, always: the Almanac runs inside the How We Know batch's own lock; a food night on an Almanac day steps aside.

## Plan · 3. Storage

| Item | Measured or computed | Source |
|---|---|---|
| Free disk on the Mac | 11 GiB (after the prune and the review-folder delete) | df, 6 Nov, evening CT |
| How We Know renders/ and footage clips | footage clips 15 GiB; renders 8.4 GiB | du |
| Whisper audio per 2.25 h episode | about 0.35 GB of beat wavs (2 h 03 min, deleted after upload) | 24 kHz 16-bit mono wav beats |
| Whisper video per 2.25 h episode | about 0.9 GB (720p, capped at 900 kb/s) | 720p crf 27 + 96k mono AAC (estimate) |
| R2 bucket now | 9.99 GB of the free 10 GB (680 objects) | wrangler r2 bucket info |
| Google Drive free | 15 GB shared with Gmail and Photos | Google |

- **Finished files:** R2 shelf for upload (as How We Know), under a hard 9 GB cap on the whole Cloudflare account (R2's free 10 GB is per account; loop/storage_cap.py).

- **At the cap:** delete R2 copies YouTube confirms are uploaded; then move the renders last in line to Drive (md5-verified, pulled back when next); then NAMED STOP [STORAGE_FREE_CAP]. Never billed.

- **Whisper masters never sit in R2 as-is:** they go from the Mac straight to YouTube in the Almanac upload step (`loop/whisper_upload.py`), so they never take R2 space. The render and its voice wavs are deleted only once YouTube reports the upload `processed`.

- **Local copies:** deleted only once YouTube confirms the upload and R2 holds the identical file; below a 6 GB floor no render starts (NAMED STOP [DISK_LOW]).

- **6 months:** bounded, not growing: uploaded masters are pruned, the supply gate caps the waiting shelf at 14 days per channel, and Whisper keeps at most two episodes on the Mac (about 2.5 GB). The one uncapped item is the footage pool (15 GiB today, 166 clips added on 2 Nov); it is the next storage guard to build.

## Plan · 4. Uploading

- **Quota:** one project, 10,000 units a day, shared. An upload is 1,600 + thumbnail 50. How We Know spent 4,474 units (5 Nov: Shorts 3,400, tags 765, captions 151, handoff 158) on its last measured day. Two Almanac uploads a week fit inside the daily reserve.

- **Audit:** measured 6 Nov: scheduled uploads from this OAuth project went public (3 of 3 checked: public, processed), so it is not locked to private. The Almanac reuses the same client.

- **Her one Allow click:** `.venv/bin/python auth/whisper_youtube_auth.py` on her Mac; pick Whisper Almanac on the channel screen. A grant for the wrong channel is refused and nothing is saved.

- **Altered content:** every upload body sets `status.containsSyntheticMedia = true`; the kit check fails without it, and without the AI-voice line in the first 3 description lines.

- **Publish time:** 20:00 Central, so it is live before bedtime in every US zone (21:00 Eastern, 18:00 Pacific); uploaded private with a publish date, as How We Know does. Since 18 Nov 2026: Mon Neville, Tue food history, Wed Money, Thu Neville, Fri Psalm Nights (ocean on a free Tuesday; `config/whisper_almanac.json` `upload.days`; a lane key wins over the kind key).

### The upload step (`loop/whisper_upload.py`, built 7 Nov 2026)

- **Where:** her Mac, every night in the batch (step `whisper-upload`, after the whisper step). It uses no narrator, so the 5:2 night split is unchanged.
- **Only a checked episode:** every lane check again (script rules, kit rules, a measured length), then the final frame check on the finished file (`visuals/whisper_frame_check.py`, one frame every 20 s; config `picture_gate`): any frame with text, black bars, a graphic/CG filler or a near-black mean luma fails; ambient frames are fine, but at least `subject_share_min` of frames must show real footage of the subject. A set-aside render that now passes goes back in line with `visuals/whisper_frame_check.py SLUG --restore`.
- **Manifesting footage (her call 9 Nov):** Neville, Money and the rotating lane never show deep sea. Config `calm_footage` maps each lane to a set (calm night sky / water / rain / candlelight; Money: luxury and money), harvested by `research/imagery_stock_video.py --calm` (Pixabay/Mixkit, licence-checked, OCR-clean, credited). A manifesting kit without its set is refused for upload and re-rendered. `visuals/whisper_render.py SLUG --plan` shows the footage a render would use. No credit is burned into the picture (the frame check fails any word on screen); every footage source is credited in the description.
- **Footage must LOOK like its set (19 Nov 2026, her "not luxury enough" on the W45 Money video):** a tag word was the only test, so a Kyiv tour boat passed as a yacht and five subjects carried the video. Config `calm_footage.set_rules` per set: `reject` tag words and `min_size` (Money 1920x1080, letterbox measured) refuse a clip at harvest; a free vision model (Gemini free tier first, never paid) must say the clip looks like the set's `look` on 3 frames, a no is refused with its reason, no answer holds it out; `min_subjects` (Money 6) is the reel's distinct-subject floor, short of it the NAMED STOP `WHISPER_SUBJECTS_SHORT`, never weak filler. Before upload, `loop/whisper_upload.look_check` writes `contact-sheet.jpg` next to the kit (one frame per clip) and judges it the same way; a no is `WHISPER_LOOK_REFUSED` and the clips are refused and the episode re-made. Guarded by `loop/tests/test_whisper_luxury_footage.py`.
- **Private with a publish date:** the publishAt rides in the upload body itself, with altered content = yes and made for kids = no, so no second status write can reset them. The kit's title, description, chapters and tags go up unchanged.
- **Supply gate:** no new upload of a format while 14+ days of it already wait on YouTube (a green HOLD; the render waits on the Mac).
- **Confirmed before anything is deleted:** the upload is recorded once YouTube lists the id with processing started; the local files go on a later night, once it reads `processed`.
- **Named stops:** WHISPER_YT_TOKEN_INVALID (owner action: her sign-in), UPLOAD_QUOTA (resets by itself), FRAME_CHECK_FAILED (red; the file is set aside, never deleted). Each is in loop/state/stops (the Sunday digest) and puts one line in her morning email's Notices.

## Plan · 5. Videos per week

> **Superseded 9 Nov 2026:** the 6 Nov cadence (2 sleep-science episodes + 1 affirmation a week) is replaced by the four lanes at the top of this page.

- **Recommended: 2 sleep-science episodes and 1 affirmation a week to start; 3 sleep a week from day 30 if day-30 views pass.**

- **Why:** the leaders upload about 3 long videos a week; 2 fits inside the Mac's 5 Almanac nights with margin for renders, and the supply gate holds it to 14 days of shelf. Volume alone does not break out (500-video channels with ~53K subscribers), so titles and the day-30 check come first.

- **Day 30 (6 Dec):** median 150+ views per long episode in its first 14 days, else version B (new titles and thumbnails).

- **Day 60 (5 Jan 2027):** 100+ subscribers and a 300+ view median in 28 days, else switch the lead topic or 60–90 minute episodes.

- **Day 90 (4 Feb 2027):** under 400 subscribers pauses new long episodes (never deletes), keeps 1 affirmation a week.

- Subscribers per 1,000 views is reported beside every check (Boss OS row whisper-almanac-youtube).

- **How the day-30/60 medians are read (30 Nov 2026):** `loop/whisper_scorecard.py medians()` takes each long episode's views over its own first 14 (28) Pacific days, once that window has ended and YouTube has had 3 days to count it, then the median across episodes (`median_views_first_14_days_long`, `median_views_first_28_days_long`; detail under `medians`). Each row is a number, `not_read` with Google's reason, or `not_enough_episodes_yet` with the date the next episode qualifies - never a bare null. A finished window is read once and kept under `first_views`.

- **The report is written every night** (`loop/state/whisper_channel.json`, fresh `at`): a section YouTube refused keeps its last numbers with `as_of` and Google's words under `not_read`; `last_full_read_at` is the last night everything answered. Before 30 Nov one refusal wrote nothing, so the file kept 15 Nov's numbers and the scorecard called it stale.

- **Google APIs the Almanac's own Cloud project must have enabled** (`whisper-almanac-uploads`, since PR #393 on 16 Nov 2026): YouTube Data API v3, YouTube Analytics API and YouTube Reporting API; its sign-in must include `yt-analytics.readonly` (auth/tokens.py SCOPES). A refusal is classified from Google's structured reason: `accessNotConfigured`/`SERVICE_DISABLED`/`insufficientPermissions`/`ACCESS_TOKEN_SCOPE_INSUFFICIENT` is `WHISPER_ANALYTICS_ACCOUNT_NOT_GRANTED` (green, the Sunday key line, with Google's activation link); quota, rate limit, 5xx or a timeout is `WHISPER_ANALYTICS_NOT_READ` (retried, red after 7 nights); anything else is `WHISPER_ANALYTICS_REFUSED` (red).

## Plan · 6. Monitoring

- **Every step prints an OUTPUT line or a NAMED STOP**; a stop is recorded in loop/state/stops and filed as a GitHub issue when it needs a person.

- **Waiting on you:** WHISPER_SAMPLE_MISSING (and WHISPER_ANALYTICS_ACCOUNT_NOT_GRANTED, when Google says the Almanac's Analytics API is off or not allowed) is green and sits at the top of the Sunday digest with the exact step.

- **Notes, never red:** a supply-gate HOLD, an Almanac night that falls back to How We Know, Drive not yet consented.

- **Weekly:** the Sunday digest and the Boss OS scorecard (subscribers per 1,000 views, day 30/60/90).

## Plan · 7. Risks

- **Demonetisation for "inauthentic" or reused content:** every video is a distinct script (an 8-word-run overlap check fails a copy), moving footage with a new shot every 20 s, no loops.

- **Reused content:** the footage is public-domain or free-licence, credited on screen; the words are new rewrites of our own fact-checked scripts.

- **AI disclosure:** the altered-content flag and the AI-voice line on every upload; checked in code before a kit is valid.

- **No reach:** the money case's base case is small (about $200–250 a month by month 12); the day 30/60/90 checks decide, not hope.

- **A whisper the clone cannot hold:** judged on the first voiced minutes; the fallback is her recording real whispers, never a paid voice.

