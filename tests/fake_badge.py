"""A stand-in for the badge, so an app file can run on a laptop with scripted buttons.

It only covers the calls our apps use, copied from the firmware source. It proves the app's
flow works and stays on screen; it says nothing about speed or how things look.
"""
import builtins
import runpy
import sys
from types import SimpleNamespace

BUTTONS = ("BUTTON_A", "BUTTON_B", "BUTTON_C", "BUTTON_UP", "BUTTON_DOWN")
FRAME_MS = 20


class Circle:
    def __init__(self, x, y, r, line=None):
        self.x, self.y, self.r, self.line = x, y, r, line

    def stroke(self, width):
        return Circle(self.x, self.y, self.r, width)


class Screen:
    width, height = 160, 120         # until the app asks for HIRES, as on the badge
    pen = font = antialias = None

    def __init__(self):
        self.texts, self.circles = [], []

    def clear(self):
        self.texts, self.circles = [], []

    def measure_text(self, text):
        return len(text) * 8, 16     # roughly font.smart

    def text(self, text, x, y):
        self.texts.append((text, x, y))

    def shape(self, circle):
        self.circles.append((circle, self.pen))


class Badge:
    def __init__(self, screen):
        self.screen, self.ticks, self.down = screen, 0, None

    def mode(self, _mode):
        self.screen.width, self.screen.height = 320, 240

    def pressed(self, button):
        return button == self.down


def run_app(app_dir, script, screen=None):
    """Run the app. `script` is a generator function: it receives the screen and yields, per
    frame, a button name or None. The app stops when the script ends."""
    screen = screen or Screen()
    badge = Badge(screen)

    def run(update):
        for button in script(screen):
            badge.down = button
            badge.ticks += FRAME_MS
            update()

    fakes = dict(
        badge=badge, screen=screen, run=run, HIRES=1, VSYNC=2,
        image=SimpleNamespace(X4=4), font=SimpleNamespace(smart="smart"),
        color=SimpleNamespace(rgb=lambda *rgb: rgb), shape=SimpleNamespace(circle=Circle),
        **{name: name for name in BUTTONS})
    sys.path.insert(0, str(app_dir))
    for name, value in fakes.items():
        setattr(builtins, name, value)
    try:
        return runpy.run_path(str(app_dir / "__init__.py"))
    finally:
        for name in fakes:
            delattr(builtins, name)
        sys.path.remove(str(app_dir))
