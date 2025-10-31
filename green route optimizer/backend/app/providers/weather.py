from typing import Dict, Any
import httpx
from ..models import Coordinate

OPEN_METEO_BASE = "https://api.open-meteo.com/v1/forecast"


async def fetch_current_weather(point: Coordinate) -> Dict[str, Any]:
    """
    Fetch lightweight current weather from Open-Meteo (no API key required).
    Returns selected current variables.
    """
    params = {
        "latitude": point.lat,
        "longitude": point.lon,
        "current": ",".join([
            "temperature_2m",
            "wind_speed_10m",
            "precipitation",
            "cloud_cover",
        ]),
        "timezone": "auto",
    }
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(OPEN_METEO_BASE, params=params)
        r.raise_for_status()
        data = r.json()
        # Return only the current object for compactness
        return data.get("current", {})
