#!/usr/bin/env python3
"""Undervisited Radar: rank eligible Roblox games likeliest to pass 100k visits
in the next 30 days. Reads one snapshot from $MAKEFUN_INPUT_DIR, writes the
ranked shortlist to $MAKEFUN_OUTPUT_DIR. Offline, deterministic, no network.

Method (fitted on the kit's 12 labelled practice snapshots, leave-one-case-out
mean score 0.58, 9/12 pass at bar 0.4): per game, project log future-30d
visits from recent level + trend + quality, rank by projected log future
minus log visits still needed to reach 100k. Week kind comes from the
platform drift of established games: drift < 0.89 means a no-breakout week,
so the answer is the empty list (the only passing answer then).
"""
import json
import math
import os
import statistics

DRIFT_EMPTY = 0.89
DRIFT_QUIET = 0.985
DRIFT_VIRAL = 1.10
K_QUIET, K_NORMAL, K_VIRAL = 3, 6, 10
AGE_MAX = 60
# OLS fit of log(future 30d visits) on the 12 practice snapshots:
# [const, log(level), slope, log(age), log(fav_share), sess/10, log(visits), drift]
BETA = [2.861, 1.116, 7.289, 0.246, 0.197, 0.084, -0.244, 1.523]


def med(vals):
    return statistics.median(vals) if vals else 0.0


def slope_of(seg):
    """Robust daily log-growth rate over the days since release."""
    if len(seg) >= 8:
        a, b = med(seg[-8:-4]), med(seg[-4:])
        if a > 0 and b > 0:
            return math.log(b / a) / 4.0
    n = len(seg)
    if n < 2:
        return 0.0
    xs = list(range(n))
    ys = [math.log(max(v, 1)) for v in seg]
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else 0.0


def rank_key(g, drift):
    d = g["daily_visits"]
    n = len(d)
    age = g["days_since_release"]
    nz = min(age, n) if age >= 1 else n
    seg = d[n - nz:] if nz > 0 else d
    level = med(seg[-5:])
    slope = max(-0.02, min(0.12, slope_of(seg)))
    fav = g["favorites"] / g["visits"] if g["visits"] else 0.05
    x = [1.0, math.log(max(level, 1)), slope, math.log(max(age, 1)),
         math.log(max(fav, 0.005)), g["avg_session_min"] / 10.0,
         math.log(max(g["visits"], 1)), drift]
    pred = sum(b * v for b, v in zip(BETA, x))
    need = 100000 - g["visits"]
    return pred - math.log(max(need, 1))


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    ins = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if not ins:
        return
    name = ins[0]
    with open(os.path.join(in_dir, name), encoding="utf-8") as fh:
        snap = json.load(fh)
    games = snap["games"]

    drifts = []
    for g in games:
        if g["visits"] >= 25000:
            d = g["daily_visits"]
            if len(d) >= 14 and sum(d[:7]) > 0:
                drifts.append(sum(d[-7:]) / sum(d[:7]))
    drift = statistics.median(drifts) if drifts else 1.0

    if drift < DRIFT_EMPTY:
        ranked = []
    else:
        k = K_QUIET if drift < DRIFT_QUIET else (K_NORMAL if drift < DRIFT_VIRAL else K_VIRAL)
        scored = []
        for g in games:
            if g["visits"] >= 25000:
                continue
            if g["days_since_release"] > AGE_MAX:
                continue
            scored.append((rank_key(g, drift), g["id"]))
        scored.sort(key=lambda t: -t[0])
        ranked = [gid for _, gid in scored[:k]]

    os.makedirs(out_dir, exist_ok=True)
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w", encoding="utf-8") as fh:
        json.dump({"ranked": ranked}, fh)


if __name__ == "__main__":
    main()
