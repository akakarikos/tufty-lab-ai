# 004: Pilot with real models

- **Date:** 30 December 2026
- **What ran:** 5 hidden codes, designs A, A+ and D, on Claude Haiku 5.5 and Claude Opus 5.6. Total cost about $0.96.
- **Purpose:** measure cost and choose the model. **Five games are too few to compare designs.**

| Model | Design | Won | Average guesses | Ignored a clue | Calls | $ per game |
|---|---|---|---|---|---|---|
| none | Z | 100% | 5.00 | 0% | 0 | 0 |
| Haiku 5.5 | A | 100% | 4.80 | 42.1% | 4.8 | 0.0045 |
| Haiku 5.5 | A+ | 100% | 4.60 | 33.3% | 4.6 | 0.0036 |
| Haiku 5.5 | D | 100% | 4.60 | 11.1% | 9.2 | 0.0059 |
| Opus 5.6 | A | 100% | 4.80 | 0% | 4.8 | 0.0540 |
| Opus 5.6 | A+ | 100% | 4.20 | 0% | 4.2 | 0.0608 |
| Opus 5.6 | D | 100% | 4.00 | 0% | 7.0 | 0.0624 |

## What it showed

- **A false win.** The report gave Opus D 0.8 fewer guesses than A, with an interval that excluded zero. But D made 7 calls per game: 4 guesses and 3 reviews, so the challenger never objected and D played exactly like A. The difference was luck.
- **Why:** in a simulation of two identical players, 5 games gave such a false difference 14% of the time, and 50 games about 5%, as intended. The report now gives no interval below 20 games, and shows objections per game.
- **Opus has no mistakes for a challenger to catch** in this sample: it never ignored a clue.
- **Haiku does, and D seems to catch them** (8 of 19 guesses ignored a clue with A, 2 of 18 with D). Fewer such guesses did not visibly shorten the games.
- **The basic game leaves little room.** Every design won every game at about the level of the rules player (4.64 over many games). With 50 games, a difference in average guesses smaller than about 0.3 can't be detected, and the best possible play is only about 0.3 better than the rules.
- **A+ is not a fair match for D on Haiku yet.** High effort cost no more than medium here. On Opus the costs did match.

## Decision

Run the first release on Haiku 5.5. It costs about a tenth of Opus and makes mistakes that the designs can fix. On the basic game the share of ignored clues will say more than the number of guesses. Differences in guesses need a harder version of the game.
