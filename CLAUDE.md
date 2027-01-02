# tufty-lab

Experiments with AI agents on a Pimoroni Tufty 2350 badge, published on GitHub to show agent-architecture work. Write for software and AI architects: architecture decisions, measured trade-offs and honest results matter more than polish.

## The hardware

- Tufty 2350 (Badgeware) with the STEM kit: RP2350 (2 × Cortex-M33, 250 MHz), 520 KB SRAM, 8 MB PSRAM, 16 MB flash.
- 2.8" 320×240 colour screen, five front buttons (A, B, C, UP, DOWN) plus HOME, four-zone case LEDs, light sensor, PCF85063A real-time clock that can wake it from sleep, 1000 mAh battery.
- Wi-Fi and Bluetooth through the RM2 module (CYW43439).
- STEM kit: Qw/ST Pad (a small I2C game controller) and a Multi-Sensor Stick (environment, light and motion), on the Qw/ST (Qwiic/STEMMA QT) port.
- Software: BadgeOS with MicroPython. Docs: https://badgewa.re/docs. Firmware and examples: https://github.com/pimoroni/tufty2350.

## BadgeOS facts (from the docs, not yet tried on the real badge)

- An app is a folder in `/apps` with `__init__.py` and a 24×24 `icon.png`. The folder name becomes the menu name.
- Every app is a loop that draws a frame and then calls `badge.update()`. The shipped apps use `run(update)` instead, which does the loop and shows uncaught errors (firmware source).
- The screen starts at 160×120. Call `badge.mode(HIRES | VSYNC)` for 320×240 (firmware source).
- `/apps` on the USB drive is `/system/apps` in code (firmware source). `icon.png` is optional.
- When the docs are unclear, read the shipped apps and `modules/common/badgeware/` in the firmware repo.
- Drawing: `screen.pen = color.navy`, `screen.clear()`, `screen.text("...", x, y)`, `screen.circle(x, y, r)`, `screen.font = font.smart`.
- Buttons: `badge.pressed(BUTTON_A)`, `badge.held()`, `badge.released()`, `badge.changed()`. They reflect the state at the last `badge.update()`.
- Wi-Fi: credentials go in `secrets.py` on the badge drive (`WIFI_SSID`, `WIFI_PASSWORD`). `wifi.connect()` is non-blocking and returns True once online.
- HTTP: `fetch.url(url)` downloads without blocking the loop. Check `if fetch:` or `fetch.done` to pump it, then `fetch.json()`. The docs show this in two slightly different forms, so confirm on the badge.
- Install: connect USB-C, double-tap RESET, a drive named TUFTY appears, run `python badge/build.py`, copy the app from `dist/apps` into `/apps`, eject.

Mark anything else about the badge API as unverified until it has run on the badge.

## Layout

```
tufty_lab/domain/          game rules and the player without AI; runs on the badge too
tufty_lab/agents/          designs, prompts (briefs.py), tools, seat; builds requests, never sends them
tufty_lab/evaluation/      one game under limits (match.py), run loop (experiment.py), scores, reports
tufty_lab/infrastructure/  Anthropic API, game log, word lists
eval/                      thin commands that put the layers together
badge/apps/<app>/          BadgeOS apps: screen and buttons only
badge/build.py             makes dist/apps/, the folders to copy onto the badge
tests/                     pytest; fake_badge.py runs a whole app, scripted_model.py replaces the API
docs/plan.md               the experiment design: tasks, agent designs, metrics, build order
docs/references.md         outside sources and what we take from them
docs/build-log/            one entry per build: how it was made, what broke, open issues
docs/adr/                  architecture decision records
```

Imports point one way: infrastructure -> evaluation -> agents -> domain (ADR 004). `tests/test_architecture.py` enforces it. Don't widen its lists to make a test pass; move the code instead. `domain/` and `agents/` must also run under MicroPython.

## How we work

- Keep logic separate from hardware. Pure functions go in their own module with no badge imports, so they run under pytest on a laptop. The badge file only does Wi-Fi, buttons, drawing and the loop.
- Never block the main loop. Use a small state machine and non-blocking calls.
- Keep the last good result when something fails, and show a short error.
- Settings (location, thresholds, refresh times) are constants at the top of a module.
- Secrets never go in git: `secrets.py` and any API keys are in `.gitignore`. An AI API key used on the badge is a separate key with a low spending limit.
- Every build gets a `docs/build-log/` entry: which build approach was used (see docs/plan.md), what the tests caught, what failed on the real badge, and the open issues.
- Run `pytest tests` before every commit.

## Status

- Done: weather app baseline (rules only, no AI), see `docs/build-log/001-weather-baseline.md`. Logic tests pass. Not yet run on the badge, because the kit hasn't arrived.
- Done: Code breaker, the main task (ADR 002), playable by a person or the rules player, see `docs/build-log/002-codebreaker.md`. Not yet run on the badge. Every AI design is a generator that gets a `seat`.
- Done: designs A, A+, B, D and the checking tool in `tufty_lab/agents/designs.py`, run by `eval/run.py`, compared by `eval/report.py`, see `docs/build-log/003-first-ai-designs.md`. Tested with scripted replies only.
- Done: pilot, 5 games per design, see `docs/build-log/004-pilot.md`. The basic game is nearly too easy; Haiku 5.5 makes mistakes the designs can fix, Opus 5.6 doesn't.
- Done: first release on Haiku 5.5, 50 games per design including A-gate, see `docs/build-log/005-first-release-run.md`.
- Main finding: check every step in code; an offered tool went unused, more thinking didn't help, and no design clearly shortened the games. Data in `results/runs.jsonl`, extra analysis with `eval/details.py`.
- Done: a word game as a second test (ADR 003, `tufty_lab/domain/wordgame.py`, `--game words`), see `docs/build-log/006-word-game.md`. Predictions are written, no AI has played it yet.
- Done: reorganised into layers (ADR 004), see `docs/build-log/007-layers.md`.
- Next: the user runs the word game, compare both games with `eval/compare.py`, then a short article on both, then a harder game version. The user runs paid games on their Mac, because cloud sessions can't hold the API key. Always pass a spending limit, and raise `LOG_VERSION` in `tufty_lab/evaluation/match.py` when prompts or limits change. When the kit arrives: run both apps on it, fix what breaks (the weather app needs `badge.mode(HIRES)`), take the demo photo or GIF. Then a challenger review (build-approach experiment).
- Later: design F (small local model on the laptop), and a FINOS CALM model of the architecture in `docs/calm/`. See docs/plan.md.
- Framing: present the project as a small test bed for harness engineering and continuous AI evaluation (InfoQ trends 2026, see docs/references.md).
