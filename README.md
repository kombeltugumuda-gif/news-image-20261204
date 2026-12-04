# The World in One Day — Friday, 4 December 2026 (v2)

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/kombeltugumuda-gif/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/kombeltugumuda-gif/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A one-image front page summing up Friday 4 December 2026's world news,
for the make.fun bounty `news-image-20261204`.

## What's in the image

- **43 stories, 12 regions** — 15 illustrated cards + 28 ALSO items, every
  ALSO item with a named source.
- **Date-first masthead** — "FRIDAY, 4 DECEMBER 2026" in huge serif, with
  region chips carrying story counts.
- **Kicker banner + UTC time line on every card** — the key fact and when
  it broke, e.g. "≈08:00 UTC · Guardian · BBC".
- **One black UTC strip** — "THE DAY IN UTC — WHEN THE NEWS BROKE".
- **IN NUMBERS row** — 177–65, $2.8BN, 5,366, $350M, 38%, 2.
- **Map at the bottom with a numbered legend** — 18 pins, re-measured
  against the map artwork (v1's pins put Delhi in China).
- **DATE CHECK box** — every follow-up is dated 2–3 Dec in it, so the
  footer claim ("every carded story happened on, or was first reported
  on, Friday 4 December 2026, except the dated follow-ups") is literally
  true.
- **Ticker** — ALSO stories only; it never duplicates a carded story.

## Date audit (v2 changes vs v1)

- **Dropped:** the Riemann $1m-prize card. The Clay Institute's
  undecided status is a 2 Dec story and the proof was posted 20 Nov —
  not 4 Dec news. Replaced by **SpaceX flies two Falcon 9s** (CHORUS
  07:55 ET, NROL-132 12:02 PT, both "Go"), with a new illustration.
- **Corrected:** the German-EV card. BEVs hit 38% of new registrations
  in November (+78% YoY, ~99,400 cars, KBA via dpa, 3 Dec) — they did
  not outsell all hybrids. Card now says so.
- **Verified and kept:** Kyiv day of mourning (hero #1 — 13 killed in
  two days, the day's biggest casualty story), Kim's return at dawn,
  Huang's Senate concession (3 Dec), Rajya Sabha 177–65 (3 Dec), El Niño
  strongest on record (WMO, 3 Dec), UN Horn $2.8bn appeal (2 Dec),
  Chess Game 9 (14:00 GMT), Gaza rains (since Wed), Flipkart handover
  (last day 4 Dec), four tigers (found 1–2 Dec, reported 3 Dec), Nobel
  chair ouster (2 Dec) + Trump's reaction (3 Dec), Macron's "stupidity"
  warning (Reuters, 3 Dec), Nepal toll 5,366 (declared 3 Dec).

## Build

```sh
python3 compose.py   # renders entry.png (1024x1024)
```

`main.ts` copies `entry.png` into `$MAKEFUN_OUTPUT_DIR` (default `out`)
and checks the gate limits (PNG, ≤1024×1024, ≤1 MiB).

## Files

- `compose.py` — the page renderer (Pillow, stdlib + PIL only).
- `main.ts` — the competition entrypoint.
- `entry.png` — the rendered front page.
- `assets/` — 15 flat-gouache card illustrations + the world map
  (14 illustrations reused from the unsubmitted v1 build; the Falcon 9
  illustration is new for v2).
- `LICENSE` — OSI-approved licence (MIT, from the kit starter).

## Bounty

- Competition: `news-image-20261204` on make.fun — $100 total prizes
  (1st $20, 2nd $12, 3rd $6, 4th–10th $2, 11th–50th $1.20).
- Closes 6 December 2026, 07:00 WIB.
- This v2 replaces the unsubmitted v1 via Force_Last; it is built and
  verified here only — repo, bundle and submit are done by the parent
  agent after the user's visual approval.

## Submission

Entry by [@blank56](https://make.fun/u/blank56) — v2 revision, submitted after the user's visual approval in chat.
