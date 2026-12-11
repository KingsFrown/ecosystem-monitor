"""Погода и качество воздуха из открытого API Open-Meteo (ключ не нужен)."""
import requests

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def fetch_current(lat: float, lon: float, timeout: int = 15) -> dict | None:
    """Возвращает текущие показатели или None, если сеть недоступна."""
    try:
        w = requests.get(WEATHER_URL, timeout=timeout, params={
            "latitude": lat, "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m"}).json()["current"]
        a = requests.get(AIR_URL, timeout=timeout, params={
            "latitude": lat, "longitude": lon,
            "current": "pm2_5,pm10"}).json()["current"]
    except (requests.RequestException, KeyError, ValueError) as exc:
        print(f"[weather] данные недоступны: {exc}")
        return None
    return {"ts": w["time"], "temp": w["temperature_2m"],
            "humidity": w["relative_humidity_2m"], "wind": w["wind_speed_10m"],
            "pm25": a.get("pm2_5"), "pm10": a.get("pm10")}
