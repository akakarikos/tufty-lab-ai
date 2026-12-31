# 005: First release, 50 games per design

- **Date:** 30 December 2026
- **What ran:** Claude Haiku 5.5, the basic game, the same 50 hidden codes for every design. About $1.53 in total.
- **Data:** every guess, clue and model call is in `results/runs.jsonl`. Replaying all games against the rules found no mismatch. `python eval/report.py` and `python eval/details.py` reproduce the numbers below.

| Design | Won | Average guesses | Against A (95% interval) | Didn't fit the clues | Calls | $ per game | Median seconds |
|---|---|---|---|---|---|---|---|
| Z rules, no AI | 100% | 4.74 | -0.10 (-0.44 to +0.26) | 0% | 0 | 0 | 0 |
| A single agent | 100% | 4.84 | | 34.4% | 4.9 | 0.0033 | 22 |
| A+ more thinking | 100% | 4.78 | -0.06 (-0.30 to +0.18) | 40.7% | 4.8 | 0.0051 | 31 |
| B plan, then run | 74% | 6.74 | +1.90 (+1.52 to +2.32) | 6.1% | 2.0 | 0.0019 | 15 |
| D challenger | 100% | 4.60 | -0.24 (-0.46 to -0.02) | 13.3% | 9.4 | 0.0054 | 40 |
| A-gate, check in code | 100% | 4.68 | -0.16 (-0.38 to +0.06) | 8.2% | 6.0 | 0.0048 | 28 |
| A-check, tool offered | 100% | 4.98 | +0.14 (-0.10 to +0.36) | 35.2% | 5.0 | 0.0034 | 21 |
| D-check, both | 100% | 4.56 | -0.28 (-0.56 to +0.02) | 2.2% | 10.6 | 0.0067 | 42 |

"Didn't fit the clues" is the share of guesses that broke the instruction that every guess must fit all earlier clues.

## What it shows

1. **Checking every guess works. More thinking doesn't.** A challenger or a check in code cut the guesses that broke the rule from 34% to 13% and 8%. A+ cost about as much and didn't reduce them.
2. **The check didn't need a second agent.** Between D and A-gate no difference was found in guesses, in rule-breaking or in cost. The gate makes fewer calls and its verdicts can't be wrong.
3. **The same model could check, but didn't check itself.** As the challenger, Haiku judged 179 of 180 guesses correctly. As the player, it broke the same rule in a third of its guesses.
4. **An offered tool went unused.** In A-check the player never called the free checking tool, not once in 50 games. In D-check it did, about as often as the challenger objected.
5. **Advice is not enforcement.** Told that a guess didn't fit, the player sent the same guess again in 17 of 62 cases (D) and 11 of 63 (A-gate). The message says the reviewer can be wrong, which allows this. A gate that refuses the guess would bring the share to zero; that wasn't tested.
6. **Planning ahead is cheapest and clearly worst.** In all 13 lost games the plan left at least two possible codes for the single last guess.
7. **Following the rule better hardly showed in the result.** D's advantage of 0.24 guesses is the only one whose interval excludes zero, only just, and six designs were compared with A. It is a hint, not a finding. Rules without AI did as well as every agent, for nothing.

## A closer look at the guesses that didn't fit

The first version of this page called them ignored clues, meaning mistakes. Some may be deliberate: a guess that can't be right can still teach a lot, and Knuth's strategy uses this. 59 of the 143 in A and A+ are 3 3 4 4 or 1 1 3 3, which look like fixed second moves after the opening 1 1 2 2. (An earlier version counted only 3 3 4 4.)

On the whole they were not clever, though. Compared with a typical fitting guess in the same position, the median one left about 19% more codes possible, and only about 1 in 5 taught more. They are best described as breaking an instruction, at a small cost.

## Predictions, checked

| Prediction | Result |
|---|---|
| B does clearly worse than A | Right |
| D reduces guesses that don't fit | Right |
| The checking tool does the same for less money | Wrong: the model didn't use it |
| A+ matches D for the same money | Wrong for following the rule. For guesses, no clear difference |
| A-gate breaks the rule less often than D | Not shown: 8% against 13% could be luck |
| A-gate costs about as much as A | Wrong: 45% more, because the player thinks again after each objection |

A-gate was added after the first results were known, so it is a follow-up test and not part of the original plan.

## Limits

- One small model, one easy game, one prompt per design.
- The checks can be done exactly in code here. Where they can't, a challenger may still be the only option.
- Average times are distorted by a few very long waits (up to about 30 minutes) during the run, so the table gives medians. The cause wasn't logged.
