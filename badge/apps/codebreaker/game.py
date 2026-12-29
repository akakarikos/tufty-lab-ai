# Code breaker rules and game state (Mastermind: find the hidden colour code).
# No badge imports here, so the same file runs on the badge and on a laptop.

import random

SLOTS = 4
COLOURS = 6          # colours are numbered 1 to 6
MAX_GUESSES = 8

PLAYING, WON, LOST = "playing", "won", "lost"


def all_codes():
    """Every possible code, in order: 1111, 1112 ... 6666."""
    codes = [()]
    for _ in range(SLOTS):
        codes = [c + (n,) for c in codes for n in range(1, COLOURS + 1)]
    return codes


def is_valid(code):
    """Check a guess. AI players will send guesses too, so don't trust the shape."""
    return (isinstance(code, (tuple, list)) and len(code) == SLOTS
            and all(type(n) is int and 1 <= n <= COLOURS for n in code))


def clue(secret, guess):
    """Return (exact, misplaced): right colour in the right place, right colour elsewhere."""
    exact = 0
    shared = 0
    for i in range(SLOTS):
        if secret[i] == guess[i]:
            exact += 1
    for n in range(1, COLOURS + 1):
        shared += min(secret.count(n), guess.count(n))
    return exact, shared - exact


class Game:
    """One game. `history` is all a player may see; `secret` is for the referee only."""

    def __init__(self, secret=None):
        if secret is None:
            secret = [random.randint(1, COLOURS) for _ in range(SLOTS)]
        if not is_valid(secret):
            raise ValueError("bad secret")
        self.secret = tuple(secret)
        self.history = []            # [(guess, (exact, misplaced)), ...]
        self.possible = all_codes()  # codes that still fit every clue
        self.left = []               # how many codes were possible after each guess
        self.broke_clues = 0         # guesses that earlier clues had already ruled out
        self.status = PLAYING

    def guess(self, code):
        """Play one guess and return its clue."""
        if self.status != PLAYING:
            raise ValueError("game is over")
        if not is_valid(code):
            raise ValueError("a guess is {} numbers from 1 to {}".format(SLOTS, COLOURS))
        code = tuple(code)
        if code not in self.possible:
            self.broke_clues += 1
        result = clue(self.secret, code)
        self.possible = [c for c in self.possible if clue(c, code) == result]
        self.history.append((code, result))
        self.left.append(len(self.possible))
        if result[0] == SLOTS:
            self.status = WON
        elif len(self.history) == MAX_GUESSES:
            self.status = LOST
        return result
