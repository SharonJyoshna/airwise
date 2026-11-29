"""Orchestrates air data + AI advice into the final response."""
from app.services.fallback import build_fallback_plan
from app.utils.aqi import aqi_band


class PlanService:
    def __init__(self, air_client, advisor):
        self._air = air_client
        self._advisor = advisor

    def create(self, profile):
        air = self._air.get_current(profile.city)
        plan = self._advisor.generate(profile, air) or build_fallback_plan(profile, air)
        plan.update(place=air["place"], aqi=air["aqi"], pm25=air["pm25"], band=aqi_band(air["aqi"]))
        return plan
