# The World in One Day — 4 December 2026

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/kombeltugumuda-gif/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/kombeltugumuda-gif/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A one-page broadsheet that sums up Friday 4 December 2026 in a single
image: 35 stories, 15 illustrated cards, a "THE DAY IN UTC" strip, an
"IN NUMBERS" row, region chips, verification badges, a small world map
with numbered pins, and a DATE CHECK box that names what was kept out
and why.

## The image

`entry.png` — 1024×1024 PNG, under 1 MiB. Kyiv marks a day of mourning
after Thursday's mall strike; Kim Jong Un heads home after his first
state visit to China; the fallout grows a day after Jensen Huang's
Senate grilling. Cards that follow up on 2–3 December events say so in
their text ("a day after ...", "two days after ..."); the rest happened
or was first reported on Friday 4 December 2026.

## How it was built

- `compose.py` — Python 3 + Pillow. Renders the whole front page from
  the illustrations in `assets/` and writes `entry.png`. Deterministic:
  re-running it reproduces identical bytes.
- `main.ts` — Node (stdlib only). Copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `out/`) and checks the gate
  limits (PNG, ≤1024×1024, ≤1 MiB).
- `assets/` — 15 flat-gouache editorial illustrations (one per card)
  and one small world map, generated for this entry.

## Run it

```sh
python3 compose.py            # builds entry.png
MAKEFUN_OUTPUT_DIR=out node main.ts   # copies entry.png to out/entry.png
```

## Bounty

[news-image-20261204 on make.fun](https://make.fun/bounty/news-image-20261204)
— "Sum up 4 December's world news in one image", $100, 50 paid places.
Entry by [@blank56](https://make.fun) / `kombeltugumuda-gif`.

## Verification

- `entry.png`: 1024×1024 PNG, 597,436 bytes (sha256 `2e8427227289921ed87a0931228827151f13e11be5482c96e114ac7d613963a6`).
- `main.ts` run twice from a clean output dir produces byte-identical files, matching `entry.png`.
- Every card story was cross-checked in at least two outlets; 2–3 December events are dated follow-ups, disclosed in the DATE CHECK box.
