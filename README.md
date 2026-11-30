# The World in One Day — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/akuraposo/news-image-20261129-v2c/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/akuraposo/news-image-20261129-v2c/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Entry for the make.fun bounty
[news-image-20261129](https://make.fun/bounty/news-image-20261129):
"Sum up 29 November's world news in one image".

## Concept — world-atlas map-first

A large code-drawn world map dominates the upper half, with numbered pins on
the regions where the news happened. Each pin number keys to a story card in
the dense grid below, so the reader can travel from the map to the story and
back. A big lead banner covers the day's biggest story — Spain's snap
election, where the PP (132) and Vox (52) right bloc took 184 of 350 seats
and Pedro Sanchez conceded after 8 years in power.

- **45 dated stories** (every one dated / first reported Sunday 29 November 2026)
- **13 regions**, each with a numbered pin on the map and a "BY REGION" index
- **12 drawn scenes**: the world map plus 11 small pictograms (ballot box,
  tanker, dove, vote tick, gate, shield, quake, gavel, flame, oil barrel,
  Bitcoin coin)
- Claims are labelled as claims (e.g. "Iran claims tankers hit mines").

## How it runs

Pure Python 3 standard library only — no network, no dependencies. `main.py`
draws the whole 1024x1024 front page with its own raster code, an embedded
5x7 bitmap font and a pure-Python PNG writer, and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png`. Two runs produce byte-identical output.

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
