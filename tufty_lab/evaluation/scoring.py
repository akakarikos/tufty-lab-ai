"""Measures on logged games, used by every report."""
import random

from ..domain import codebreaker, wordgame

# A lost game counts as one guess more than allowed.
LOSS = {"codes": codebreaker.MAX_GUESSES + 1, "words": wordgame.MAX_GUESSES + 1}
MIN_PAIRS = 20               # with fewer games, luck too often looks like a difference


def score(rec):
    return len(rec["guesses"]) if rec["won"] else LOSS[rec.get("game", "codes")]


def ignored_clues(recs):
    """Share of guesses that didn't fit, among those made with at least one clue in view."""
    fits = [fit for r in recs for i, (fit, seen) in enumerate(zip(r["fits"], r["informed"])) if seen and i > 0]
    return 1 - sum(fits) / len(fits) if fits else 0.0


def interval(differences, rounds=5000):
    """95% bootstrap interval of the mean difference between paired games."""
    rng = random.Random(1)
    means = sorted(sum(rng.choices(differences, k=len(differences))) / len(differences) for _ in range(rounds))
    return means[int(rounds * 0.025)], means[int(rounds * 0.975)]


def compare(recs, base):
    """Mean score difference against another design on the same codes, its interval, and the number of pairs."""
    baseline = {tuple(r["secret"]): score(r) for r in base}
    differences = [score(r) - baseline[tuple(r["secret"])] for r in recs if tuple(r["secret"]) in baseline]
    if len(differences) < 2:
        return None
    return (sum(differences) / len(differences),) + interval(differences) + (len(differences),)


def checks(rec):
    """How often the player chose to use the checking tool."""
    return sum(isinstance(said, dict) and said["tool"] == "check_guess" for c in rec["calls"] for said in c["said"])
