# Undervisited Radar

[![make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/fhrianata-muse/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/fhrianata-muse/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Entry for the make.fun bounty
[Undervisited Radar: Rank the Next Roblox Breakout](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
($500, 15 paid places). `main.py` reads one Roblox game snapshot and ranks
the eligible games (under 25,000 visits) most likely to pass 100,000 visits
within the next 30 days.

## Method

A forecaster fitted on the kit's 12 labelled practice snapshots. For each
game it projects log future-30-day visits from its recent daily level, its
robust growth trend, age, favorites share and session length, then ranks by
projected log future minus the log visits still needed to reach 100,000.
The week kind comes from the platform drift of established games: a drift
below 0.89 means a no-breakout week, so the answer is the empty list (the
only passing answer then).

Practice backtest (official kit checker, bar 0.4): mean score 0.6034,
9/12 pass, example ex1 score 1. Leave-one-case-out mean 0.58, 9/12 pass.
Runtime ~45 ms per case (cap 2,000 ms); two runs byte-identical.

## Run

```sh
MAKEFUN_INPUT_DIR=<dir with one .in file> MAKEFUN_OUTPUT_DIR=<dir> python3 main.py
```

Reads `$MAKEFUN_INPUT_DIR/*.in`, writes `$MAKEFUN_OUTPUT_DIR/<id>.out`
as `{"ranked": [...]}` (at most 10 eligible game ids, likeliest first).
Offline, deterministic, no network, Python 3.13 stdlib only.
