from app.services.planner import PlanService


class FakeAir:
    def get_current(self, city):
        return {"place": "Delhi, India", "aqi": 250, "pm25": 120}


class FakeAdvisor:
    def __init__(self, plan):
        self.plan = plan

    def generate(self, profile, air):
        return self.plan


def test_uses_ai_plan_when_available(profile):
    ai_plan = {"summary": "ai", "source": "gemini"}
    result = PlanService(FakeAir(), FakeAdvisor(ai_plan)).create(profile)
    assert result["source"] == "gemini" and result["band"] == "Very unhealthy"


def test_falls_back_when_ai_returns_none(profile):
    result = PlanService(FakeAir(), FakeAdvisor(None)).create(profile)
    assert result["source"] == "rules" and result["aqi"] == 250
