"""Undervisited Radar — rank the Roblox games most likely to pass 100k visits.

Method: an OLS forecaster fitted on the kit's 12 public practice snapshots.
For each game it predicts the log of its 30-day visit gain from the shape of
its recent daily visits, then ranks eligible games by predicted gain minus
the log of the visits still needed to reach 100k. The week's overall drift,
measured on the established games, decides how many names to return: in a
week so weak that nothing is expected to break out, the answer is empty.

Weights below were fitted in the recorded build session (see coefficients
in the build log); they are constants here, not read from anywhere else.
Pure standard library, deterministic, no network, no randomness.
"""
import json
import math
import os
import statistics

INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# OLS weights, in feature order:
#   [1, log(level), trend, age/10, log(fav share), session/10, log(visits), drift]
WEIGHTS = (
    3.505950008251035,
    0.9099750997974899,
    6.830974427329876,
    -0.007778338667871609,
    0.15981335120260995,
    0.056480145328711026,
    -0.014786069194579575,
    0.8732337981613689,
)

ELIGIBLE_VISITS = 25000
BREAKOUT_VISITS = 100000
MAX_AGE = 60


def recent_window(game):
    """Daily counts since release (at most the 14 the snapshot carries)."""
    daily = game.get("daily_visits") or []
    age = game.get("days_since_release", 1)
    take = min(age, len(daily))
    if take <= 0:
        return []
    return daily[len(daily) - take:]


def platform_drift(games):
    """Median weekly growth ratio of the established games (visits >= 25000).

    For each established game: last week's daily sum over the prior week's.
    A value below 1 means the platform is drifting down.
    """
    ratios = []
    for game in games:
        if game.get("visits", 0) < ELIGIBLE_VISITS:
            continue
        daily = game.get("daily_visits") or []
        first_week = sum(daily[:7])
        if first_week > 0:
            ratios.append(sum(daily[-7:]) / first_week)
    if not ratios:
        return 1.0
    return statistics.median(ratios)


def three_day_trend(window):
    """Median 3-day log growth rate of the recent daily counts.

    For each offset i, (log x[i+3] - log x[i]) / 3; the median over offsets
    resists one-day spikes. Zero when the window is too short or flat.
    """
    if len(window) <= 3:
        return 0.0
    steps = []
    for i in range(len(window) - 3):
        before, after = window[i], window[i + 3]
        if before > 0 and after > 0:
            steps.append((math.log(after) - math.log(before)) / 3.0)
    if not steps:
        return 0.0
    return statistics.median(steps)


def pick_count(drift):
    """How many games to name, from the week's platform drift."""
    if drift < 0.89:
        return 0
    if drift < 0.985:
        return 3
    if drift < 1.10:
        return 6
    return 10


def forecast(game, drift):
    """Predicted log 30-day gain for one game."""
    window = recent_window(game)
    level = statistics.median(window[-6:]) if window else 0.0
    visits = game.get("visits", 0)
    if visits > 0:
        fav_share = game.get("favorites", 0) / visits
    else:
        fav_share = 0.05
    age = max(game.get("days_since_release", 1), 1)
    features = (
        1.0,
        math.log(max(level, 1.0)),
        three_day_trend(window),
        age / 10.0,
        math.log(max(fav_share, 0.005)),
        game.get("avg_session_min", 0.0) / 10.0,
        math.log(max(visits, 1)),
        drift,
    )
    return sum(w * x for w, x in zip(WEIGHTS, features))


def rank_games(snapshot):
    """Ranked list of game ids most likely to break out, at most 10."""
    games = snapshot.get("games") or []
    drift = platform_drift(games)
    slots = pick_count(drift)
    if slots == 0:
        return []
    scored = []
    for game in games:
        visits = game.get("visits", 0)
        if visits >= ELIGIBLE_VISITS:
            continue
        if game.get("days_since_release", 1) > MAX_AGE:
            continue
        need = max(BREAKOUT_VISITS - visits, 1)
        scored.append((forecast(game, drift) - math.log(need), game["id"]))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [game_id for _, game_id in scored[:slots]]


def main():
    names = sorted(
        name for name in os.listdir(INPUT_DIR) if name.endswith(".in")
    )
    if not names:
        return
    case_id = names[0][:-3]
    with open(os.path.join(INPUT_DIR, names[0]), "r", encoding="utf-8") as handle:
        snapshot = json.load(handle)
    picks = rank_games(snapshot)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(
        os.path.join(OUTPUT_DIR, case_id + ".out"), "w", encoding="utf-8"
    ) as handle:
        json.dump({"ranked": picks}, handle)
        handle.write("\n")


if __name__ == "__main__":
    main()
