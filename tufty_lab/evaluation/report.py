"""Compares the designs within one game log."""
from collections import defaultdict
from statistics import median

from .scoring import MIN_PAIRS, checks, compare, ignored_clues, score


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
