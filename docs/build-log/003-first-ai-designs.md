# 003: First AI designs, game log and report

- **Date:** 29 December 2026
- **Build approach:** single agent, one pass, with tests written alongside. No challenger review yet.
- **Result:** designs A, A+, B and D, the checking tool (A-check, D-check), a runner with a spending limit and a report. Tested with scripted model replies only. **No real model has played yet, so there are no results.**

## Choices

- **A design is a generator.** It yields a request and is resumed with the reply; whoever runs it does the network call. On the laptop that is the Anthropic SDK in several threads. On the badge the same file can run while the screen keeps drawing.
- **The other step-by-step designs reuse A's loop.** D adds a reviewer and A-check adds a tool. A+ changes only the effort setting. A difference in results then comes from that one change.
- **The prompt requires every guess to fit the clues.** Knuth's strategy sometimes breaks this on purpose to learn more. With the rule stated, a guess that doesn't fit is clearly a mistake and can be counted.
- **The challenger starts fresh.** It sees the clues and the proposed guess, never the player's reasoning. The first guess isn't reviewed because there is nothing to check.
- **B's planned guesses aren't counted as ignoring clues**, because B hadn't seen any. Only its final guess is.
- **Limits sit outside the designs** (`eval/harness.py`): 40 model calls per game and a dollar limit per run.
- **Model failures are losses, network failures are not.** A refusal or a cut-off reply ends the game as a loss with the reason logged. A network error leaves the game out, to be played again.
- **No automatic switch to another model after a refusal.** The API offers it, but it would mix two models in one result.

## What the tests caught

- One mistake in a test's own expectation (a guess I took for a bad one did fit the clues). None in the designs.

## What we don't know yet

- Cost per game. A small pilot has to measure it before the full run.
- Whether the basic game is hard enough. If A already plays like the rules player, no design can improve on it and all will tie. A smaller model or lower effort then says more.
- Which effort makes A+ cost about the same as D.

## Open issues

- Money spent on a game that the budget stops is counted in the run's total but not logged.
- With several workers, a run can go over its limit by the calls already in progress.
- The badge doesn't use these designs yet.
