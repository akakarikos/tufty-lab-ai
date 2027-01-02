"""Make the folders to copy onto the badge: python badge/build.py

BadgeOS wants each app complete in its own folder, so the shared game code is copied in here
instead of being kept twice in the repo. The result is in dist/apps/.
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).parent.parent

# Files from tufty_lab/ that each app needs. Only inner layers belong on the badge.
SHARED = {"codebreaker": ("__init__.py", "domain/__init__.py", "domain/codebreaker.py", "domain/rules_player.py")}


def build(target):
    for source in sorted((ROOT / "badge" / "apps").iterdir()):
        app = target / source.name
        if app.exists():
            shutil.rmtree(app)               # leave nothing behind from an older build
        shutil.copytree(source, app, ignore=shutil.ignore_patterns("__pycache__", "secrets.py"))
        for name in SHARED.get(source.name, ()):
            (app / "tufty_lab" / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / "tufty_lab" / name, app / "tufty_lab" / name)


if __name__ == "__main__":
    build(ROOT / "dist" / "apps")
    print("Built dist/apps. Copy the folders in it to /apps on the badge.")
