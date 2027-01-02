"""What the designs need to know about each game: its rules in words, guess format and clue format.

A new game is a new class here. The designs themselves don't change.
"""
from ..domain import codebreaker, wordgame

FIT_RULE = ("Every guess must fit all the clues so far. A guess fits when, if it were the hidden {}, every earlier "
            "guess would have received exactly the clue it received.")


class CodeBreaker:
    """Everything the designs need to know about one game. Another game is another class like this."""
    name = "codes"
    field = "code"               # what a guess is called in the tools
    max_guesses = codebreaker.MAX_GUESSES
    new_game = codebreaker.Game
    secrets = staticmethod(codebreaker.all_codes)   # everything that can be hidden
    clue = staticmethod(codebreaker.clue)

    rules = """You are playing a code-breaking game. The hidden code is {slots} numbers, each from 1 to {colours}. Numbers can repeat. You have {guesses} guesses.

After each guess you get a clue:
- "right place" counts positions where your guess has the correct number.
- "wrong place" counts further numbers that are in the code but in another position. Each number in the code is counted at most once.

{fit}

Solve the code in as few guesses as possible.""".format(
        slots=codebreaker.SLOTS, colours=codebreaker.COLOURS, guesses=codebreaker.MAX_GUESSES, fit=FIT_RULE.format("code"))
    schema = {"type": "array", "items": {"type": "integer", "enum": list(range(1, codebreaker.COLOURS + 1))},
              "description": "Exactly {} numbers from 1 to {}, in order.".format(codebreaker.SLOTS, codebreaker.COLOURS)}
    start = "Find the code."
    found = "Correct, you found the code."
    valid_guess = "a guess is exactly {} numbers from 1 to {}.".format(codebreaker.SLOTS, codebreaker.COLOURS)

    @staticmethod
    def parse(value):
        """The model's guess in the game's own form, or None if it isn't valid."""
        return tuple(value) if codebreaker.is_valid(value) else None

    @staticmethod
    def show(guess):
        return " ".join(str(n) for n in guess)

    @staticmethod
    def show_clue(guess, result):
        return "{} right place, {} wrong place".format(result[0], result[1])


class Words:
    """The word game. Same fields as CodeBreaker."""
    name = "words"
    field = "word"
    max_guesses = wordgame.MAX_GUESSES
    clue = staticmethod(wordgame.clue)

    rules = """You are playing a word-guessing game. The hidden word is a common English word of {letters} letters. You have {guesses} guesses, and each must be a real English word of {letters} letters.

After each guess you get a clue for each letter, in order:
- "right place" means the letter is in the word at this position.
- "wrong place" means the letter is in the word but at another position.
- "absent" means the letter is not in the word.
If your guess repeats a letter, it is marked "right place" or "wrong place" only as many times as the word contains it. Any further copies are marked "absent".

{fit}

Find the word in as few guesses as possible.""".format(
        letters=wordgame.LETTERS, guesses=wordgame.MAX_GUESSES, fit=FIT_RULE.format("word"))
    schema = {"type": "string", "description": "One English word of exactly {} letters.".format(wordgame.LETTERS)}
    start = "Find the word."
    found = "Correct, you found the word."
    valid_guess = "a guess is one English word of exactly {} letters that is in the word list.".format(wordgame.LETTERS)

    def __init__(self, answers, allowed):
        self._answers, self._allowed = answers, allowed

    def secrets(self):
        return self._answers

    def new_game(self, secret):
        return wordgame.WordGame(secret, self._answers, self._allowed)

    def parse(self, value):
        word = value.strip().lower() if isinstance(value, str) else None
        return word if word in self._allowed else None

    @staticmethod
    def show(guess):
        return guess.upper()

    @staticmethod
    def show_clue(guess, result):
        return ", ".join("{} {}".format(letter.upper(), wordgame.NAMES[mark]) for letter, mark in zip(guess, result))
