from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import math
import asyncio
import httpx

from .providers.osrm import fetch_routes
from .providers.weather import fetch_current_weather
from .providers.pollution import fetch_pollution
from .scoring import compute_green_score
from .models import Coordinate

app = FastAPI(title="Green Route Optimizer", version="0.1.0")

# CORS (allow localhost frontends)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RouteRequest(BaseModel):
    start: Coordinate
    end: Coordinate
    mode: Optional[str] = "driving"  # driving, cycling, walking (OSRM supports these profiles on some deployments)


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/route")
async def route(req: RouteRequest) -> Dict[str, Any]:
    # 1) Fetch route alternatives from OSRM
    try:
        osrm_data = await fetch_routes(req.start, req.end, profile=req.mode)
    except httpx.HTTPError as e:
        return {
            "routes": [],
            "message": "Routing service error (OSRM): please retry or switch mode.",
            "error": str(e),
        }

    routes = osrm_data.get("routes", [])
    if not routes:
        # Use enhanced message if available, otherwise fall back to OSRM's message
        error_msg = osrm_data.get("enhanced_message") or osrm_data.get("message", "No routes found")
        return {
            "routes": [],
            "message": error_msg,
            "osrm_code": osrm_data.get("code"),
            "osrm_meta": osrm_data.get("_meta"),
        }

    # 2) Choose a few sample points along the geometry for environmental queries
    #    We'll use the midpoint of the route for weather/pollution as a lightweight heuristic
    def midpoint_of_coords(coords: List[List[float]]) -> Coordinate:
        # coords are [[lon, lat], ...]
        mid_idx = len(coords) // 2
        lon, lat = coords[mid_idx]
        return Coordinate(lat=lat, lon=lon)

    enriched_routes: List[Dict[str, Any]] = []

    # Gather tasks to parallelize external API calls per route
    async def enrich(route: Dict[str, Any]) -> Dict[str, Any]:
        geometry = route.get("geometry", {})
        coords = geometry.get("coordinates", [])
        if not coords:
            return {**route, "green_score": 0, "environment": {}}

        mid = midpoint_of_coords(coords)

        weather_task = asyncio.create_task(fetch_current_weather(mid))
        pollution_task = asyncio.create_task(fetch_pollution(mid))

        weather = await weather_task
        pollution = await pollution_task

        score_details = compute_green_score(
            route=route,
            weather=weather,
            pollution=pollution,
        )

        return {
            **route,
            "green_score": score_details["score"],
            "score_breakdown": score_details["breakdown"],
            "environment": {
                "midpoint": mid.dict(),
                "weather": weather,
                "pollution": pollution,
            },
        }

    enriched_routes = await asyncio.gather(*(enrich(r) for r in routes))

    # Sort routes by green score desc (higher is greener)
    enriched_routes.sort(key=lambda r: r.get("green_score", 0), reverse=True)

    return {
        "origin": req.start.dict(),
        "destination": req.end.dict(),
        "mode": req.mode,
        "routes": enriched_routes,
    }


@app.get("/route/example")
async def route_example() -> Dict[str, Any]:
    """Quick known-working test: Delhi (Rajpath) to Gurugram (center)."""
    req = RouteRequest(
        start=Coordinate(lat=28.6139, lon=77.2090),
        end=Coordinate(lat=28.4595, lon=77.0266),
        mode="driving",
    )
    return await route(req)
