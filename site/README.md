# How We Know — companion site

Companion reference site for the **How We Know** YouTube channel
([@howweknowdeep](https://youtube.com/@howweknowdeep)).

Production: <https://howweknowdeep.com>

Production is on Cloudflare Pages; the canonical apex and indexing are enabled in site-flags.json.

## What this is

A question-shaped reference library. The atomic unit is a **question page**: what a
person searches, what a video answers, and what an LLM cites. Everything else —
subjects, methods, zones, creatures, the depth explorer — is navigation over that set.

- 20 canonical question pages, each paired 1:1 with a production script
- 5 ocean zones, 11 creature records, an interactive Challenger Deep explorer
- Every question page carries a `subject` and a `method` (see below)
- Machine-readable surfaces: `sitemap.xml`, `robots.txt`, `llms.txt`

## The two axes

Every question record carries two orthogonal first-class fields, defined in
`src/lib/taxonomy.ts`:

- **`subject`** — how a reader browses (`deep-sea`, `marine-geology`, …). The
  vocabulary mirrors the admitted domains in `pov/topic-taxonomy.json`.
- **`method`** — how the answer is known (`measured-by-instrument`,
  `inferred-from-proxy`, `observed-once`, `dated-by-decay`,
  `reconstructed-from-fragments`). This is the axis that links pages *across*
  subjects and drives `/methods`.

A subject or method appears in navigation only once a published page carries it.
The vocabulary constrains the field; it is never a set of empty shelves.

URLs are deliberately **not** subject-rooted. `/questions/<slug>` survives adding a
subject; `/deep-sea/<slug>` would force a migration and break every inbound link.

## Scale components

`src/lib/scale.ts` is a unit-agnostic magnitude axis — bands, landmarks, markers,
formatting and lookup. The depth explorer is one configured instance of it
(`oceanDepthAxis` in `src/lib/explorer.ts`). A future axis supplies its own unit
and range rather than a rewrite.

## Sourcing rules

- Every figure traces to a named public source (NOAA, MBARI, Woods Hole,
  Smithsonian, Te Papa, peer-reviewed records) via `content/sources.json`.
- Where a page and its production script disagree, **the script wins**.
- An unsupported claim is removed rather than given a citation.

## Commands

```bash
npm install
npm run generate     # admin snapshot + sitemap/robots/llms.txt
npm run validate     # 12 structural validators
npm test             # 13 contract tests
npm run typecheck    # tsc --noEmit
npm run build        # all of the above, then vite build + prerender
```

`npm run build` runs the whole gate and prerenders the configured routes to
`.output/public`.

## Launch switches — `site-flags.json`

All launch gating lives in **one file**, `site-flags.json`, read by both the app and
the node generators. Do not hardcode any of these anywhere else.

| Flag | Now | What it controls |
|---|---|---|
| `searchIndexingEnabled` | `true` | **The noindex switch.** `false` emits `<meta name="robots" content="noindex,follow">` on every page *and* serves `robots.txt` with `Disallow: /`. Flip to `true`, `npm run build`, redeploy. That is the whole operation. |
| `canonicalOrigin` | `https://howweknowdeep.com` | Absolute origin used by every canonical tag, OG URL, sitemap entry and `llms.txt` line. Do not change the canonical domain without approval. |
| `customDomainLive` | `true` | Records that the canonical production domain is attached. Host redirects are implemented in `functions/_middleware.js`; `public/_redirects` contains path rules only. |
| `webAnalyticsToken` | `""` | Cloudflare Web Analytics beacon token (cookieless, no consent banner). Empty means no beacon is emitted. Paste the token from Cloudflare dash → Web Analytics. |

The validator proves the HTML meta tag and `robots.txt` can never disagree, and
that every sitemap URL is on the canonical apex.

## Deploying and verification

The production domain is already attached. The `.github/workflows/site-check.yml`
workflow builds and validates site changes on pull requests and deploys only the
proved build from `main`. Do not run a deployment from a review branch.

For local validation:

```bash
npm run build
```

`site-flags.json` is the one source for launch flags. The production host
redirects in `functions/_middleware.js` are separate from the path redirects.
A verified public video enters the generated video sitemap only while its
publication record and caption evidence are current.

## Truth boundary

The owner has not certified that the first-person observations in the scripts are
personally true. No script is marked human-approved, and no final-master
watch-through is claimed. The repository contains no fabricated voice output,
YouTube IDs, upload receipts, or public-video claims. Video records stay dormant until a video is confirmed public. If a previously
linked video becomes unavailable, remove the public player, transcript and
video sitemap entry without rewriting historical production or caption evidence.
