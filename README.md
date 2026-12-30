![Architecture landscape: data sources feed the Tufty 2350 badge, which runs the app and agent loop, calls Claude or a small local model, and sends runs to a measurement layer. Only the weather app, its rules and the laptop tests are built so far.](docs/images/architecture.svg)

*This diagram shows the first plan, with three tasks. Code breaker has since replaced them and is not drawn yet.*

# tufty-lab

**Which AI agent architecture works best, and what does it cost?**

tufty-lab tests that question on a [Pimoroni Tufty 2350](https://shop.pimoroni.com/products/tufty-2350), a badge with a 320×240 screen, five front buttons and 520 KB of SRAM. Several agent designs will play the same game, Code breaker, with the same tools, hidden codes and measurements, and the results will be published here.

[Experiment plan](docs/plan.md) · [Decisions](docs/adr/) · [Build log](docs/build-log/) · [References](docs/references.md)

## Status

| Step | State |
|---|---|
| Weather app, rules only (Z) | Built, 4 logic tests passing on a laptop |
| Code breaker game, playable by a person or by rules | Built, tested on a laptop with a fake badge |
| First run on the real badge | Next, waiting for the kit |
| Challenger review of the baseline | Planned |
| Designs A, A+, B and D, with game log and report | Built, tested with scripted model replies |
| Pilot with real models, 5 games per design | Done, [too small to compare designs](docs/build-log/004-pilot.md) |
| First release, 50 games per design | [Run on Haiku 5.5](docs/build-log/005-first-release-run.md); one follow-up test and the log check are open |
| Designs C, E and F | After the first release |

## First results

Claude Haiku 5.5, basic game, the same 50 hidden codes for every design:

| | Design | Won | Average guesses | Ignored a clue | $ per game |
|---|---|---|---|---|---|
| Z | Rules, no AI | 100% | 4.74 | 0% | 0 |
| A | Single agent | 100% | 4.84 | 34% | 0.0033 |
| A+ | Single agent, more thinking | 100% | 4.78 | 41% | 0.0051 |
| B | Plan, then run | 74% | 6.74 | 6% | 0.0019 |
| D | Challenger | 100% | 4.60 | 13% | 0.0054 |

- A challenger made the agent follow the rules better than spending the same money on more thinking. Whether it also shortens games is less certain.
- A free checking tool changed nothing, because the model almost never called it.
- On this easy version, rules without AI do just as well for nothing.

[Intervals, caveats and checked predictions](docs/build-log/005-first-release-run.md)

## The designs

| | Design | What it tests |
|---|---|---|
| Z | Rules only, no AI | The reference: already close to perfect on the basic game |
| A | Single agent calling tools step by step | The agent baseline |
| A+ | The same agent with a bigger thinking budget | Whether extra agents beat spending the same on one |
| B | Plan the guesses up front, then play them | Whether fewer model calls keep the quality |
| C | Competing agents, best answer picked | Whether choosing between answers beats one answer |
| D | Draft, challenge, revise | Whether a second opinion is worth its cost |
| E | Router: rules for clear cases, an agent for the rest | Cost and speed against accuracy |
| F | Small local model on the laptop | When a small model is good enough |

## The task

![Code breaker screens, drawn on a laptop: title, a game in progress, and a finished game played by the rules](docs/images/codebreaker-preview.png)

*Drawn on a laptop with the badge's own font. Photos will follow when the kit arrives.*

Find a hidden code of 4 colours out of 6 in at most 8 guesses. Code can score every game and every guess exactly, and the best possible play is known. [ADR 002](docs/adr/002-one-game-as-main-task.md) explains why one game replaced the three tasks planned at first.

| No-AI player | Won in 8 | Average guesses | Worst |
|---|---|---|---|
| Rules: any code that fits the clues | 100% | 4.64 | 7 |
| Minimax, the best known worst case | 100% | 4.48 | 5 |

Rules nearly solve the basic game, so AI has to earn its place on harder versions: unreliable clues, and twists explained in words. See the [plan](docs/plan.md).

## Architecture choices

The separation of logic and hardware is in place. The other three are design decisions for the agent work ahead.

- **The agent loop will run on the badge.** The model only decides the next step. The badge holds the goal, runs the tools and enforces the limits.
- **Logic stays separate from hardware.** Pure functions run under pytest on a laptop, and agent designs can replace them without touching the badge code. See [ADR 001](docs/adr/001-logic-separate-from-hardware.md).
- **Safeguards sit outside the agents.** Every design gets the same round limit, tool list and rules-only fallback.
- **Every design gets identical inputs.** All of them play the same list of hidden codes, so differences come from the design and not from luck of the draw.

## Try it

Run the logic tests on a laptop:

```
pip install pytest
pytest tests
```

Score the no-AI players (about 20 seconds on 4 cores):

```
python eval/codebreaker_baselines.py
```

Let the AI designs play. This calls the Anthropic API and costs money, so use a key with a low spending limit and start small:

```
pip install -r eval/requirements.txt
export ANTHROPIC_API_KEY=...
python eval/run.py --designs A --games 5 --model claude-haiku-5-5 --max-usd 1
python eval/report.py
```

Install Code breaker on a badge (not yet tried on real hardware):

1. Connect the badge with USB-C and double-tap RESET. A drive named TUFTY appears.
2. Copy `badge/apps/codebreaker` into `/apps` on the drive.
3. Eject the drive and reset the badge, then pick the app from the menu.
