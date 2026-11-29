from app.schemas import Profile
from app.services.planner import PlanService, cache_key


class FakeAir:
    def __init__(self):
        self.calls = 0

    def get_current(self, city):
        self.calls += 1
        return {"place": "Delhi, India", "aqi": 250, "pm25": 120}


class FakeAdvisor:
    def __init__(self, plan):
        self.plan = plan
        self.calls = 0

    def generate(self, profile, air):
        self.calls += 1
        return dict(self.plan) if self.plan else None


def test_uses_ai_plan_when_available(profile):
    ai_plan = {"summary": "ai", "source": "gemini"}
    result = PlanService(FakeAir(), FakeAdvisor(ai_plan)).create(profile)
    assert result["source"] == "gemini" and result["band"] == "Very unhealthy"


def test_falls_back_when_ai_returns_none(profile):
    result = PlanService(FakeAir(), FakeAdvisor(None)).create(profile)
    assert result["source"] == "rules" and result["aqi"] == 250


def test_ai_plans_are_cached(profile):
    advisor = FakeAdvisor({"summary": "ai", "source": "gemini"})
    service = PlanService(FakeAir(), advisor)
    first = service.create(profile)
    second = service.create(profile)
    assert advisor.calls == 1 and first == second and first is not second


def test_fallback_plans_are_not_cached(profile):
    advisor = FakeAdvisor(None)
    service = PlanService(FakeAir(), advisor)
    service.create(profile)
    service.create(profile)
    assert advisor.calls == 2


def test_cache_key_ignores_group_order_and_city_case():
    a = Profile("Delhi", "apartment", "lpg", "bus", ("asthma", "children"))
    b = Profile("delhi", "apartment", "lpg", "bus", ("children", "asthma"))
    assert cache_key(a) == cache_key(b)
