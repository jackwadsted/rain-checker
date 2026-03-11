"""
check_weather.py

Fetches hourly rain probability from Open-Meteo for a given location
and sends a push notification via ntfy.sh if rain is likely within
a configurable lookahead window.
"""

import os
import sys
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
import requests


# ---------------------------------------------------------------------------
# Configuration (all from environment variables)
# ---------------------------------------------------------------------------
load_dotenv()
NTFY_TOPIC = os.environ.get("NTFY_TOPIC")
NTFY_SERVER = os.environ.get("NTFY_SERVER", "https://ntfy.sh")
LATITUDE = os.environ.get("LATITUDE")
LONGITUDE = os.environ.get("LONGITUDE")
RAIN_THRESHOLD = int(os.environ.get("RAIN_THRESHOLD", "30"))
LOOKAHEAD_HOURS = int(os.environ.get("LOOKAHEAD_HOURS", "3"))


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_config() -> None:
    missing = [v for v in ("NTFY_TOPIC", "LATITUDE", "LONGITUDE") if not os.environ.get(v)]
    if missing:
        print(f"ERROR: Missing required environment variables: {', '.join(missing)}")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Weather
# ---------------------------------------------------------------------------

def fetch_forecast(lat: str, lon: str) -> dict:
    """Fetch hourly rain probability forecast from Open-Meteo."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "precipitation_probability,precipitation",
        "forecast_days": 1,
        "timezone": "auto",
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def find_rain_in_window(forecast: dict, lookahead_hours: int, threshold: int) -> list[dict]:
    """
    Return a list of hours within the lookahead window where rain probability
    exceeds the threshold.

    Each item: {"time": datetime, "probability": int, "precipitation_mm": float}
    """
    now = datetime.now(timezone.utc)
    cutoff = now + timedelta(hours=lookahead_hours)

    times = forecast["hourly"]["time"]
    probabilities = forecast["hourly"]["precipitation_probability"]
    precipitation = forecast["hourly"]["precipitation"]

    # Open-Meteo returns times in the location's local timezone (timezone=auto)
    # Parse them as naive datetimes then attach UTC offset from the response
    utc_offset_seconds = forecast.get("utc_offset_seconds", 0)
    local_offset = timezone(timedelta(seconds=utc_offset_seconds))

    rainy_hours = []
    for time_str, prob, precip in zip(times, probabilities, precipitation):
        hour_local = datetime.fromisoformat(time_str).replace(tzinfo=local_offset)
        hour_utc = hour_local.astimezone(timezone.utc)

        if now <= hour_utc <= cutoff and prob is not None and prob >= threshold:
            rainy_hours.append({
                "time": hour_local,
                "probability": prob,
                "precipitation_mm": precip or 0.0,
            })

    return rainy_hours


# ---------------------------------------------------------------------------
# Window state
# ---------------------------------------------------------------------------

def is_window_open() -> bool:
    """
    Returns True if the loft window is currently open.

    Currently a stub — always returns True.
    TODO: Replace with a real sensor check (e.g. GPIO on a Raspberry Pi,
    or a REST call to a home automation system) once hardware is in place.
    """
    return True


# ---------------------------------------------------------------------------
# Notification
# ---------------------------------------------------------------------------

def format_message(rainy_hours: list[dict]) -> tuple[str, str]:
    """Return (title, message) for the ntfy notification."""
    first = rainy_hours[0]
    time_str = first["time"].strftime("%H:%M")  # e.g. "2pm"
    prob = first["probability"]

    title = "Rain forecast! Close the loft windows"
    lines = [f"Rain likely from {time_str} ({prob}% chance).", ""]

    for hour in rainy_hours:
        t = hour["time"].strftime("%H:%M")
        lines.append(f"  {t}: {hour['probability']}% · {hour['precipitation_mm']:.1f}mm")

    return title, "\n".join(lines)


def send_notification(title: str, message: str) -> None:
    """POST a notification to ntfy.sh."""
    url = f"{NTFY_SERVER}/{NTFY_TOPIC}"
    response = requests.post(
        url,
        headers={
            "Title": title,
            "Priority": "default",
            "Tags": "cloud_with_rain",
        },
        data=message.encode("utf-8"),
        timeout=10,
    )
    response.raise_for_status()
    print(f"Notification sent: {title}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    validate_config()

    print(f"Checking forecast for {LATITUDE}, {LONGITUDE}")
    print(f"Threshold: {RAIN_THRESHOLD}% · Lookahead: {LOOKAHEAD_HOURS}h")

    forecast = fetch_forecast(LATITUDE, LONGITUDE)
    rainy_hours = find_rain_in_window(forecast, LOOKAHEAD_HOURS, RAIN_THRESHOLD)

    if not rainy_hours:
        print("No rain forecast above threshold. No notification sent.")
        return

    if not is_window_open():
        print("Window is already closed. No notification needed.")
        return

    title, message = format_message(rainy_hours)
    print(f"\n{title}\n{message}\n")
    send_notification(title, message)


if __name__ == "__main__":
    main()
