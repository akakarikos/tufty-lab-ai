"""A word game in the style of Wordle: find a five-letter word in six guesses.

It gives the AI designs a second game with the same shape as Code breaker, to see which findings
hold in both. Laptop only: entering words with the badge's buttons would be slow.
"""
import random
from pathlib import Path

from designs import FIT_RULE

LETTERS = 5
MAX_GUESSES = 6
WORDS = Path(__file__).parent / "words"
ANSWERS = (WORDS / "answers.txt").read_text().split()             # may be the hidden word
ALLOWED = frozenset((WORDS / "allowed.txt").read_text().split())  # accepted as a guess

ABSENT, WRONG_PLACE, RIGHT_PLACE = 0, 1, 2
NAMES = ("absent", "wrong place", "right place")


def clue(secret, guess):
    """One mark per letter. A repeated letter is marked only as often as the secret has it."""
    marks = [RIGHT_PLACE if s == g else ABSENT for s, g in zip(secret, guess)]
    spare = [s for s, mark in zip(secret, marks) if mark != RIGHT_PLACE]
    for i, letter in enumerate(guess):
        if marks[i] != RIGHT_PLACE and letter in spare:
            marks[i] = WRONG_PLACE
            spare.remove(letter)
    return tuple(marks)


class WordGame:
    """The same interface as game.Game."""

    def __init__(self, secret=None):
        self.secret = secret or random.choice(ANSWERS)
        self.history = []            # [(guess, clue), ...]
        self.possible = ANSWERS      # answers that still fit every clue
        self.left = []               # how many answers were possible after each guess
        self.fits = []               # did each guess fit all the clues before it?
        self.status = "playing"

    def guess(self, word):
        if self.status != "playing":
            raise ValueError("game is over")
        if word not in ALLOWED:
            raise ValueError("not in the word list")
        # Checked against the clues, not the answer list, because the player doesn't know that list.
        self.fits.append(all(clue(word, g) == r for g, r in self.history))
        result = clue(self.secret, word)
        self.possible = [w for w in self.possible if clue(w, word) == result]
        self.history.append((word, result))
        self.left.append(len(self.possible))
        if word == self.secret:
            self.status = "won"
        elif len(self.history) == MAX_GUESSES:
            self.status = "lost"
        return result


class Words:
    """The word game as the designs see it. Same fields as designs.CodeBreaker."""
    name = "words"
    field = "word"
    max_guesses = MAX_GUESSES
    new_game = WordGame
    clue = staticmethod(clue)

    rules = """You are playing a word-guessing game. The hidden word is a common English word of {letters} letters. You have {guesses} guesses, and each must be a real English word of {letters} letters.

After each guess you get a clue for each letter, in order:
- "right place" means the letter is in the word at this position.
- "wrong place" means the letter is in the word but at another position.
- "absent" means the letter is not in the word.
If your guess repeats a letter, it is marked "right place" or "wrong place" only as many times as the word contains it. Any further copies are marked "absent".

{fit}

Find the word in as few guesses as possible.""".format(
        letters=LETTERS, guesses=MAX_GUESSES, fit=FIT_RULE.format("word"))
    schema = {"type": "string", "description": "One English word of exactly {} letters.".format(LETTERS)}
    start = "Find the word."
    found = "Correct, you found the word."
    valid_guess = "a guess is one English word of exactly {} letters that is in the word list.".format(LETTERS)

    @staticmethod
    def parse(value):
        word = value.strip().lower() if isinstance(value, str) else None
        return word if word in ALLOWED else None

    @staticmethod
    def show(guess):
        return guess.upper()

    @staticmethod
    def show_clue(guess, result):
        return ", ".join("{} {}".format(letter.upper(), NAMES[mark]) for letter, mark in zip(guess, result))
