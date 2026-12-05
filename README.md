# ONE SATURDAY, ONE WORLD — news-image-20261205

[![competition](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/alwanali22/news-image-20261205-v1/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/alwanali22/news-image-20261205-v1/reward.svg)](https://make.fun/bounty/news-image-20261205)

A 1024x1024 newspaper front page summing up the world's news of
**Saturday, 5 December 2026** — 36 stories across 7 regions, drawn entirely
in code by `main.py` (pure Python standard library, no network, deterministic).

Leads: Beirut's Friday of Rage (3 soldiers wounded on the airport road),
Bitcoin breaking below $50,000 (low $49,752), and Kyiv counting its dead
(25 killed across Ukraine). Plus a stat bar, a UTC timeline, a region bar,
10 illustrated mid stories, a numbered world map, 23 more stories, and a
red DATE CHECK box. Lead photographs are free Wikimedia Commons file photos;
all other scenes and the map are drawn in code.

## Run

```sh
python3 main.py
# writes output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

Two runs write byte-identical PNGs. The program also works when the
repository is read-only (it never needs to write beside itself).

## Photos

- Beirut street blocked by soldiers, May 2008 — Wikimedia Commons,
  CC BY-SA 2.0 (`assets/beirut.gz`)
- St Sophia Cathedral, Kyiv — Wikimedia Commons, CC BY-SA 4.0
  (`assets/kyiv.gz`)

Photos ship as gzipped RGB565 blobs and are decoded by `main.py` with
`gzip` only. Press time: wires read up to 01:00 UTC, Saturday 5 December 2026.
