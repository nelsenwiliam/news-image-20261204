# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/nelsenwiliam/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/nelsenwiliam/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A pure-stdlib Python program that draws a 1024x1024 newspaper front page
summing up Friday 4 December 2026's world news and writes it to
`/output/entry.png`. No third-party packages: the PNG is encoded with
`zlib` + `struct`, and every letter is drawn from a built-in 5x7 bitmap font.

The front page leads with the blast at Russia's Sarov nuclear research
centre (five dead, no radiation leaked), with the Papua unrest toll rising
to 62, the Gaza stabilisation force entering within 30-60 days, the US
shedding 6,000 jobs in November, the Kremlin "transcript" branded fake,
Edmundo Gonzalez returning to Venezuela, and Sara Duterte testifying at her
impeachment trial — plus an "also today" ticker (Kim Jong Un home from
China, Yoon's sentence cut, The Gambia voting, Sydney's 39C heat).

## Run it

```sh
python3 main.py
```

The program reads no input and needs no network: it draws the page
deterministically (two runs write byte-identical PNGs) and writes
`/output/entry.png` — or `$MAKEFUN_OUTPUT_DIR/entry.png` when that
variable is set, for local runs:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Output: one 1024x1024 PNG, well under the 1 MiB gate limit.

---

<sub>Entered on [make.fun](https://make.fun/?ref=jec6kmxh&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
