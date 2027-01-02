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
| Designs A, A+, B and D, with game log and report | Built |
| Pilot with real models, 5 games per design | Done, [too small to compare designs](docs/build-log/004-pilot.md) |
| First release, 50 games per design | [Done on Haiku 5.5](docs/build-log/005-first-release-run.md) |
| Same test with a word game | [Built](docs/build-log/006-word-game.md), waiting for its run |
| Designs C, E and F | Later |

## First results

Claude Haiku 5.5, basic game, the same 50 hidden codes for every design:

| | Design | Won | Average guesses | Broke the rule* | $ per game |
|---|---|---|---|---|---|
| Z | Rules, no AI | 100% | 4.74 | 0% | 0 |
| A | Single agent | 100% | 4.84 | 34% | 0.0033 |
| A+ | Single agent, more thinking | 100% | 4.78 | 41% | 0.0051 |
| B | Plan, then run | 74% | 6.74 | 6% | 0.0019 |
| D | Challenger: a second agent checks | 100% | 4.60 | 13% | 0.0054 |
| A-gate | Code checks | 100% | 4.68 | 8% | 0.0048 |
| A-check | Checking tool offered | 100% | 4.98 | 35% | 0.0034 |

\* Guesses that didn't fit all earlier clues, although the prompt requires it.

**What I'd choose and why:** put the check in the workflow, in code where the rule can be coded.

- Checking every guess cut rule-breaking. Spending about the same on more thinking didn't.
- Code did it as well as a second agent, with fewer calls.
- Offering the check as a tool did nothing: the agent never called it.
- None of this clearly shortened the games, and on this easy version rules without AI do as well for nothing.

[Intervals, limits and checked predictions](docs/build-log/005-first-release-run.md) · [Raw data](results/runs.jsonl)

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

## Architecture

The code is in four layers, and imports only point downwards. A test enforces it. [ADR 004](docs/adr/004-layers.md) explains the choice and its cost.

```mermaid
flowchart TD
    CLI["eval/: commands"] --> I["infrastructure: Claude API, game log, word lists"]
    CLI --> E
    I --> E["evaluation: limits, run loop, scores, reports"]
    E --> A["agents: designs, prompts, tools"]
    A --> D["domain: game rules, player without AI"]
    B["badge/apps: screen and buttons"] --> D
```

- **Every design gets identical inputs.** All of them play the same list of hidden codes, so differences come from the design and not from luck of the draw.
- **Safeguards sit outside the agents.** The evaluation layer applies the same call and spending limits to every design.
- **Designs never call the network.** They hand over a request and wait for the reply, so the same design can run on a laptop or later on the badge.
- **Logic stays separate from hardware.** See [ADR 001](docs/adr/001-logic-separate-from-hardware.md).

Still to come: running the agent loop on the badge itself.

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

Add `--game words` to `run.py` for the word game, then compare the two with `python eval/compare.py`.

Install Code breaker on a badge (not yet tried on real hardware):

1. Connect the badge with USB-C and double-tap RESET. A drive named TUFTY appears.
2. Run `python badge/build.py` and copy `dist/apps/codebreaker` into `/apps` on the drive.
3. Eject the drive and reset the badge, then pick the app from the menu.
