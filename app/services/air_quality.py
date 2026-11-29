"""Live air-quality lookup using the free Open-Meteo APIs."""

from typing import Any

import requests

from app.exceptions import CityNotFoundError
from app.types import Air
from app.utils.cache import TTLCache

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
DEFAULT_TTL_SECONDS = 900


class AirQualityClient:
    """Resolves a city name to its current AQI and PM2.5."""

    def __init__(
        self,
        timeout: float = 5,
        cache: TTLCache | None = None,
        session: requests.Session | None = None,
    ) -> None:
        self._timeout = timeout
        self._cache = cache or TTLCache(DEFAULT_TTL_SECONDS)
        self._session = session or requests.Session()

    def _get_json(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        response = self._session.get(url, params=params, timeout=self._timeout)
        response.raise_for_status()
        data: dict[str, Any] = response.json()
        return data

    def _geocode(self, city: str) -> dict[str, Any]:
        results = self._get_json(GEOCODE_URL, {"name": city, "count": 1}).get("results")
        if not results:
            raise CityNotFoundError(city)
        place: dict[str, Any] = results[0]
        return place

    def get_current(self, city: str) -> Air:
        """Return the air reading for a city, using the cache when it is fresh."""
        key = city.lower()
        cached: Air | None = self._cache.get(key)
        if cached:
            return cached
        try:
            place = self._geocode(city)
            current = self._get_json(
                AIR_URL,
                {"latitude": place["latitude"], "longitude": place["longitude"], "current": "us_aqi,pm2_5"},
            )["current"]
            data: Air = {
                "place": ", ".join(part for part in (place["name"], place.get("country")) if part),
                "aqi": round(current["us_aqi"]),
                "pm25": current["pm2_5"],
            }
        except (requests.RequestException, KeyError, TypeError, ValueError) as exc:
            raise CityNotFoundError(city) from exc
        self._cache.set(key, data)
        return data
