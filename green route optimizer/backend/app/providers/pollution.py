from typing import Dict, Any, Optional
import httpx
from ..models import Coordinate

OPENAQ_BASE = "https://api.openaq.org/v2/measurements"


async def _fetch_latest_param(point: Coordinate, parameter: str) -> Optional[float]:
    params = {
        "coordinates": f"{point.lat},{point.lon}",
        "radius": 10000,  # meters
        "parameter": parameter,
        "limit": 1,
        "order_by": "datetime",
        "sort": "desc",
    }
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(OPENAQ_BASE, params=params)
            r.raise_for_status()
            data = r.json()
            results = data.get("results", [])
            if results:
                return results[0].get("value")
            return None
    except (httpx.HTTPError, Exception):
        # OpenAQ v2 deprecated (410 Gone) or other errors - return None
        return None


async def fetch_pollution(point: Coordinate) -> Dict[str, Any]:
    """
    Fetch latest PM2.5 and PM10 near the point using OpenAQ (no API key required).
    Returns values in µg/m³ when available.
    """
    pm25 = await _fetch_latest_param(point, "pm25")
    pm10 = await _fetch_latest_param(point, "pm10")
    return {
        "pm25": pm25,
        "pm10": pm10,
    }
