# Tufty 2350 weather app (BadgeOS). Goes in /apps/weather/ on the badge with forecast.py and icon.png.
# screen, color, font, badge, wifi, fetch and BUTTON_A are used as in the Badgeware docs' examples.
# If one of them gives a NameError, import it as the API reference at badgewa.re/docs shows.

import sys
sys.path.append("/apps/weather")     # lets us import forecast.py from this folder
import time
from forecast import forecast_url, summarize, advice

REFRESH_MS = 30 * 60 * 1000          # fetch a new forecast every 30 minutes

state = "connecting"                 # connecting -> fetching -> showing
request = None
brief = None
error = None
last_fetch = 0


def draw():
    screen.pen = color.navy
    screen.clear()
    screen.pen = color.orange
    if brief is None:
        screen.text(error or ("Connecting to Wi-Fi..." if state == "connecting" else "Getting forecast..."), 16, 110)
        return
    screen.text("Athens", 16, 16)
    screen.text("{} C  {}".format(brief["temp"], brief["sky"]), 16, 60)
    screen.text("High {}  Low {}".format(brief["high"], brief["low"]), 16, 100)
    screen.text(advice(brief), 16, 150)
    screen.text(error or "A: refresh", 16, 210)


while True:
    if state == "connecting":
        if wifi.connect():           # non-blocking; True once online
            state = "fetching"

    elif state == "fetching":
        if request is None:
            request = fetch.url(forecast_url())
        elif request:                # pumps the download; True when it has finished
            try:
                brief = summarize(request.json())
                error = None
            except Exception:
                error = "Forecast failed, A to retry"   # keep showing the last good forecast
            request = None
            state = "showing"
            last_fetch = time.ticks_ms()

    elif state == "showing":
        if badge.pressed(BUTTON_A) or time.ticks_diff(time.ticks_ms(), last_fetch) > REFRESH_MS:
            state = "fetching"

    draw()
    badge.update()
