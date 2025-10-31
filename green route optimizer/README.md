# Green Route Optimizer

A minimal, unique base project that computes and visualizes greener routes by blending:
- OSRM routing (alternatives + geometries)
- Open-Meteo current weather
- OpenAQ air quality (PM2.5, PM10)

Scores routes 0–100 using distance, duration, precipitation, wind and pollution.

## Project Structure

- `backend/`
  - `app/main.py` FastAPI app with `/health` and `/route`
  - `app/providers/osrm.py` Route provider (OSRM public demo)
  - `app/providers/weather.py` Weather provider (Open-Meteo)
  - `app/providers/pollution.py` Pollution provider (OpenAQ)
  - `app/scoring.py` Green score heuristic
  - `requirements.txt` Python dependencies
- `frontend/`
  - `index.html` Leaflet map UI
  - `main.js` Calls backend and renders best route

## Prerequisites
- Python 3.10+
- Windows PowerShell (these commands assume Windows)

## Setup (Backend)

1) Create a virtual environment and activate it:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) Install dependencies:

```powershell
pip install -r backend\requirements.txt
```

3) Run the API server:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 --app-dir backend
```

Check health:

```powershell
curl http://127.0.0.1:8000/health
```

## Run Frontend

Open `frontend/index.html` in your browser (double-click). The page assumes the backend is running on `http://127.0.0.1:8000`.

If you host the frontend differently or change ports, update `frontend/main.js` variable `backendBase` accordingly.

## Notes & Limits
- OSRM public demo is rate-limited and sometimes down; for production, host your own OSRM or use a commercial routing API.
- OpenAQ coverage varies by city; if PM values are unavailable, the score uses defaults and still works.
- Open-Meteo is free and fast; requests are lightweight.

## Make it more unique
- Add bike-lane/greenway preference using OSM tags (requires custom routing or additional data).
- Weight score differently per mode (e.g., walking more sensitive to PM and rain).
- Consider time-of-day congestion or NO2.
- Add waypoint support and compare multiple alternatives visually.
