# 001: Weather app baseline (rules only)

- **Date:** 25 December 2026
- **Build approach:** single agent, one pass (Claude in a chat). No challenger review.
- **Result:** `badge/apps/weather/`, 4 logic tests passing on a laptop. Not yet run on the badge.

## How it was built

1. Read the Badgeware docs for the app layout, drawing, buttons and Wi-Fi. The full API reference wasn't checked.
2. Wrote the forecast logic, the badge app and 4 tests.
3. Ran the tests. They failed: the logic file was named `weather.py` inside a folder also called `weather`, so the app imported itself. The same bug would have happened on the badge. Renamed it to `forecast.py`; tests pass.

## Patterns used

- Logic separate from hardware: `forecast.py` is pure functions, `__init__.py` does Wi-Fi, buttons and drawing.
- State machine (connecting, fetching, showing) so the loop never blocks.
- Keep the last good forecast when a refresh fails.
- Settings as constants at the top (location, rain threshold, refresh time).
- Cut the data down to six values straight away.

## What the tests caught

- The module name clash above.

## Open issues (a challenger would likely raise these)

- No timeout if Wi-Fi never connects: the screen stays on "Connecting...".
- Text positions are guesses; font sizes not yet seen on the badge.
- The `sys.path.append("/apps/weather")` workaround is unconfirmed on BadgeOS.
- The `fetch` usage (`if request:` to pump the download) follows one of two forms in the docs; confirm on the badge.
- `screen`, `badge`, `wifi`, `fetch`, `color`, `font`, `BUTTON_A` are assumed to be available without imports, as in the docs' examples.
- No icon yet. The firmware source shows it's optional: the menu has a default one.
- Found on 29 December in the firmware source: the screen starts at 160×120 and the app never calls `badge.mode(HIRES)`, so most of its text would be off screen. Not fixed yet.

## On the real badge

To fill in when the kit arrives: what broke, what was changed, photos or GIF.
