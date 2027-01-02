# ADR 004: Four layers with dependencies pointing inward

- **Status:** accepted
- **Date:** 2 January 2027
- **Extends:** [ADR 001](001-logic-separate-from-hardware.md)

## Context

The harness grew out of the badge app. It imported the game and the designs from the badge folder, the word game read files while it was imported, and the run script mixed scheduling, API errors and logging, so that loop had no tests. Harder games, a local model and a badge runner are planned, and each would have touched several of these files.

## Decision

The shared code is one package, `tufty_lab/`, with four layers. A layer may import itself and the layers below it in this table, never one above.

| Layer | Holds | May not know about |
|---|---|---|
| `infrastructure/` | Anthropic API, game log, word lists on disk | |
| `evaluation/` | Playing a game under limits, spending limit, run loop, scores, reports | Files, network, the SDK |
| `agents/` | Designs, prompts, tools, what an agent may see | How requests are sent, how games are measured |
| `domain/` | Game rules and the player without AI | AI |

Two thin outer parts put the layers together: the commands in `eval/` and the badge apps in `badge/apps/`.

```mermaid
flowchart TD
    CLI["eval/ commands"] --> I["infrastructure"]
    CLI --> E
    I --> E["evaluation"]
    E --> A["agents"]
    A --> D["domain"]
    B["badge/apps"] --> D
```

The evaluation layer needs a model but may not import one. It takes a function, `ask(request)`, which returns the reply or raises `ModelUnavailable`. `infrastructure/claude.py` supplies the real one and the tests supply a scripted one. Saving a record works the same way.

`tests/test_architecture.py` checks the imports, so breaking a layer fails the tests.

## What we left out

- **Abstract base classes and a dependency injection framework.** Each connection point is a single function, and passing it as an argument is enough.
- **The weather app.** It is complete in its own folder and shares nothing with the harness.

## Consequences

- Another model provider is a new file in `infrastructure/`, provided it accepts and returns the Anthropic message format. Another game is a rules file in `domain/`, a brief in `agents/briefs.py`, a line in `infrastructure/games.py` and its loss score in `evaluation/scoring.py`.
- The run loop can be tested without an API key.
- **Cost: the badge needs a build step.** BadgeOS wants every app complete in its own folder, and the rules now live outside it. `python badge/build.py` copies them in. The alternative, keeping the rules in the badge folder, made the harness depend on the badge.
- The game log stays a plain dict in one format, known to both `match.py` and the reports. We accept that, because it is also the published data format.

## Where things went

Older build log entries use the old names.

| Before | Now |
|---|---|
| `badge/apps/codebreaker/game.py`, `players.py` | `tufty_lab/domain/codebreaker.py`, `rules_player.py` |
| `eval/wordgame.py` | `tufty_lab/domain/wordgame.py`, and the prompt texts in `agents/briefs.py` |
| `badge/apps/codebreaker/designs.py` | `tufty_lab/agents/`: `designs.py`, `briefs.py`, `seat.py`, `tools.py` |
| `eval/harness.py` | `tufty_lab/evaluation/`: `match.py`, `budget.py`, `experiment.py` |
| Logic in `eval/report.py`, `details.py`, `compare.py`, `codebreaker_baselines.py` | `tufty_lab/evaluation/`; the commands keep their names |
| `eval/words/` | `tufty_lab/infrastructure/words/` |
