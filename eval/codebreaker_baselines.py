"""Score the no-AI players for Code breaker, as reference points for the AI designs.

Run on a laptop: python eval/codebreaker_baselines.py
"""
import os
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "badge", "apps", "codebreaker"))
from game import MAX_GUESSES, SLOTS, all_codes, clue
from players import rules_player

ROUNDS = 5           # games per secret for the rules player, which uses chance; round number = seed
CODES = all_codes()


def play(player, secret):
    """Guesses needed to find the secret. No limit, so losses show up as > MAX_GUESSES."""
    history = []
    while True:
        guess = player(history)
        result = clue(secret, guess)
        history.append((guess, result))
        if result[0] == SLOTS:
            return len(history)


def make_minimax():
    """Knuth's strategy: the guess whose worst-case clue leaves the fewest codes."""
    table = {g: {s: clue(s, g) for s in CODES} for g in CODES}
    known = {}

    def player(history):
        key = tuple(history)
        if not key:
            return (1, 1, 2, 2)
        if key not in known:
            possible = [c for c in CODES if all(table[g][c] == r for g, r in history)]
            fits = set(possible)
            known[key] = min(CODES, key=lambda g: (
                max(Counter(table[g][s] for s in possible).values()), g not in fits, g))
        return known[key]

    return player


def rules_round(seed):
    random.seed(seed)
    return [play(rules_player, s) for s in CODES]


def minimax_round():
    player = make_minimax()
    return [play(player, s) for s in CODES]


def report(name, scores):
    won = sum(s <= MAX_GUESSES for s in scores)
    print("| {} | {} | {:.1f}% | {:.2f} | {} |".format(
        name, len(scores), 100 * won / len(scores), sum(scores) / len(scores), max(scores)))


if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        minimax = pool.submit(minimax_round)
        rules = [s for scores in pool.map(rules_round, range(ROUNDS)) for s in scores]
        print("| Player | Games | Won in {} | Average guesses | Worst |".format(MAX_GUESSES))
        print("|---|---|---|---|---|")
        report("Rules (any code that fits)", rules)
        report("Minimax (Knuth)", minimax.result())
