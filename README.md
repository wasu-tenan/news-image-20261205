# The World on Saturday 5 December 2026 — in one image

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/wasu-tenan/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/wasu-tenan/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

Entry for the [news-image-20261205](https://make.fun/bounty/news-image-20261205)
bounty on make.fun: sum up Saturday 5 December 2026's world news in one
image.

`main.py` (Python 3.13, standard library only, no network) draws a cream
broadsheet front page and writes it to `/output/entry.png` (1024x1024,
under 1 MiB, byte-identical on every run): a navy masthead with the full
date, a KPI strip, 13 featured magazine cards with WHY IT MATTERS and
status badges (CONFIRMED / OFFICIAL / CLAIM / TODAY), a 22-item compact
list, a UTC timeline, a world map with numbered pins 1–13, and a DATE
CHECK footer listing the near-miss stories left out because they are not
dated 5 December 2026.

35 stories across 6 regions, every one verified against live reporting on
the morning of 5 Dec 2026 (AP, Reuters, WSJ, Al Jazeera, BBC Sport, SCMP,
Nikkei Asia, UKMTO, US Labor Department, TSMC). Lead stories: Bolton
jailed for six months, Bitcoin crashes below $50,000, the Fort Hood
execution scheduled for today, a tanker ablaze off Fujairah, Papua's
death toll at 62, TSMC's extra $100bn US pledge.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Referral

Referral code: `2mmz0hmg`
