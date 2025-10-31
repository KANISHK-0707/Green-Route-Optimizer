const backendBase = "http://127.0.0.1:8000"; // adjust if needed

const map = L.map('map').setView([28.6, 77.2], 10);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  maxZoom: 19,
  attribution: '&copy; OpenStreetMap'
}).addTo(map);

// Preset coordinates for quick city selection
const cityCoords = {
  "Delhi": { lat: 28.6139, lon: 77.2090 },
  "Gurugram": { lat: 28.4595, lon: 77.0266 },
  "Mumbai": { lat: 19.0760, lon: 72.8777 },
  "Bengaluru": { lat: 12.9716, lon: 77.5946 },
  "Chennai": { lat: 13.0827, lon: 80.2707 },
  "Hyderabad": { lat: 17.3850, lon: 78.4867 },
  "Kolkata": { lat: 22.5726, lon: 88.3639 },
  "Pune": { lat: 18.5204, lon: 73.8567 },
  "Jaipur": { lat: 26.9124, lon: 75.7873 },
  "Ahmedabad": { lat: 23.0225, lon: 72.5714 },
};

let routeLayer = null;

function clearRoute() {
  if (routeLayer) {
    map.removeLayer(routeLayer);
    routeLayer = null;
  }
}

function coordsToLatLngs(coords) {
  // coords are [lon, lat]
  return coords.map(c => [c[1], c[0]]);
}

async function findRoute() {
  clearRoute();
  const startCity = document.getElementById('start-city').value;
  const endCity = document.getElementById('end-city').value;

  const resBox = document.getElementById('result');
  if (!startCity || !endCity) {
    resBox.textContent = 'Please select both Start City and End City.';
    return;
  }
  if (!cityCoords[startCity] || !cityCoords[endCity]) {
    resBox.textContent = 'Unknown city selected. Please choose from the list.';
    return;
  }

  const { lat: startLat, lon: startLon } = cityCoords[startCity];
  const { lat: endLat,   lon: endLon }   = cityCoords[endCity];
  const mode = document.getElementById('mode').value;
  // Center map on start city for convenience
  map.setView([startLat, startLon], 11);

  const payload = {
    start: { lat: startLat, lon: startLon },
    end: { lat: endLat, lon: endLon },
    mode: mode,
  };

  resBox.textContent = 'Computing...';

  try {
    const resp = await fetch(`${backendBase}/route`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();

    if (!data.routes || data.routes.length === 0) {
      const msg = data.message ? `No routes found. ${data.message}` : 'No routes found.';
      resBox.textContent = msg;
      return;
    }

    const best = data.routes[0];
    const coords = best.geometry.coordinates;
    const latlngs = coordsToLatLngs(coords);

    routeLayer = L.polyline(latlngs, { color: '#0a6847', weight: 5 }).addTo(map);
    map.fitBounds(routeLayer.getBounds(), { padding: [20, 20] });

    const dkm = (best.distance / 1000).toFixed(2);
    const dmin = (best.duration / 60).toFixed(1);
    const score = best.green_score;

    const w = best.environment?.weather || {};
    const p = best.environment?.pollution || {};

    resBox.innerHTML = `
      <div class="score-title">🌿 Best Green Score</div>
      <div class="score-value">${score}</div>
      <div class="score-details">
        <b>📍 Distance:</b> ${dkm} km &nbsp;|&nbsp; <b>⏱️ Duration:</b> ${dmin} min<br/>
        <b>🌤️ Weather:</b> ${w.temperature_2m ?? '-'}°C, Wind ${w.wind_speed_10m ?? '-'} m/s, Precip ${w.precipitation ?? '-'} mm<br/>
        <b>💨 Air Quality:</b> PM2.5 ${p.pm25 ?? '-'} µg/m³, PM10 ${p.pm10 ?? '-'} µg/m³
      </div>
    `;

  } catch (e) {
    console.error(e);
    resBox.textContent = 'Error: ' + e.message;
  }
}

document.getElementById('route-btn').addEventListener('click', findRoute);
