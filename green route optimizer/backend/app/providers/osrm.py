from typing import Dict, Any
import httpx
import logging
from ..models import Coordinate

logger = logging.getLogger(__name__)

OSRM_BASE = "https://router.project-osrm.org"  # Public demo server


async def fetch_routes(start: Coordinate, end: Coordinate, profile: str = "driving") -> Dict[str, Any]:
    """
    Calls OSRM public demo for route alternatives with geojson geometry.
    profile: driving, cycling, walking (mapped to car/bike/foot profiles as available on demo)
    """
    # Map friendly modes to OSRM profiles
    # Note: OSRM demo server supports: car, bike, foot
    profile_map = {
        "driving": "car",
        "car": "car",
        "cycling": "bike",
        "bicycle": "bike",
        "walking": "foot",
        "foot": "foot",
    }
    osrm_profile = profile_map.get(profile.lower(), "car")

    coords = f"{start.lon},{start.lat};{end.lon},{end.lat}"
    url = (
        f"{OSRM_BASE}/route/v1/{osrm_profile}/{coords}"
        "?alternatives=true&overview=full&geometries=geojson&steps=false"
    )

    async with httpx.AsyncClient(timeout=20) as client:
        logger.info(f"OSRM request: {url}")
        r = await client.get(url)
        r.raise_for_status()
        data = r.json()
        logger.info(f"OSRM response code: {data.get('code')}")
        
        # OSRM returns code: 'Ok', 'NoRoute', 'NoSegment', 'ProfileNotFound', etc.
        osrm_code = data.get("code", "Unknown")
        
        if osrm_code != "Ok":
            # Enhance error message for common OSRM errors
            error_messages = {
                "NoRoute": "No route found between these locations for the selected mode",
                "NoSegment": "Could not find a route segment - locations may be too far from roads",
                "ProfileNotFound": "Travel mode not supported by routing service",
                "InvalidOptions": "Invalid routing options provided",
                "InvalidQuery": "Invalid coordinates or query parameters",
            }
            data["enhanced_message"] = error_messages.get(osrm_code, f"OSRM error: {osrm_code}")
        
        # Attach simple request metadata for debugging
        data["_meta"] = {
            "url": url, 
            "status": r.status_code,
            "profile_used": osrm_profile,
            "osrm_code": osrm_code
        }
        return data
