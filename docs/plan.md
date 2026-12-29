# Experiment plan

One question: **which agent architecture works best, and does the answer depend on how measurable the task is?** The same tasks run through several agent designs on the same badge, measured the same way, and the results are published as a comparison.

There are two layers:

1. **Agents that run on the badge**: different designs for the same task (below).
2. **Agents that write the badge code**: different ways of building the apps (further below).

## Tasks

| Task | What the badge does | How it's scored |
|---|---|---|
| Weather brief | Forecast plus one line of advice | Mostly opinion: a few checks in code (numbers match the forecast, umbrella only above the threshold, text fits), an AI judge for usefulness, A/B button votes |
| Card transaction triage | Synthetic card transactions; decide approve, review or block, with a reason | Exact: we generate the data, so we know which are fraud. Precision, recall, wrongly blocked customers, cost per decision |
| Portfolio explainer | Why VUAA and IMAE moved today | Mixed: numbers checked in code, the explanation by a judge |

Build order: weather first (simplest, so it builds the shared loop, safeguards, telemetry, replay and dashboard), then triage (the main result), then portfolio.

Triage keeps plain rules in code (amount limits, blocked countries) before any AI call. The portfolio explainer needs only public prices and the number of units held, never broker credentials.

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

Tools: `get_forecast(city)`, `read_sensors()`, `get_prices(tickers)`, `get_time()`, `draw_screen(title, lines, icon, colour)`, `set_leds(pattern)`, `ask_user(question, options)`.

Safeguards, shared by every design (in `shared/`, not inside designs):
- At most 6 rounds per session.
- Only the listed tools run; `draw_screen` accepts known layouts only.
- A separate API key with a monthly spending limit, in `secrets.py`, never in git.
- With no Wi-Fi or no reply, fall back to the rules-only screen.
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
  1. Steps: did the agent call the right tools in a sensible order?
  2. Checks in code: values on screen match the tool results, fits the screen, allowed icons only.
  3. AI judge, only for what code can't check (usefulness, tone).
- Preference: A/B votes and an optional 1–3 rating.

Rule: judges find problems, code checks prevent them. Every problem a judge finds becomes a new check in code, logged in the build log.

## Fair comparison

- Record and replay: save the tool results from real runs, and run every design on exactly the same inputs.
- Same tools, same goal text, same model where the design allows, temperature 0.
- At least 20 runs per design and task on a laptop with a simulated badge (cheap and fast), then a smaller set on the real badge for battery and real-world speed.
- Tracing before evals: build the telemetry right after design A, before the other designs.

## Telemetry and results

- Each run writes one JSON line on the badge and uploads it when Wi-Fi is available.
- Results go in `results/runs.jsonl`.
- A dashboard compares designs and tasks: cost against accuracy, speed, preference wins. Charts also go in the README.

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
tasks/      weather/  triage/  portfolio/     tools, test data and checks for each task
variants/   a_single/  b_plan_run/  c_compete/  d_challenger/  e_router/  f_small_model/
eval/       replay files, simulated badge, accuracy checker
results/    runs.jsonl, charts
docs/       plan, references, build log, ADRs, threat model, calm/
```

## Architecture as code (CALM)

Describe the tufty-lab architecture (badge, agent loop, model endpoints, tools, telemetry, dashboard, trust boundaries) in FINOS CALM, so tools and coding agents can read and check it. First check the current CALM specification and tooling, then add the model under `docs/calm/` and keep it in step with the ADRs. This connects the project to the banking world, where FINOS is the industry's open-source foundation.

## Framing

The InfoQ Architecture and Design Trends Report 2026 puts harness engineering, continuous AI evaluation and AI gateways in Innovators, and production agentic architectures, MCP/A2A, spec-driven development, durable execution and small language models in Early Adopters (see docs/references.md). Present tufty-lab as a small test bed for harness engineering and continuous AI evaluation: the loop, safeguards, telemetry and evals are the harness, and the arena measures it.

## Deliverables

- README that opens with a demo GIF and one grid: designs × tasks, with accuracy and cost in each cell, then a short "what I'd choose and why".
- One ADR per design and one for the method. First ADR to write: why the agent loop runs on the badge rather than a server, and what that costs.
- A one-page threat model for anything that touches money (triage, portfolio).
- Possible write-up: "Five agent architectures on a €40 badge".
