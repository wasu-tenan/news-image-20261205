# The World on Saturday 5 December 2026 — in one image

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/wasu-tenan/news-image-20261205/rank.svg)](https://make.fun/c/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/wasu-tenan/news-image-20261205/reward.svg)](https://make.fun/c/news-image-20261205)

Entry for the make.fun competition
[“Sum up 5 December’s world news in one image”](https://make.fun/c/news-image-20261205)
($100, 50 places). This is v2 of the entry: it replaces v1 with a rebuild
that puts a visible **5 DEC date tag on every one of its 35 stories** and
a **bigger, labelled world map** with pins 1–13 numbered to the hero cards.

## The image

`main.py` (Python 3.13, standard library only — no Pillow, no network, no
system fonts) draws a 1024×1024 newspaper front page and writes it to
`/output/entry.png`:

- Masthead: “The World on Saturday 5 December 2026”, with a KPI strip
  (62 dead in Papua unrest · $100bn TSMC pledge · $49,546 Bitcoin low ·
  4/100 fear index · −6,000 US jobs · $2.8bn UN appeal).
- 13 hero cards, each with a region tag, a **5 DEC** date tag, a status
  badge (CONFIRMED / OFFICIAL / CLAIM), a WHY IT MATTERS line, and a
  TODAY badge where the event genuinely happened on Saturday 5 Dec.
- A full-width world map with all 6 continents labelled and pins 1–13
  marking where the top stories happened.
- 22 more stories in a compact list, every one dated 5 DEC, plus a UTC
  timeline and a DATE CHECK footer listing the date traps left out
  (World Cup draw 5 Dec 2025, India delimitation bills 3 Dec,
  Gukesh–Sindarov Game 9 4 Dec, Nobel chair ousted 2 Dec, Sarov blast
  3 Dec, Bitcoin 14% plunge 3 Dec).

All 35 stories were verified against live reporting on Sat 5 Dec 2026.
Dates are the day each event happened or was first reported, in any time
zone; Fri 4 Dec (US) events that reached Asia on Sat 5 Dec count as
5 Dec news, as the competition rules allow.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024x1024 PNG, deterministic (two runs are
# byte-identical)
```

## Referral

Try make.fun yourself: https://make.fun/r/2mmz0hmg
