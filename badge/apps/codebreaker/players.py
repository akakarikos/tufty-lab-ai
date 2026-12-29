# Players for Code breaker. A player is a function: history in, next guess out.
#   history = [(guess, (exact, misplaced)), ...]   guess = 4 numbers from 1 to 6
# Each AI design will be another function like this, so all play the same game.
# No badge imports here.

import random
from game import all_codes, clue


def rules_player(history, choose=random.choice):
    """No AI: guess any code that fits every clue so far."""
    return choose([code for code in all_codes()
                   if all(clue(code, guess) == result for guess, result in history)])
