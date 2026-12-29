# tufty-lab

Experiments with AI agents on a Pimoroni Tufty 2350 badge: the same tasks run through several agent architectures, measured the same way, with the results compared. The plan is in [docs/plan.md](docs/plan.md).

## Apps

- **Weather** (`badge/apps/weather`): Athens forecast from Open-Meteo with rule-based advice. The no-AI baseline that the agent designs are compared against.

## Install an app on the badge

1. Connect the badge with USB-C and double-tap RESET. A drive named TUFTY appears.
2. Put your Wi-Fi name and password in `secrets.py` on the drive.
3. Copy the app folder (for example `badge/apps/weather`) into `/apps` on the drive, with a 24×24 `icon.png`.
4. Eject the drive and reset the badge, then pick the app from the menu.

## Test on a laptop

```
pip install pytest
pytest tests
```
