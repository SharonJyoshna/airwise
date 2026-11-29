from app.services.fallback import build_fallback_plan


def test_high_aqi_includes_mask_and_sensitive_advice(profile, air):
    plan = build_fallback_plan(profile, air)
    routine = " ".join(plan["daily_routine"])
    assert "N95" in routine and "sensitive family" in routine
    assert plan["source"] == "rules"


def test_low_aqi_skips_mask(profile):
    plan = build_fallback_plan(profile, {"place": "X", "aqi": 30, "pm25": 5})
    assert "N95" not in " ".join(plan["daily_routine"])


def test_impact_matches_routine(profile, air):
    plan = build_fallback_plan(profile, air)
    assert [i["choice"] for i in plan["impact"]] == plan["daily_routine"]
