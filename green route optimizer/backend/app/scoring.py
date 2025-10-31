from typing import Dict, Any

# Simple heuristic scoring to make a "unique" green score baseline.
# Range: 0 (worst) to 100 (best)
# Factors:
# - Route duration and distance (shorter is better)
# - Weather precipitation (less rain is better for cycling/walking comfort)
# - Wind speed (lower is slightly better)
# - Air pollution (lower PM2.5/PM10 is better)
# Each factor is normalized/clipped and combined with weights.


def _norm(value: float, low: float, high: float, invert: bool = False) -> float:
    if high == low:
        return 1.0
    v = (value - low) / (high - low)
    v = max(0.0, min(1.0, v))
    return 1.0 - v if invert else v


def compute_green_score(route: Dict[str, Any], weather: Dict[str, Any], pollution: Dict[str, Any]) -> Dict[str, Any]:
    distance = float(route.get("distance", 0.0))  # meters
    duration = float(route.get("duration", 0.0))  # seconds

    # Distance: 0-30 km typical urban; normalize 0-30km (invert: shorter is better)
    dist_km = distance / 1000.0
    dist_score = _norm(dist_km, low=0.0, high=30.0, invert=True)

    # Duration: 0-60 min; normalize 0-60 min (shorter is better)
    dur_min = duration / 60.0
    dur_score = _norm(dur_min, low=0.0, high=60.0, invert=True)

    # Weather
    precip = float(weather.get("precipitation", 0.0) or 0.0)  # mm
    wind = float(weather.get("wind_speed_10m", 0.0) or 0.0)   # m/s

    # Precip: 0-5 mm/h range, less is better
    precip_score = _norm(precip, low=0.0, high=5.0, invert=True)
    # Wind: 0-15 m/s range, less is slightly better
    wind_score = _norm(wind, low=0.0, high=15.0, invert=True)

    # Pollution
    pm25 = pollution.get("pm25")
    pm10 = pollution.get("pm10")

    # WHO guideline bands simplified: PM2.5 0-25 ug/m3, PM10 0-45 ug/m3
    pm25_score = _norm(float(pm25), low=0.0, high=25.0, invert=True) if pm25 is not None else 0.6
    pm10_score = _norm(float(pm10), low=0.0, high=45.0, invert=True) if pm10 is not None else 0.6

    # Weights (sum to 1)
    w_dist = 0.20
    w_dur = 0.20
    w_precip = 0.15
    w_wind = 0.10
    w_pm25 = 0.20
    w_pm10 = 0.15

    composite = (
        w_dist * dist_score
        + w_dur * dur_score
        + w_precip * precip_score
        + w_wind * wind_score
        + w_pm25 * pm25_score
        + w_pm10 * pm10_score
    )

    score = round(composite * 100.0, 1)

    return {
        "score": score,
        "breakdown": {
            "distance_km": round(dist_km, 2),
            "duration_min": round(dur_min, 1),
            "dist_score": round(dist_score, 3),
            "dur_score": round(dur_score, 3),
            "precip_mm": round(precip, 2),
            "wind_ms": round(wind, 2),
            "precip_score": round(precip_score, 3),
            "wind_score": round(wind_score, 3),
            "pm25": pm25,
            "pm10": pm10,
            "pm25_score": round(pm25_score, 3),
            "pm10_score": round(pm10_score, 3),
        },
    }
