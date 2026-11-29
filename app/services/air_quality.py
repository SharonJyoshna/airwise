"""Live air-quality lookup using the free Open-Meteo APIs."""
import requests

from app.exceptions import CityNotFoundError
from app.utils.cache import TTLCache

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


class AirQualityClient:
    def __init__(self, timeout=5, cache=None, session=None):
        self._timeout = timeout
        self._cache = cache or TTLCache(900)
        self._session = session or requests.Session()

    def _get_json(self, url, params):
        response = self._session.get(url, params=params, timeout=self._timeout)
        response.raise_for_status()
        return response.json()

    def _geocode(self, city):
        results = self._get_json(GEOCODE_URL, {"name": city, "count": 1}).get("results")
        if not results:
            raise CityNotFoundError(city)
        return results[0]

    def get_current(self, city):
        """Return {place, aqi, pm25} for a city, using the cache when fresh."""
        key = city.lower()
        cached = self._cache.get(key)
        if cached:
            return cached
        try:
            place = self._geocode(city)
            current = self._get_json(AIR_URL, {
                "latitude": place["latitude"], "longitude": place["longitude"],
                "current": "us_aqi,pm2_5"})["current"]
            data = {
                "place": ", ".join(p for p in (place["name"], place.get("country")) if p),
                "aqi": round(current["us_aqi"]),
                "pm25": current["pm2_5"],
            }
        except (requests.RequestException, KeyError, TypeError, ValueError) as exc:
            raise CityNotFoundError(city) from exc
        self._cache.set(key, data)
        return data
