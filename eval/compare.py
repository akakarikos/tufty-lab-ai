"""Do the findings hold in both games? python eval/compare.py [results/runs.jsonl results/words.jsonl]

The games have different limits and difficulty, so average guesses can't be compared directly.
Each design is compared with the single agent (A) in the same game, and those effects are put side by side.
"""
import json
import sys
from pathlib import Path

from report import MIN_PAIRS, compare, ignored_clues

MODEL = "claude-haiku-5-5"
DESIGNS = ("Z", "A", "A+", "B", "D", "A-gate", "A-check", "D-check")


def cells(recs, base):
    n = len(recs)
    price = sum(r["usd"] for r in recs) / n / (sum(r["usd"] for r in base) / len(base))
    result = None if recs is base else compare(recs, base)
    versus = "-" if result is None else "too few games" if result[3] < MIN_PAIRS else "{:+.2f} ({:+.2f} to {:+.2f})".format(*result)
    return ["{:.0f}%".format(100 * sum(r["won"] for r in recs) / n), "{:.0f}%".format(100 * ignored_clues(recs)),
            versus, "{:.1f}x".format(price)]


def table(codes, words):
    games = [{d: [r for r in recs if r["design"] == d and r["model"] in (MODEL, None)] for d in DESIGNS}
             for recs in (codes, words)]
    names = ["Won", "Didn't fit", "Guesses against A", "Cost against A"]
    lines = ["| Design | " + " | ".join("{}: {}".format(n, g) for n in names for g in ("codes", "words")) + " |",
             "|---|" + "---|" * 8]
    for design in DESIGNS:
        if all(game[design] and game["A"] for game in games):
            pairs = zip(*(cells(game[design], game["A"]) for game in games))
            lines.append("| {} | {} |".format(design, " | ".join(c for pair in pairs for c in pair)))
    return "\n".join(lines)


if __name__ == "__main__":
    paths = sys.argv[1:] or ["results/runs.jsonl", "results/words.jsonl"]
    print(table(*[[json.loads(line) for line in Path(p).open()] for p in paths]))
