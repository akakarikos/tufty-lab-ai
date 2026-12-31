"""Compare the designs from the game log: python eval/report.py [results/runs.jsonl] [--against A]"""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path
from statistics import median

LOSS = {"codes": 9, "words": 7}  # a lost game counts as one guess more than allowed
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


def report(records, against="A"):
    groups = defaultdict(list)
    for r in records:
        groups[(r["model"], r["effort"], r["design"])].append(r)
    lines = []
    for model in sorted({m for m, _, _ in groups if m}):
        lines += ["## " + model, "",
                  "| Design | Effort | Games | Won | Average guesses | Against " + against + " (95% interval) | Didn't fit the clues | Objections | Checks | Calls | $ per game | Median seconds |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        base_efforts = [e for m, e, d in groups if m == model and d == against]
        for (m, effort, design), recs in groups.items():
            if m not in (model, None):
                continue
            n = len(recs)
            versus = "-"
            # Designs with another effort are compared only when it is clear which baseline is meant.
            base_effort = effort if effort in base_efforts else base_efforts[0] if len(base_efforts) == 1 else None
            if design != against and base_effort:
                result = compare(recs, groups[(model, base_effort, against)])
                if result and result[3] < MIN_PAIRS:
                    versus = "{:+.2f}, too few games".format(result[0])
                elif result:
                    versus = "{:+.2f} ({:+.2f} to {:+.2f}), {} pairs".format(*result)
            lines.append("| {} | {} | {} | {:.0f}% | {:.2f} | {} | {:.1f}% | {:.1f} | {:.1f} | {:.1f} | {:.4f} | {:.0f} |".format(
                design, effort or "-", n, 100 * sum(r["won"] for r in recs) / n, sum(map(score, recs)) / n, versus,
                100 * ignored_clues(recs), sum(r["objections"] for r in recs) / n, sum(map(checks, recs)) / n, sum(len(r["calls"]) for r in recs) / n,
                sum(r["usd"] for r in recs) / n, median(r["seconds"] for r in recs)))
        lines.append("")
    lines.append("Fewer guesses are better; a loss counts as one guess more than allowed. Objections, checks and calls are per game. If the interval includes 0, no difference was found.")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", type=Path, default=Path("results/runs.jsonl"))
    parser.add_argument("--against", default="A", help="the design to compare the others with")
    args = parser.parse_args()
    print(report([json.loads(line) for line in args.log.open()], args.against))
