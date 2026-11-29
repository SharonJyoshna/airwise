import pytest
import requests

from app.exceptions import CityNotFoundError
from app.services.air_quality import AirQualityClient


class FakeSession:
    def __init__(self, geo, air, fail=False):
        self.geo, self.air, self.fail, self.calls = geo, air, fail, 0

    def get(self, url, params, timeout):
        self.calls += 1
        if self.fail:
            raise requests.ConnectionError("down")
        body = self.geo if "geocoding" in url else self.air
        return type("R", (), {"raise_for_status": lambda s: None, "json": lambda s: body})()


GEO = {"results": [{"name": "Delhi", "country": "India", "latitude": 28.6, "longitude": 77.2}]}
AIR = {"current": {"us_aqi": 187.4, "pm2_5": 95.1}}


def test_returns_parsed_data():
    data = AirQualityClient(session=FakeSession(GEO, AIR)).get_current("Delhi")
    assert data == {"place": "Delhi, India", "aqi": 187, "pm25": 95.1}


def test_second_call_is_cached():
    session = FakeSession(GEO, AIR)
    client = AirQualityClient(session=session)
    client.get_current("Delhi")
    client.get_current("DELHI")
    assert session.calls == 2  # geocode + air once only


def test_unknown_city():
    with pytest.raises(CityNotFoundError):
        AirQualityClient(session=FakeSession({}, AIR)).get_current("Nowhere")


def test_network_failure_maps_to_not_found():
    with pytest.raises(CityNotFoundError):
        AirQualityClient(session=FakeSession(GEO, AIR, fail=True)).get_current("Delhi")
