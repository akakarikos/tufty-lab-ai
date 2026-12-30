# 005: First release run, 50 games per design

- **Date:** 30 December 2026
- **What ran:** Claude Haiku 5.5, the basic game, 50 hidden codes, the same for every design. About $1.30 in total.
- **Status:** the numbers come from the report on the laptop that ran the games. The game log still has to be added to `results/` and checked.

| Design | Won | Average guesses | Against A (95% interval) | Ignored a clue | Calls | $ per game |
|---|---|---|---|---|---|---|
| Z rules, no AI | 100% | 4.74 | -0.10 (-0.44 to +0.26) | 0% | 0 | 0 |
| A single agent | 100% | 4.84 | | 34.4% | 4.9 | 0.0033 |
| A+ more thinking | 100% | 4.78 | -0.06 (-0.30 to +0.18) | 40.7% | 4.8 | 0.0051 |
| B plan, then run | 74% | 6.74 | +1.90 (+1.52 to +2.32) | 6.1% | 2.0 | 0.0019 |
| D challenger | 100% | 4.60 | -0.24 (-0.46 to -0.02) | 13.3% | 9.4 | 0.0054 |
| A-check, tool offered | 100% | 4.98 | +0.14 (-0.10 to +0.36) | 35.2% | 5.0 | 0.0034 |
| D-check, both | 100% | 4.56 | -0.28 (-0.56 to +0.02) | 2.2% | 10.6 | 0.0067 |

## What it shows

- **The challenger makes the agent follow the rules better.** Guesses that ignored a clue fell from 34% to 13%, for 64% more money. More thinking (A+) cost almost the same as the challenger and did not reduce them.
- **It may also shorten games, but only just.** The interval barely excludes zero, and five designs were compared with A. With that many comparisons, one false difference is not unlikely. Treat it as a hint.
- **Offering a tool is not the same as using it.** A-check made 5.0 calls for 4.98 guesses, so the free checking tool was almost never called and changed nothing.
- **Planning ahead is cheapest and clearly worst.** B lost 26% of its games. It rarely ignored a clue in its last guess, so most losses came from a plan that left more than one possible code.
- **Rules without AI play as well as the agents here, for nothing.** That was expected on the basic game (ADR 002).

## Predictions, checked

| Prediction | Result |
|---|---|
| B does clearly worse than A | Right |
| D cuts ignored clues | Right |
| The checking tool does the same for less money | Wrong: the model didn't use it |
| A+ matches D for the same money | Not for following the clues. For guesses, no clear answer yet |

## Added after seeing the results

**A-gate:** code checks every guess and objects exactly as the challenger does: same moment, same message, one revision. It separates two things the first run mixed up: whether checking helps, and whether the check needs a second agent. Because it was added afterwards, it is a follow-up test and not part of the original plan.

Prediction: A-gate ignores fewer clues than D and costs about as much as A.
