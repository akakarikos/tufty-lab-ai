# Weather logic for the Tufty weather app.
# No badge imports here, so the same file runs on the badge and on a laptop (for tests).

LAT, LON = 37.98, 23.73      # Athens
RAIN_THRESHOLD = 60          # % chance of rain that triggers the umbrella advice


def forecast_url(lat=LAT, lon=LON):
    """Open-Meteo request: current conditions, hourly rain chance, today's high and low."""
    return ("https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            "&current=temperature_2m,weather_code"
            "&hourly=precipitation_probability"
            "&daily=temperature_2m_max,temperature_2m_min"
            "&timezone=Europe%2FAthens&forecast_days=1")


def sky(code):
    """Turn a WMO weather code into a short word."""
    if code == 0:
        return "Clear"
    if code <= 3:
        return "Cloudy"
    if code in (45, 48):
        return "Fog"
    if code <= 57:
        return "Drizzle"
    if code <= 67:
        return "Rain"
    if code <= 77:
        return "Snow"
    if code <= 82:
        return "Showers"
    return "Storm"


def summarize(data):
    """Reduce Open-Meteo's answer to the few values the screen needs."""
    cur, day, hourly = data["current"], data["daily"], data["hourly"]
    now = cur["time"][:13]                       # e.g. "2026-12-25T07"
    upcoming = [(t[11:13], p) for t, p in zip(hourly["time"], hourly["precipitation_probability"])
                if t[:13] >= now and p is not None]
    rain_hour, rain_peak = max(upcoming, key=lambda x: x[1]) if upcoming else ("--", 0)
    return {
        "temp": round(cur["temperature_2m"]),
        "sky": sky(cur["weather_code"]),
        "high": round(day["temperature_2m_max"][0]),
        "low": round(day["temperature_2m_min"][0]),
        "rain_peak": rain_peak,
        "rain_hour": rain_hour,
    }


def advice(s):
    """Rule-based advice. Later the AI designs replace or reword this, and are compared to it."""
    if s["rain_peak"] >= RAIN_THRESHOLD:
        return "Umbrella: {}% rain at {}:00".format(s["rain_peak"], s["rain_hour"])
    if s["high"] >= 30:
        return "Hot day: carry water"
    if s["low"] <= 5:
        return "Cold morning: wear a jacket"
    return "No rain expected"
