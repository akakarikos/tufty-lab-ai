"""Look behind the averages: python eval/details.py [results/runs.jsonl]

1. Replays every logged game, to check the log against the rules.
2. Was the challenger right, and did the player listen?
3. Do guesses that don't fit the clues teach less than guesses that do?
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

from harness import Game, all_codes
from game import clue

MODEL = "claude-haiku-5-5"
SAMPLE = 40                  # fitting codes used to work out what a typical fitting guess teaches


def replay_matches(rec):
    game = Game(rec["secret"])
    for code in rec["guesses"]:
        game.guess(code)
    return ([list(r) for _, r in game.history] == rec["clues"] and game.fits == rec["fits"]
            and game.left == rec["left"] and (game.status == "won") == rec["won"])


def fits(history, code):
    return all(clue(code, g) == r for g, r in history)


def reviews(rec):
    """Yield (objected, proposal really fits, final guess unchanged, final guess fits) per reviewed guess."""
    secret, history, proposal, objected = tuple(rec["secret"]), [], None, False
    verdicts = any(c["role"] == "challenger" for c in rec["calls"])

    def played(code):
        history.append((code, clue(secret, code)))

    for call in rec["calls"]:
        for said in call["said"]:
            if call["role"] == "challenger":
                objected = not json.loads(said)["fits"]
                if not objected:
                    yield False, fits(history, proposal), True, fits(history, proposal)
                    played(proposal)
            elif isinstance(said, dict) and said["tool"] == "make_guess":
                code = tuple(said["input"]["code"])
                if objected:
                    yield True, fits(history, proposal), code == proposal, fits(history, code)
                    played(code)
                    objected = False
                elif not history:
                    played(code)
                else:
                    proposal = code
                    if not verdicts:                    # the gate: code is the reviewer
                        objected = not fits(history, code)
                        if not objected:
                            yield False, True, True, True
                            played(code)


def expected_left(guess, possible):
    """Average number of codes still possible after this guess."""
    return sum(n * n for n in Counter(clue(s, guess) for s in possible).values()) / len(possible)


def teaching(records):
    """For fitting and other guesses: expected codes left, relative to a typical fitting guess."""
    rng, ratios = random.Random(1), defaultdict(list)
    for rec in records:
        possible = all_codes()
        for i, (code, result) in enumerate(zip(map(tuple, rec["guesses"]), map(tuple, rec["clues"]))):
            if i > 0 and len(possible) > 2:
                sample = possible if len(possible) <= SAMPLE else rng.sample(possible, SAMPLE)
                typical = sum(expected_left(s, possible) for s in sample) / len(sample)
                ratios[rec["fits"][i]].append(expected_left(code, possible) / typical)
            possible = [c for c in possible if clue(c, code) == result]
    return ratios


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "results/runs.jsonl")
    records = [json.loads(line) for line in path.open()]
    print("{} games, {} don't match a replay".format(len(records), sum(not replay_matches(r) for r in records)))
    records = [r for r in records if r["model"] == MODEL]

    print("\n| Design | Reviewed | Wrong verdicts | Objections | Kept the same guess | Final guess still didn't fit |")
    print("|---|---|---|---|---|---|")
    for design in ("D", "D-check", "A-gate"):
        seen = [v for r in records if r["design"] == design for v in reviews(r)]
        objections = [v for v in seen if v[0]]
        print("| {} | {} | {} | {} | {} | {} |".format(
            design, len(seen), sum(objected == ok for objected, ok, _, _ in seen), len(objections),
            sum(same for _, _, same, _ in objections), sum(not final for _, _, _, final in objections)))

    print("\nExpected codes left, compared with a typical fitting guess in the same position (below 1 teaches more)")
    print("| Design | Guess | Number | Median | Teach more than typical |")
    print("|---|---|---|---|---|")
    for design in ("A", "A+"):
        chosen = [r for r in records if r["design"] == design]
        for fitting, ratios in sorted(teaching(chosen).items()):
            print("| {} | {} | {} | {:.2f} | {:.0f}% |".format(
                design, "fits" if fitting else "doesn't fit", len(ratios), median(ratios),
                100 * sum(r < 1 for r in ratios) / len(ratios)))
        misfits = [g for r in chosen for g, fit in zip(r["guesses"][1:], r["fits"][1:]) if not fit]
        print("{}: {} of {} guesses that don't fit are 3 3 4 4".format(design, misfits.count([3, 3, 4, 4]), len(misfits)))
