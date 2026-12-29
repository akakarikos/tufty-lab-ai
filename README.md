![Architecture landscape: data sources feed the Tufty 2350 badge, which runs the app and agent loop, calls Claude or a small local model, and sends runs to a measurement layer. Only the weather app, its rules and the laptop tests are built so far.](docs/images/architecture.svg)

# tufty-lab

**Which AI agent architecture works best, and does the answer depend on how measurable the task is?**

tufty-lab tests that question on a [Pimoroni Tufty 2350](https://shop.pimoroni.com/products/tufty-2350), a badge with a 320×240 screen, five front buttons and 520 KB of SRAM. The same tasks will run through several agent designs, with the same tools, inputs and measurements, and the results will be published here.

[Experiment plan](docs/plan.md) · [Decisions](docs/adr/) · [Build log](docs/build-log/) · [References](docs/references.md)

## Status

| Step | State |
|---|---|
| Weather app, rules only (Z) | Built, 4 logic tests passing on a laptop |
| First run on the real badge | Next, waiting for the kit |
| Challenger review of the baseline | Planned |
| Telemetry, record and replay | Planned |
| Agent designs A to F | Planned |

There are no agent results yet. This page will show accuracy and cost for each design and task once there are.

## The designs

| | Design | What it tests |
|---|---|---|
| Z | Rules only, no AI | The floor every agent has to beat |
| A | Single agent calling tools step by step | The agent baseline |
| B | Plan all tool calls, then run them | Whether fewer model calls keep the quality |
| C | Competing agents, best answer picked | Which answers people prefer |
| D | Draft, challenge, revise | Whether a second opinion is worth its cost |
| E | Router: rules for clear cases, an agent for the rest | Cost and speed against accuracy |
| F | Small local model on the laptop | When a small model is good enough |

## The tasks

| Task | What the badge does | How it's scored |
|---|---|---|
| Weather brief | Shows the forecast and one line of advice | Mostly opinion: code checks, an AI judge and button votes |
| Card transaction triage | Approves, reviews or blocks synthetic transactions | Exact: the fraud cases are known |
| Portfolio explainer | Explains why two funds moved today | Mixed: numbers checked in code, the explanation by a judge |

## Architecture choices

The separation of logic and hardware is in place. The other three are design decisions for the agent work ahead.

- **The agent loop will run on the badge.** The model only decides the next step. The badge holds the goal, runs the tools and enforces the limits.
- **Logic stays separate from hardware.** Pure functions run under pytest on a laptop, and agent designs can replace them without touching the badge code. See [ADR 001](docs/adr/001-logic-separate-from-hardware.md).
- **Safeguards sit outside the agents.** Every design gets the same round limit, tool list and rules-only fallback.
- **Every design gets identical inputs.** Recorded tool results are replayed, so differences come from the design and not from the day's weather.

## Try it

Run the logic tests on a laptop:

```
pip install pytest
pytest tests
```

Install the weather app on a badge (not yet tried on real hardware):

1. Connect the badge with USB-C and double-tap RESET. A drive named TUFTY appears.
2. Put your Wi-Fi name and password in `secrets.py` on the drive.
3. Copy `badge/apps/weather` into `/apps` on the drive and add a 24×24 `icon.png`, which isn't in the repo yet.
4. Eject the drive and reset the badge, then pick the app from the menu.
