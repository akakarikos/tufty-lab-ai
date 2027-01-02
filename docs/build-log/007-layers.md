# 007: Reorganise into layers

- **Date:** 2 January 2027
- **Build approach:** single agent, one pass. No challenger review.
- **Result:** the structure in [ADR 004](../adr/004-layers.md). Same commands, same behaviour, one new build step for the badge.

## How we know nothing changed

Captured before and after, then compared byte by byte:

- every request and result of a scripted game with each design, in both games
- the output of `report.py` and `details.py` on the published data, and of `codebreaker_baselines.py`

All were identical. The 415 published games still replay without a mismatch, and the run command still sees the published run as complete, so it won't pay for those games again. The prompts are the same, so `LOG_VERSION` stays at 1. The designs also still run under MicroPython 1.29 (WebAssembly build).

## What did change

- The run loop has tests for the first time: skipping logged games, stopping at the spending limit, outages and fatal errors.
- An unexpected error now cancels the games still waiting. Before, only three kinds of API error did, and any other error let the remaining games run on and spend money before it was shown.

## Open issues

- The built badge app hasn't run on a real badge. It should be tried first when the kit arrives.
