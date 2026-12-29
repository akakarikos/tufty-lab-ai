# ADR 001: Keep app logic separate from badge hardware

- **Status:** accepted
- **Date:** 25 December 2026

## Context

Badge code can only be tried by copying it to the badge, which is slow and has no test runner. The agent arena also needs to run the same logic many times on a laptop with recorded inputs, and to swap the rules for different agent designs.

## Decision

Each app has a pure logic module (for example `forecast.py`) with no badge imports, and a thin badge module (`__init__.py`) that only handles Wi-Fi, buttons, drawing and the main loop. The logic is tested with pytest on a laptop.

## Consequences

- Fast tests, and the same code runs in the laptop simulator used for the experiments.
- Agent designs can replace the logic without touching the hardware code.
- The badge module has to import the logic module from its own folder; how BadgeOS finds it (`sys.path`) still needs confirming on the badge.
