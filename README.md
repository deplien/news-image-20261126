# The Daily World — 26 November 2026

One image that sums up the world's news of Thursday 26 November 2026: a 1024×1024 broadcast front page holding 64 researched, dated stories, drawn by `render.py` from the story data in `stories.py`; `main.ts` copies `entry.png` to the output directory.

[![make.fun bounty](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/deplien/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/deplien/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

## How it works

- `stories.py` holds the day's stories — 64 real events of 26 November 2026, grouped by region (World, Americas, Europe, Middle East, Asia-Pacific, Africa, Business & Tech, Sport), each with a headline and a one-line detail.
- `render.py` lays out the front page with Python PIL: masthead, red BREAKING NEWS banner, lead story with markets and weather rails, three-column region sections, and a LIVE UPDATES ticker — measuring every line so nothing overflows.
- `entry.png` is the rendered output (1024×1024 PNG), and `main.ts` copies it to the program's output directory.
