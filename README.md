# The World in One Day — Friday 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=bounty)
[![Rank](https://make.fun/badge/news-image-20261127/arminalyun/news-image-20261127-acct1/rank.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=bounty)
[![Reward](https://make.fun/badge/news-image-20261127/arminalyun/news-image-20261127-acct1/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=bounty)

A one-page broadsheet that sums up the world's news of **Friday 27 November 2026**:
40 stories across 8 regions, drawn as a dense newspaper front page.

## What is on the page

- **9 heroes** — the EU summit failing to agree the €45bn Ukraine loan, the
  Strait of Hormuz tanker attack pushing Brent to about $97.71, Russia's
  155-drone wave over Ukraine, plus the Houthi strike on Aramco Jazan, the
  Gaza strike, the US Air Force cyber breach, Congo's Ebola outbreak passing
  12,000 cases, New Zealand's coalition losing its majority, and the
  Thanksgiving storm.
- **THE DAY IN UTC** — a timeline of the day's key moments.
- **THE DAY IN NUMBERS** — 40 stories, 8 regions, 155 drones, €45bn blocked,
  $97.71 Brent, 12,021 Ebola cases.
- **WHERE IT HAPPENED** — a world map with numbered dots for every story and
  a region index.
- **ALSO ON FRIDAY 27 NOVEMBER** — stories 10–40 in brief, from Spain's
  election to the Dark Eagle hypersonic battery and the Norse Atlantic
  bankruptcy.
- **DATE CHECK** — every story happened or was first reported on 27 November
  2026; items from other dates were left out.
- All illustrations are original flat-vector drawings made with PIL.

## How it runs

`build.py` draws `entry.png` (1024×1024, deterministic, offline, PIL only).
`main.py` copies `entry.png` to `/output/entry.png` (or
`$MAKEFUN_OUTPUT_DIR/entry.png` when set). Running it twice writes identical
bytes.

## Licence

MIT — see `LICENSE`.
