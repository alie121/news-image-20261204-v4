# The World Today — Friday 4 December 2026 (v4 revision)

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204) [![rank](https://make.fun/badge/news-image-20261204/alie121/news-image-20261204-v4/rank.svg)](https://make.fun/bounty/news-image-20261204) [![reward](https://make.fun/badge/news-image-20261204/alie121/news-image-20261204-v4/reward.svg)](https://make.fun/bounty/news-image-20261204)

One image summing up Friday 4 December 2026 world news: 23 stories
(13 illustrated cards + 10 briefs), a number strip, a world map with
pins 1–13, and a footer with the day's not-today items and status key.

This is revision v4 of the entry (replacing v3): every card illustration
is a storytelling scene, headlines are 18–22 px bold serif so they read
at 300 px, briefs are 10 px, and every CONFIRMED card's second outlet
was verified to have covered the event.

## Files

- `entry.png` — the entry image, 1024×1024 PNG.
- `preview-300.png` — the entry downscaled to 300 px wide (LANCZOS).
- `main.py` — entry point: copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (stdlib only, deterministic).
- `render.py` — renders `entry.png` from `data/news.json` with Pillow
  (2× canvas, LANCZOS downscale). Run: `python3 render.py`.
- `data/news.json` — all 23 stories with outlet, UTC time, status,
  coordinates, and the deck / strip / footer data.
- `data/map_land.json` — world coastline polygons (Equal Earth map).
- `fonts/` — Playfair Display (serif) and Plus Jakarta Sans.

## Notes

- Masthead reads "Friday 4 December 2026" (the day is a Friday).
- Statuses: CONFIRMED = 2 outlets that both covered the event,
  REPORTED = 1 outlet, CLAIM = unverified / disputed,
  OFFICIAL = a government agency or central bank.
  This revision: 10 CONFIRMED + 1 REPORTED + 2 OFFICIAL.
  Kyiv is REPORTED: Reuters confirms the day of mourning but its
  4 December article carries no "13" figure; the 13-killed figure is
  the mayor's announced toll at declaration time.
- No network, no clock: rendering is fully offline and deterministic.
