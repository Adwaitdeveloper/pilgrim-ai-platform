import os
import httpx

CITY_COORDINATES = {
    "Mumbai": (19.0760, 72.8777), "Delhi": (28.6139, 77.2090),
    "Bengaluru": (12.9716, 77.5946), "Pune": (18.5204, 73.8567),
    "Hyderabad": (17.3850, 78.4867), "Chennai": (13.0827, 80.2707),
}

SIMULATIONS = {
    "heatwave": {"temperature_c": 42.0, "humidity_pct": 18, "uv_index": 11.0, "condition": "El Nino Heatwave"},
    "monsoon": {"temperature_c": 31.0, "humidity_pct": 88, "uv_index": 4.0, "condition": "Monsoon Humidity"},
}

async def get_micro_climate(city: str = "Mumbai", latitude: float | None = None,
                            longitude: float | None = None, simulation: str | None = None):
    if simulation in SIMULATIONS:
        data = dict(SIMULATIONS[simulation])
        data.update({"city": city, "latitude": latitude, "longitude": longitude,
                     "provider": "SIMULATION", "provenance": "LIVE_SIMULATION", "fallback": True,
                     "cost_inr": 0.0})
        return data

    lat, lon = (latitude, longitude) if latitude is not None and longitude is not None else CITY_COORDINATES.get(city, CITY_COORDINATES["Mumbai"])
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.get("https://api.open-meteo.com/v1/forecast", params={
                "latitude": lat, "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,uv_index",
                "timezone": "Asia/Kolkata",
            })
            response.raise_for_status()
            current = response.json().get("current", {})
        return {"city": city, "latitude": lat, "longitude": lon,
                "temperature_c": float(current.get("temperature_2m", 28)),
                "humidity_pct": int(current.get("relative_humidity_2m", 65)),
                "uv_index": float(current.get("uv_index", 6)),
                "condition": "Live micro-climate", "provider": "Open-Meteo",
                "provenance": "LIVE_API", "fallback": False, "cost_inr": 0.0}
    except Exception:
        return {"city": city, "latitude": lat, "longitude": lon,
                "temperature_c": 28.0, "humidity_pct": 65, "uv_index": 6.0,
                "condition": "Fallback baseline", "provider": "Open-Meteo unavailable",
                "provenance": "GRACEFUL_FALLBACK", "fallback": True,
                "fallback_reason": "Weather API unreachable or rate-limited", "cost_inr": 0.0}


def formulation_score(climate: dict):
    temperature = float(climate["temperature_c"])
    humidity = float(climate["humidity_pct"])
    uv = float(climate["uv_index"])
    recommendations = []
    score = 72
    if temperature >= 38 or (humidity <= 25 and temperature >= 32):
        score -= 8
        recommendations += ["Add Spanish Squalane barrier lock", "Hydrate with Hyaluronic Acid", "Use SPF 50"]
    if humidity >= 75:
        score -= 5
        recommendations += ["Prefer lightweight Niacinamide", "Use Salicylic Acid selectively", "Avoid heavy overnight occlusives"]
    if uv >= 8:
        score += 4
        recommendations += ["SPF 50 reapplication is priority"]
    return {"barrier_readiness_score": max(0, min(100, score)), "adjustments": recommendations,
            "climate_stress": "HIGH" if temperature >= 38 or humidity <= 25 or uv >= 8 else "MODERATE"}
