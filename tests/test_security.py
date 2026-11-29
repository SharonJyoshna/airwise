def test_security_headers_present(make_client):
    headers = make_client().get("/").headers
    for name in ("Content-Security-Policy", "Strict-Transport-Security", "X-Frame-Options", "Permissions-Policy"):
        assert name in headers
    assert "frame-ancestors 'none'" in headers["Content-Security-Policy"]


def test_api_responses_are_not_cached(make_client):
    response = make_client().post("/api/advice", json={"city": "Delhi"})
    assert response.headers["Cache-Control"] == "no-store"


def test_oversized_request_rejected(make_client):
    response = make_client(max_request_bytes=50).post("/api/advice", json={"city": "x" * 500})
    assert response.status_code == 413 and "too large" in response.json["error"]


def test_rate_limit_uses_forwarded_client_ip(make_client):
    client = make_client(rate_limit=1)
    first = client.post("/api/advice", json={"city": "Delhi"}, headers={"X-Forwarded-For": "1.1.1.1"})
    second = client.post("/api/advice", json={"city": "Delhi"}, headers={"X-Forwarded-For": "2.2.2.2"})
    again = client.post("/api/advice", json={"city": "Delhi"}, headers={"X-Forwarded-For": "1.1.1.1"})
    assert (first.status_code, second.status_code, again.status_code) == (200, 200, 429)
