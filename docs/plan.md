# Experiment plan

One question: **which agent architecture works best, and what does it cost?** Several agent designs play the same game on the same badge, measured the same way, and the results are published as a comparison.

There are two layers:

1. **Agents that run on the badge**: different designs for the same task (below).
2. **Agents that write the badge code**: different ways of building the apps (further below).

## The task: Code breaker

Find a hidden code of 4 colours out of 6 in at most 8 guesses. After each guess the player learns how many colours are in the right place and how many are right but misplaced. [ADR 002](adr/002-one-game-as-main-task.md) explains the choice.

Scores, all computed in code:

| Score | What it tells us |
|---|---|
| Solved, and in how many guesses | The result |
| Guesses that ignored an earlier clue (`broke_clues`) | Reasoning mistakes, even in games that were won |
| Codes still possible after each guess (`left`) | How much each guess taught |
| Invalid guesses | Whether the design follows the format |

Reference points: the rules player averages 4.64 guesses and minimax 4.48, never needing more than 5 ([build log 002](build-log/002-codebreaker.md)).

### Versions, one change at a time

1. **Basic game**, clues only. Can each design reason from evidence?
2. **With a checking tool** that says whether a guess fits the clues. How much does one good tool help, compared with a better design?
3. **Unreliable clues**: one clue per game may be wrong. The current rules player breaks here, because no code may fit.
4. **A twist told in words**, such as "no colour appears twice" or "the first two match". Rules in code need a programmer for every twist; a model can read it.

Versions 3 and 4 are where AI has a chance to be worth its cost. Each needs a rules player updated for it, to keep the comparison fair.

### First predictions

Written before any AI run, to be checked against the results:

- B does clearly worse than A: guesses planned before seeing the clues can't use them.
- D cuts ignored clues, but the checking tool in version 2 does the same for less money.
- E matches the rules player on version 1 at no model cost, which says more about the task than the design.
- F often ignores clues on version 1 and gains the most from the checking tool.

### Other tasks

Weather stays as the Wi-Fi and display test. Card triage and the portfolio explainer are parked. If a second task is needed, an incident pager (find the injected fault from metrics and logs) is the first candidate.

## Agent designs (layer 1)

| | Design | How it works | Tests |
|---|---|---|---|
| A | Single agent | One loop; the model calls tools step by step | The baseline |
| B | Plan, then run | The model plans all tool calls at once, the badge runs them, one last call writes the result | Fewer calls: cheaper and faster, at what quality? |
| C | Competing agents | Two agents (different prompts or models) answer; buttons A/B or a judge picks | Preference |
| D | Challenger | One agent drafts, a challenger checks each claim against the tool results, the first revises (capped rounds) | Does a second opinion catch mistakes, and is it worth the cost? |
| E | Router | Clear cases go to rules in code or a specialised agent, only unclear ones to the general agent | Cost and speed against accuracy |
| F | Small local model | Same loop as A, but the badge calls a small language model (for example Gemma) running on the laptop instead of Claude | When is a small local model good enough? Cost, speed and accuracy against A |
| (Z) | Rules only | No AI: the current weather baseline | The floor every design must beat |

Optional: design A run on a server instead of the badge, to compare on-device with cloud.

### The agent loop on the badge

The badge holds the goal, the tools and the loop; the model only decides the next step. The badge sends the Anthropic Messages API the goal and its tool list, runs each `tool_use` the reply asks for, returns `tool_result`s, and repeats until there are no more tool calls.

Tools for Code breaker: `make_guess(code)`, which returns the clue, and `check_guess(code)` from version 2 on.

Safeguards, shared by every design (in `shared/`, not inside designs):
- A cap on model calls per game. The game itself allows 8 guesses; set the cap when building design A, and count hitting it as a loss.
- Only the listed tools run, and the game refuses invalid guesses.
- A separate API key with a monthly spending limit, in `secrets.py`, never in git.
- With no Wi-Fi or no reply, fall back to the rules player, and record that it happened.
- Tool results are cut down to a few lines before they go back to the model.
- Tool descriptions are written for the model (they are part of the prompt), return task-shaped values ("rain_chance_after_15h: 70%") and structured errors that say what to do next. Keep the tool count low and measure the effect.

## Metrics (every run)

- Time from trigger to finished screen, and time per model call.
- Tokens in and out, euros per run.
- Number of model calls and tool calls.
- Wi-Fi time and battery voltage before and after.
- Lowest free memory (`gc.mem_free()`).
- Valid result, fallback, or step limit hit.
- Accuracy, on three levels:
  1. Steps: did each guess follow the clues, and how much did it teach?
  2. Result: solved, and in how many guesses.
  3. AI judge: not needed for this task.

## Fair comparison

- Every design plays the same list of hidden codes, so no recording is needed.
- Same tools, same goal text, same model where the design allows, temperature 0.
- At least 50 games per design and version on a laptop (cheap and fast), then a smaller set on the real badge for battery and real-world speed. 20 games can't reliably separate 80% from 90%.
- Tracing before evals: build the telemetry right after design A, before the other designs.

## Telemetry and results

- Each run writes one JSON line on the badge and uploads it when Wi-Fi is available.
- Results go in `results/runs.jsonl`.
- A dashboard compares designs and game versions: cost against accuracy, and speed. Charts also go in the README.

## Building the apps (layer 2)

Compare how agents write the badge code, not only how they run on it:

- **Single agent**: writes it in one go (how the weather baseline was built).
- **Writer and challenger**: a second agent reviews the code without seeing the writer's reasoning; the writer fixes what it finds.
- **Spec first (spec-driven development)**: one agent writes a short spec and tests, another writes code to pass them.
- **Competing versions**: two agents build it separately; both are tested on the badge and the better one is kept.

Measure: problems on the first real run on the badge, review rounds, cost and time, bugs the challenger found that tests missed. Every build gets an entry in `docs/build-log/`.

## Planned repo layout (as the work grows)

```
shared/     agent loop, safeguards, telemetry
variants/   a_single/  b_plan_run/  c_compete/  d_challenger/  e_router/  f_small_model/
eval/       baselines, game runner
results/    runs.jsonl, charts
docs/       plan, references, build log, ADRs, threat model, calm/
```

## Architecture as code (CALM)

Describe the tufty-lab architecture (badge, agent loop, model endpoints, tools, telemetry, dashboard, trust boundaries) in FINOS CALM, so tools and coding agents can read and check it. First check the current CALM specification and tooling, then add the model under `docs/calm/` and keep it in step with the ADRs. This connects the project to the banking world, where FINOS is the industry's open-source foundation.

## Framing

The InfoQ Architecture and Design Trends Report 2026 puts harness engineering, continuous AI evaluation and AI gateways in Innovators, and production agentic architectures, MCP/A2A, spec-driven development, durable execution and small language models in Early Adopters (see docs/references.md). Present tufty-lab as a small test bed for harness engineering and continuous AI evaluation: the loop, safeguards, telemetry and evals are the harness, and the arena measures it.

## Deliverables

- README that opens with a demo GIF and one grid: designs × game versions, with accuracy and cost in each cell, then a short "what I'd choose and why".
- One ADR per design and one for the method. First ADR to write: why the agent loop runs on the badge rather than a server, and what that costs.
- A one-page threat model for the agent loop: API key, Wi-Fi, model output.
- Possible write-up: "Five agent architectures on a €40 badge".
