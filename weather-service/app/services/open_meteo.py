import requests
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

OPEN_METEO_BASE = "https://api.open-meteo.com/v1"

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(min=1, max=4),
    retry=retry_if_exception_type(requests.RequestException)
)
def fetch_weather(lat: float, lon: float) -> dict:
    """Fetch current + forecast weather. Timeout 5s, retry 3x."""
    resp = requests.get(
        f"{OPEN_METEO_BASE}/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,weather_code",
            "timezone": "auto",
            "forecast_days": 5,
        },
        timeout=5,
    )
    resp.raise_for_status()
    return resp.json()

def geocode_location(query: str) -> list[dict]:
    """Search location by name."""
    resp = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": query, "count": 5, "language": "en", "format": "json"},
        timeout=5,
    )
    resp.raise_for_status()
    return resp.json().get("results", [])