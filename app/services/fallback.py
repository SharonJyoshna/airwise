"""Rule-based plan used when the Gemini API is unavailable."""

from app.schemas import Profile
from app.types import Air, Plan
from app.utils.aqi import aqi_band

POLLUTED_AQI = 100
SENSITIVE_GROUPS = {"children", "elderly", "asthma", "pregnant"}
Step = tuple[str, str]  # (action title, what it does)


def _routine_steps(profile: Profile, aqi: int) -> list[Step]:
    steps: list[Step] = []
    if aqi > POLLUTED_AQI:
        steps.append(("Wear an N95 outdoors", "N95 masks filter about 95% of PM2.5 particles."))
        steps.append(
            (
                "Move exercise indoors",
                "Heavy breathing outdoors increases the pollution dose reaching your lungs.",
            )
        )
    if profile.fuel in ("firewood", "lpg"):
        steps.append(
            (
                "Cook with the exhaust fan on",
                "Cooking is a major source of indoor PM2.5; venting lowers exposure.",
            )
        )
    if profile.commute == "car":
        steps.append(
            (
                "Use metro or carpool twice a week",
                "Each car trip avoided cuts about 2 kg of CO2 plus local exhaust.",
            )
        )
    if SENSITIVE_GROUPS & set(profile.groups) and aqi > POLLUTED_AQI:
        steps.append(
            (
                "Keep sensitive family members indoors at peak hours",
                "Children, older adults and people with lung conditions are most affected by fine particles.",
            )
        )
    steps.append(
        (
            "Ventilate at midday",
            "Roadside PM2.5 peaks at rush hour, so air out rooms when traffic is lowest.",
        )
    )
    return steps


def build_fallback_plan(profile: Profile, air: Air) -> Plan:
    """Build a sensible plan from fixed rules, with no network calls."""
    steps = _routine_steps(profile, air["aqi"])
    return {
        "summary": f"AQI is {air['aqi']} ({aqi_band(air['aqi'])}). Here is a simple plan for your household.",
        "daily_routine": [title for title, _ in steps],
        "indoor_hacks": [
            "Seal door and window gaps with draught strips",
            "Run a HEPA purifier in the bedroom",
            "Damp-mop instead of sweeping to trap settled dust",
        ],
        "sustainable_alternatives": [
            "Switch to induction or electric cooking",
            "Choose public transit or cycling when possible",
            "Never burn waste or leaves",
        ],
        "impact": [{"choice": title, "effect": effect} for title, effect in steps],
        "source": "rules",
    }
