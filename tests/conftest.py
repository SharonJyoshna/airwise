import pytest

from app import create_app
from app.config import Config
from app.schemas import Profile


class FakePlanner:
    def __init__(self, error=None):
        self.error = error

    def create(self, profile):
        if self.error:
            raise self.error
        return {
            "place": "Delhi, India",
            "aqi": 250,
            "pm25": 120,
            "band": "Very unhealthy",
            "summary": "ok",
            "daily_routine": [],
            "indoor_hacks": [],
            "sustainable_alternatives": [],
            "impact": [],
            "source": "rules",
        }


@pytest.fixture
def profile():
    return Profile(city="Delhi", home="apartment", fuel="firewood", commute="car", groups=("children",))


@pytest.fixture
def air():
    return {"place": "Delhi, India", "aqi": 220, "pm25": 110.0}


@pytest.fixture
def make_client():
    def _make(planner=None, **config_overrides):
        config = Config(**config_overrides)
        return create_app(config, planner=planner or FakePlanner()).test_client()

    return _make
