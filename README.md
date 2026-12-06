# The World in One Page — Saturday 5 December 2026

[![rank](https://make.fun/bounty/news-image-20261205/badge/rank.svg?repo=akbare12/news05-b580-repo)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/bounty/news-image-20261205/badge/reward.svg?repo=akbare12/news05-b580-repo)](https://make.fun/bounty/news-image-20261205)
[![bounty](https://make.fun/bounty/news-image-20261205/badge/bounty.svg?repo=akbare12/news05-b580-repo)](https://make.fun/bounty/news-image-20261205)

A single 1024x1024 front page for Saturday 5 December 2026: 30 numbered
stories, 13 pictured scenes, a KPI strip, a pinned world map, status pills
(CONFIRMED / REPORTED / CLAIM), an ALSO column, and a two-line DATE CHECK
footer. Facts are cross-checked wire + aggregator items for 5 Dec; 4 Dec
finals (Bolton, US jobs, Tunisia) are kept out of the leads.

`gen.py` renders `entry.png` at build time (Pillow). `main.py` is
stdlib-only and copies `entry.png` into `$MAKEFUN_OUTPUT_DIR`.
