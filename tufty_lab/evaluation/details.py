"""Looks behind the averages.

1. Replays every logged game, to check the log against the rules.
2. Was the challenger right, and did the player listen?
3. Do guesses that don't fit the clues teach less than guesses that do?
"""
import json
import random
from collections import Counter, defaultdict
from statistics import median

MODEL = "claude-haiku-5-5"
SAMPLE = 40                  # fitting secrets used to work out what a typical fitting guess teaches


def spec_of(rec, games):
    return games[rec.get("game", "codes")]


def own_form(value):
    """JSON has no tuples: turn a logged code or clue back into one."""
    return tuple(value) if isinstance(value, list) else value


def replay_matches(rec, games):
    game = spec_of(rec, games).new_game(own_form(rec["secret"]))
    for guess in rec["guesses"]:
        game.guess(own_form(guess))
    return ([list(r) for _, r in game.history] == rec["clues"] and game.fits == rec["fits"]
            and game.left == rec["left"] and (game.status == "won") == rec["won"])


def fits(spec, history, guess):
    return all(spec.clue(guess, g) == r for g, r in history)


def reviews(rec, games):
    """Yield (objected, proposal really fits, final guess unchanged, final guess fits) per reviewed guess."""
    spec, secret, history, proposal, objected = spec_of(rec, games), own_form(rec["secret"]), [], None, False
    verdicts = any(c["role"] == "challenger" for c in rec["calls"])

    def played(code):
        history.append((code, spec.clue(secret, code)))

    for call in rec["calls"]:
        for said in call["said"]:
            if call["role"] == "challenger":
                objected = not json.loads(said)["fits"]
                if not objected:
                    yield False, fits(spec, history, proposal), True, fits(spec, history, proposal)
                    played(proposal)
            elif isinstance(said, dict) and said["tool"] == "make_guess":
                code = spec.parse(said["input"].get(spec.field))
                if code is None:
                    continue                            # invalid, so neither reviewed nor played
                if objected:
                    yield True, fits(spec, history, proposal), code == proposal, fits(spec, history, code)
                    played(code)
                    objected = False
                elif not history:
                    played(code)
                else:
                    proposal = code
                    if not verdicts:                    # the gate: code is the reviewer
                        objected = not fits(spec, history, code)
                        if not objected:
                            yield False, True, True, True
                            played(code)


def expected_left(clue, guess, possible):
    """Average number of secrets still possible after this guess."""
    return sum(n * n for n in Counter(clue(s, guess) for s in possible).values()) / len(possible)


def teaching(records, games):
    """For fitting and other guesses: expected secrets left, relative to a typical fitting guess."""
    rng, ratios = random.Random(1), defaultdict(list)
    for rec in records:
        spec = spec_of(rec, games)
        possible, clue = spec.secrets(), spec.clue
        for i, (code, result) in enumerate(zip(map(own_form, rec["guesses"]), map(tuple, rec["clues"]))):
            if i > 0 and len(possible) > 2:
                sample = possible if len(possible) <= SAMPLE else rng.sample(possible, SAMPLE)
                typical = sum(expected_left(clue, s, possible) for s in sample) / len(sample)
                ratios[rec["fits"][i]].append(expected_left(clue, code, possible) / typical)
            possible = [c for c in possible if clue(c, code) == result]
    return ratios


def details(records, games):
    lines = []
    say = lines.append
    say("{} games, {} don't match a replay".format(len(records), sum(not replay_matches(r, games) for r in records)))
    records = [r for r in records if r["model"] == MODEL]

    say("\n| Design | Reviewed | Wrong verdicts | Objections | Kept the same guess | Final guess still didn't fit |")
    say("|---|---|---|---|---|---|")
    for design in ("D", "D-check", "A-gate"):
        seen = [v for r in records if r["design"] == design for v in reviews(r, games)]
        objections = [v for v in seen if v[0]]
        say("| {} | {} | {} | {} | {} | {} |".format(
            design, len(seen), sum(objected == ok for objected, ok, _, _ in seen), len(objections),
            sum(same for _, _, same, _ in objections), sum(not final for _, _, _, final in objections)))

    say("\nExpected secrets left, compared with a typical fitting guess in the same position (below 1 teaches more)")
    say("| Design | Guess | Number | Median | Teach more than typical |")
    say("|---|---|---|---|---|")
    for design in ("A", "A+"):
        chosen = [r for r in records if r["design"] == design]
        for fitting, ratios in sorted(teaching(chosen, games).items()):
            say("| {} | {} | {} | {:.2f} | {:.0f}% |".format(
                design, "fits" if fitting else "doesn't fit", len(ratios), median(ratios),
                100 * sum(r < 1 for r in ratios) / len(ratios)))
        misfits = [g for r in chosen for g, fit in zip(r["guesses"][1:], r["fits"][1:]) if not fit]
        if misfits:
            common, times = Counter(map(own_form, misfits)).most_common(1)[0]
            say("{}: {} of {} guesses that don't fit are {}".format(
                design, times, len(misfits), spec_of(chosen[0], games).show(common)))
    return "\n".join(lines)
