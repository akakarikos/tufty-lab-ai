"""A word game in the style of Wordle: find a five-letter word in six guesses.

It gives the AI designs a second game with the same shape as Code breaker, to see which findings
hold in both. Laptop only: entering words with the badge's buttons would be slow.
"""

LETTERS = 5
MAX_GUESSES = 6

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
    """The same interface as codebreaker.Game. The caller supplies the word lists."""

    def __init__(self, secret, answers, allowed):
        self.secret = secret
        self.allowed = allowed       # words accepted as a guess
        self.history = []            # [(guess, clue), ...]
        self.possible = answers      # answers that still fit every clue
        self.left = []               # how many answers were possible after each guess
        self.fits = []               # did each guess fit all the clues before it?
        self.status = "playing"

    def guess(self, word):
        if self.status != "playing":
            raise ValueError("game is over")
        if word not in self.allowed:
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
