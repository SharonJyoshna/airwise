"""Orchestrates air data + AI advice into the final response."""

from app.schemas import Profile
from app.services.advisor import GeminiAdvisor
from app.services.air_quality import AirQualityClient
from app.services.fallback import build_fallback_plan
from app.types import Plan
from app.utils.aqi import aqi_band
from app.utils.cache import TTLCache

DEFAULT_PLAN_TTL_SECONDS = 600


def cache_key(profile: Profile) -> str:
    """Stable key for a household profile (group order does not matter)."""
    parts = (profile.city.lower(), profile.home, profile.fuel, profile.commute, ",".join(sorted(profile.groups)))
    return "|".join(parts)


class PlanService:
    """Combines live air data with an AI plan, falling back to rules when needed."""

    def __init__(
        self,
        air_client: AirQualityClient,
        advisor: GeminiAdvisor,
        cache: TTLCache | None = None,
    ) -> None:
        self._air = air_client
        self._advisor = advisor
        self._cache = cache or TTLCache(DEFAULT_PLAN_TTL_SECONDS)

    def create(self, profile: Profile) -> Plan:
        """Return a plan for the household. Gemini plans are cached; fallback plans never are."""
        key = cache_key(profile)
        cached: Plan | None = self._cache.get(key)
        if cached is not None:
            return dict(cached)  # type: ignore[return-value]
        air = self._air.get_current(profile.city)
        ai_plan = self._advisor.generate(profile, air)
        plan = ai_plan or build_fallback_plan(profile, air)
        plan["place"] = air["place"]
        plan["aqi"] = air["aqi"]
        plan["pm25"] = air["pm25"]
        plan["band"] = aqi_band(air["aqi"])
        if ai_plan:
            self._cache.set(key, plan)
        return plan
