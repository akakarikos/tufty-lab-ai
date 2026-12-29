# Run on your laptop: pip install pytest, then: pytest tests
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "badge", "apps", "weather"))
from forecast import summarize, advice, sky

SAMPLE = {
    "current": {"time": "2026-12-25T07:00", "temperature_2m": 11.4, "weather_code": 3},
    "hourly": {
        "time": ["2026-12-25T06:00", "2026-12-25T07:00", "2026-12-25T15:00", "2026-12-25T18:00"],
        "precipitation_probability": [90, 10, 70, 40],
    },
    "daily": {"temperature_2m_max": [15.6], "temperature_2m_min": [8.2]},
}


def test_summary_uses_only_hours_from_now():
    s = summarize(SAMPLE)
    assert s == {"temp": 11, "sky": "Cloudy", "high": 16, "low": 8, "rain_peak": 70, "rain_hour": "15"}


def test_umbrella_advice_above_threshold():
    assert advice(summarize(SAMPLE)) == "Umbrella: 70% rain at 15:00"


def test_no_rain():
    s = dict(summarize(SAMPLE), rain_peak=20)
    assert advice(s) == "No rain expected"


def test_sky_codes():
    assert sky(0) == "Clear" and sky(61) == "Rain" and sky(95) == "Storm"
