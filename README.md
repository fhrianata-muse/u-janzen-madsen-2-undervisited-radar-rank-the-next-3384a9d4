# Undervisited Radar — Rank the Next Roblox Breakout

![Competition](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)
![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/fhrianata-muse/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)
![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/fhrianata-muse/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)

`main.py` reads one snapshot from `/input/<id>.in` and writes its ranked
picks to `/output/<id>.out`: the eligible games (under 25,000 visits, at most
60 days old) it expects to pass 100,000 visits within the next 30 days,
likeliest first, at most 10 ids.

## Method

An OLS forecaster fitted on the kit's 12 public practice snapshots (2,325
eligible games). For each game it predicts the log of its 30-day visit gain
from:

- **level** — median of the last 6 daily counts since release;
- **trend** — median 3-day log growth rate of the recent daily counts,
  which resists one-day spikes;
- **age** — days since release / 10;
- **fav share** — log of favorites / visits;
- **session** — average session minutes / 10;
- **log(visits)** and the week's **platform drift** — median weekly growth
  ratio of the established games (25,000+ visits).

Games are ranked by predicted log-gain minus the log of the visits still
needed to reach 100,000. The drift also sets how many names to return:
below 0.89 the week is too weak for any breakout, so the answer is empty;
below 0.985 return 3, below 1.10 return 6, otherwise 10.

Pure Python standard library, deterministic, no network, no randomness;
about 3 ms per snapshot.

## Practice results (official kit checker)

| case | score | bar 0.4 |
|------|-------|---------|
| ex1  | 1.0000 | pass |
| p01  | 0.2961 | fail |
| p02  | 0.4693 | pass |
| p03  | 0.5307 | pass |
| p04  | 0.4104 | pass |
| p05  | 0.4539 | pass |
| p06  | 0.2798 | fail |
| p07  | 0.7152 | pass |
| p08  | 0.7779 | pass |
| p09  | 0.4374 | pass |
| p10  | 1.0000 | pass |
| p11  | 1.0000 | pass |
| p12  | 1.0000 | pass |

Practice mean **0.6142**, **10/12** passed, example **1.0** — dev grade
**84/100** (11/13 tests). Two runs are byte-identical.
