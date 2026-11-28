# The World in One Day — Friday 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127/)
[![rank](https://make.fun/badge/news-image-20261127/Arminalyun/news-image-20261127-acct1/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard)
[![reward](https://make.fun/badge/news-image-20261127/Arminalyun/news-image-20261127-acct1/reward.svg)](https://make.fun/bounty/news-image-20261127/leaderboard)

One image summing up the world's news of Friday 27 November 2026:
42 stories across 11 regions and 19 fields, drawn as a broadsheet front page.

- 3 big heroes: the US disabling the blockade-runner Pacific Archer off Hormuz,
  China's CSI 300 surging +4.2%, and New Zealand's coalition one seat short (65/130).
- Every story carries a confidence badge — OFFICIAL, REPORTED, ON RECORD or CLAIM —
  with the taxonomy explained in the footer.
- A DATE CHECK strip lists five big stories that broke on earlier days and were
  deliberately left out, so nothing on the page is from the wrong day.
- All scenes are flat-vector drawings (Python + Pillow); no photos.

## Run

```sh
python3 main.py            # writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output)
python3 build.py           # local run: writes ./out/entry.png and ./entry.png
```

No network. Deterministic: two runs write identical bytes.
