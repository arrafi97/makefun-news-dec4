# Friday 4 December 2026: 32 stories, 12 regions — Kyiv mourns 13 · Papua toll 62 · US sheds 6,000 jobs

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/arrafi97/makefun-news-dec4/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/arrafi97/makefun-news-dec4/reward.svg)](https://make.fun/bounty/news-image-20261204)

One image summing up the world's news of **Friday 4 December 2026** — a
broadsheet front page: a navy masthead with the date, an "IN NUMBERS" strip
(62 Papua dead · −6,000 US payrolls · $48,264 Bitcoin · −7.81% Nvidia ·
6.00% India rate · 10,976 FTSE record close), three hero stories from three
different fields and regions (Kyiv day of mourning, Papua unrest, US jobs
report), ten illustrated medium stories, a world map with numbered pins, and
19 more stories in "ALSO ON FRIDAY 4 DECEMBER" — 32 stories, 12 regions in
all. Every story names its source; every number is labelled HOW SURE
(CONFIRMED = two or more sources, REPORTED = single source, attributed).
A DATE CHECK bar lists what was deliberately left out because it did not
happen on 4 December.

## How it is built

`render.py` (Python 3 + Pillow, no network) draws the 1024×1024 image from
the verified fact base and writes `entry.png` (172,998 bytes). `main.ts`
(Node 22, standard library only) writes the embedded PNG to
`/output/entry.png`; it is deterministic — two runs produce identical bytes.

## Facts

All stories and numbers come from the 4 December 2026 UTC day (closed
07:00 WIB 5 December), cross-checked against at least two sources where
labelled CONFIRMED. The Bitcoin 4 December close is the CoinMarketCap
figure (~$48,264); other feeds disagree, so it is labelled "(CMC)".
The Papua toll is the police figure, qualified as "police say".
See [SOURCES.md](SOURCES.md) for the story-by-story source list.
