from app.exceptions import CityNotFoundError
from tests.conftest import FakePlanner


def test_health(make_client):
    assert make_client().get("/healthz").json == {"ok": True}


def test_index_served(make_client):
    assert b"AirWise" in make_client().get("/").data


def test_advice_success_and_headers(make_client):
    r = make_client().post("/api/advice", json={"city": "Delhi"})
    assert r.status_code == 200 and r.json["band"] == "Very unhealthy"
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert "Content-Security-Policy" in r.headers


def test_bad_input_returns_400(make_client):
    assert make_client().post("/api/advice", json={"city": ""}).status_code == 400


def test_unknown_city_returns_404(make_client):
    client = make_client(planner=FakePlanner(error=CityNotFoundError("x")))
    assert client.post("/api/advice", json={"city": "Nowhere"}).status_code == 404


def test_rate_limit_returns_429(make_client):
    client = make_client(rate_limit=2)
    codes = [client.post("/api/advice", json={"city": "Delhi"}).status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_non_json_body_returns_400(make_client):
    assert make_client().post("/api/advice", data="not json").status_code == 400
