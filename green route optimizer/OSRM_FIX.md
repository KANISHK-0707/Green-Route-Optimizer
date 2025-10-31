# OSRM Error Fix - "find level" Issue

## Problem
The application was experiencing OSRM routing errors with message "find level". This was caused by:

1. **Incorrect Profile Names**: The code was using `"driving"`, `"cycling"`, `"walking"` but OSRM's public demo server expects `"car"`, `"bike"`, `"foot"`
2. **Poor Error Handling**: OSRM error codes like `NoRoute`, `NoSegment`, `ProfileNotFound` weren't being properly captured and displayed to users
3. **No Debugging Info**: No logging to help diagnose routing issues

## Changes Made

### 1. Fixed Profile Mapping (`backend/app/providers/osrm.py`)
**Before:**
```python
profile_map = {
    "driving": "driving",  # ❌ Wrong
    "cycling": "cycling",  # ❌ Wrong
    "walking": "walking",  # ❌ Wrong
}
```

**After:**
```python
profile_map = {
    "driving": "car",      # ✅ Correct
    "cycling": "bike",     # ✅ Correct
    "walking": "foot",     # ✅ Correct
}
```

### 2. Enhanced Error Handling
Added detection and user-friendly messages for OSRM error codes:
- `NoRoute` → "No route found between these locations for the selected mode"
- `NoSegment` → "Could not find a route segment - locations may be too far from roads"
- `ProfileNotFound` → "Travel mode not supported by routing service"
- `InvalidOptions` → "Invalid routing options provided"
- `InvalidQuery` → "Invalid coordinates or query parameters"

### 3. Added Logging
- Logs OSRM request URLs for debugging
- Logs OSRM response codes to track success/failure
- Helps identify issues with the routing service

### 4. Better Metadata
Enhanced `_meta` object with:
- Profile used in the request
- OSRM response code
- Full request URL for debugging

## Testing

### 1. Restart Backend Server
If your backend is running, restart it to apply changes:

```powershell
# Stop the current server (Ctrl+C)
# Then restart:
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 --app-dir backend
```

### 2. Test via Browser
1. Open `frontend/index.html`
2. Select cities (e.g., Delhi → Gurugram)
3. Try different modes: 🚗 Driving, 🚴 Cycling, 🚶 Walking
4. Check that routes appear correctly

### 3. Test via API
```powershell
# Test the example endpoint
curl http://127.0.0.1:8000/route/example

# Test with custom coordinates (Delhi to Gurugram)
curl -X POST http://127.0.0.1:8000/route -H "Content-Type: application/json" -d '{
  "start": {"lat": 28.6139, "lon": 77.2090},
  "end": {"lat": 28.4595, "lon": 77.0266},
  "mode": "driving"
}'
```

### 4. Check Logs
Watch the terminal running the backend for OSRM request/response logs:
```
INFO:     app.providers.osrm:OSRM request: https://router.project-osrm.org/route/v1/car/...
INFO:     app.providers.osrm:OSRM response code: Ok
```

## Common Error Messages (After Fix)

| OSRM Code | User-Friendly Message |
|-----------|----------------------|
| `NoRoute` | No route found between these locations for the selected mode |
| `NoSegment` | Could not find a route segment - locations may be too far from roads |
| `ProfileNotFound` | Travel mode not supported by routing service |

## Additional Notes

- The OSRM public demo server (`router.project-osrm.org`) can be rate-limited or temporarily unavailable
- If you continue to have issues, consider:
  - Checking if the OSRM demo server is accessible: https://router.project-osrm.org/
  - Using a different OSRM server or hosting your own
  - Switching to a commercial routing API (Mapbox, Google Maps, etc.)

## Files Modified
- `backend/app/providers/osrm.py` - Fixed profiles, added error handling and logging
- `backend/app/main.py` - Enhanced error message display
