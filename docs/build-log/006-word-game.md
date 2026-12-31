# 006: The same test with a word game

- **Date:** 31 December 2026
- **Build approach:** single agent, one pass, tests alongside. No challenger review.
- **Status:** built and tested with scripted replies. **No AI has played it yet.**

## What stayed the same

Designs, model (Claude Haiku 5.5), effort settings, limits, 50 games per design. Moving the game's texts out of the designs didn't change the first game: for a scripted game with each design, the requests before and after are identical, and all published games still replay correctly.

## What differs

| | Code breaker | Word game |
|---|---|---|
| Secret | 4 numbers from 1 to 6: 1,296 codes | Five-letter word: 2,344 common words |
| Guesses allowed | 8 | 6 |
| Clue | Two totals | A mark for every letter |
| A loss counts as | 9 | 7 |
| Rules player on the 50 secrets | 4.74 guesses, 100% won | 4.38 guesses, 100% won |

B still plans 5 guesses. In the word game that leaves exactly one, as many as it would get anyway.

## Predictions, before any AI game

1. A breaks the rule at least as often as with numbers (34%), because letters are harder to check.
2. D and A-gate both cut that share clearly.
3. The gap between D and A-gate is larger than before, because the challenger misjudges more spelling than numbers.
4. A-check's tool stays unused.
5. A+ doesn't cut the share.
6. B is again the worst.
7. The rules player needs fewer guesses than A, helped by knowing the word list.

## What the tests caught

- One wrong expectation of my own about repeated letters. The code was right.
