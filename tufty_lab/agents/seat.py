"""A design's place at the table: what it may see and do, and the check on its guesses."""

FITS = "Fits all clues."


class Seat:
    """What a design may use: the clues so far and the right to guess."""

    def __init__(self, game, spec):
        self._game = game
        self.spec = spec
        self.informed = []          # for each guess: could the player see the earlier clues?
        self.invalid = 0
        self.nudges = 0             # replies without the expected tool call
        self.objections = 0         # challenger said no

    @property
    def history(self):
        return list(self._game.history)

    @property
    def over(self):
        return self._game.status != "playing"

    def guess(self, value, informed=True):
        """Play a guess. Returns (ok, text for the model)."""
        guess = self.spec.parse(value)
        if guess is None:
            self.invalid += 1
            return False, "Not played: " + self.spec.valid_guess
        result = self._game.guess(guess)
        self.informed.append(informed)
        if self._game.status == "won":
            return True, self.spec.found
        return True, "{}. {} guesses left.".format(
            self.spec.show_clue(guess, result), self.spec.max_guesses - len(self._game.history))


def history_text(spec, history):
    return "\n".join("Guess {}: {} -> {}".format(i + 1, spec.show(g), spec.show_clue(g, r))
                     for i, (g, r) in enumerate(history))


def check(spec, history, value):
    """The checking tool of game version 2. Returns (ok, text)."""
    guess = spec.parse(value)
    if guess is None:
        return False, "Not checked: " + spec.valid_guess
    problems = ["guess {} would have scored {}, but scored {}".format(
                    i + 1, spec.show_clue(g, spec.clue(guess, g)), spec.show_clue(g, r))
                for i, (g, r) in enumerate(history) if spec.clue(guess, g) != r]
    return True, "Does not fit: " + "; ".join(problems) + "." if problems else FITS
