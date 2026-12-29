# 002: Code breaker, the main task (rules only)

- **Date:** 29 December 2026
- **Build approach:** single agent, with the firmware source as reference and a scripted fake badge. No challenger review yet.
- **Result:** `badge/apps/codebreaker/`, playable by a person or by the rules player. Not yet run on the badge.

![Three screens drawn on a laptop: title, a game in progress, and a finished game played by the rules](../images/codebreaker-preview.png)

*Drawn on a laptop with the badge's own font file. Not a photo.*

## How it was built

1. Read the shipped apps and system code in https://github.com/pimoroni/tufty2350 instead of relying on the docs' examples.
2. Wrote the rules (`game.py`), the player interface (`players.py`) and the screen (`__init__.py`).
3. Ran the whole app on a laptop with scripted button presses (`tests/fake_badge.py`): win, loss, watching, back to the menu, everything inside 320×240.
4. Ran `game.py` and `players.py` under MicroPython 1.29 (WebAssembly build), the version the firmware uses. The modules and one game take about 89 KB there.

## Baselines

From `python eval/codebreaker_baselines.py`, over all 1,296 codes (the rules player uses chance, so it plays each code 5 times):

| Player | Games | Won in 8 | Average guesses | Worst |
|---|---|---|---|---|
| Rules (any code that fits) | 6480 | 100.0% | 4.64 | 7 |
| Minimax (Knuth) | 1296 | 100.0% | 4.48 | 5 |

Minimax matches Knuth's published result (4.476 on average, never more than 5), which is an independent check that the rules are right. The rules player's worst case depends on the random seed: another run gave 8.

## What the firmware source showed

- The screen starts at **160×120**. An app must call `badge.mode(HIRES)` to get 320×240. The weather app doesn't, so most of its text would be off screen.
- `/apps` on the USB drive is `/system/apps` in code. The launcher adds the app's folder to `sys.path` itself.
- The shipped apps use `run(update)` rather than their own `while True` loop. It also shows uncaught errors on screen.
- `icon.png` is optional: the menu has a default icon.

## Open issues

- Speed on the badge is unknown. Each guess checks up to 1,296 codes in one go, which may freeze the screen briefly. Measure it; if it shows, spread the work over several frames.
- Colours and text size need checking on the real screen.
- Games aren't saved yet. Telemetry comes next.

## On the real badge

To fill in: what broke, what was changed, photos or GIF.
