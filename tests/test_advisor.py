import json

from google.genai import errors

from app.services.advisor import GeminiAdvisor, build_prompt, parse_plan

VALID = {"summary": "s", "daily_routine": [], "indoor_hacks": [], "sustainable_alternatives": [], "impact": []}


def api_error(code):
    """Build an APIError without depending on the SDK's constructor, which differs between versions."""
    error = errors.APIError.__new__(errors.APIError)
    Exception.__init__(error, f"{code} boom")
    error.code = code
    return error


class FakeClient:
    def __init__(self, text=None, error=None):
        self.models = self
        self._text, self._error = text, error

    def generate_content(self, **kwargs):
        if self._error:
            raise self._error
        return type("Resp", (), {"text": self._text})()


class FlakyClient:
    """Fails with a given HTTP-style code N times, then succeeds."""

    def __init__(self, code, failures):
        self.models = self
        self.code, self.failures, self.calls = code, failures, 0

    def generate_content(self, **kwargs):
        self.calls += 1
        if self.calls <= self.failures:
            raise api_error(self.code)
        return type("Resp", (), {"text": json.dumps(VALID)})()


class ModelAwareClient:
    """Fails with the given status code for the models listed in `bad`."""

    def __init__(self, bad, code=503):
        self.models = self
        self.bad, self.used, self.code = bad, [], code

    def generate_content(self, model, **kwargs):
        self.used.append(model)
        if model in self.bad:
            raise api_error(self.code)
        return type("Resp", (), {"text": json.dumps(VALID)})()


def test_prompt_contains_profile_and_air(profile, air):
    prompt = build_prompt(profile, air)
    assert "Delhi" in prompt and "220" in prompt


def test_parse_plan_accepts_valid():
    assert parse_plan(json.dumps(VALID))["source"] == "gemini"


def test_parse_plan_rejects_missing_keys():
    try:
        parse_plan('{"summary": "s"}')
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_disabled_without_key(profile, air):
    assert GeminiAdvisor("", "m").generate(profile, air) is None


def test_generate_success(profile, air):
    advisor = GeminiAdvisor("k", "m", client=FakeClient(json.dumps(VALID)))
    assert advisor.generate(profile, air)["source"] == "gemini"


def test_generate_returns_none_on_error_or_bad_json(profile, air):
    quiet = {"sleep": lambda s: None}
    assert GeminiAdvisor("k", "m", client=FakeClient(error=api_error(400)), **quiet).generate(profile, air) is None
    assert GeminiAdvisor("k", "m", client=FakeClient("not json"), **quiet).generate(profile, air) is None
    assert GeminiAdvisor("k", "m", client=FakeClient("[1, 2]"), **quiet).generate(profile, air) is None


def test_unexpected_errors_are_not_swallowed(profile, air):
    advisor = GeminiAdvisor("k", "m", client=FakeClient(error=KeyError("bug")))
    try:
        advisor.generate(profile, air)
    except KeyError:
        return
    raise AssertionError("programming errors should surface")


def test_retries_on_503_then_succeeds(profile, air):
    client = FlakyClient(503, failures=2)
    advisor = GeminiAdvisor("k", "m", client=client, max_attempts=3, sleep=lambda s: None)
    assert advisor.generate(profile, air)["source"] == "gemini"
    assert client.calls == 3


def test_gives_up_after_max_attempts(profile, air):
    client = FlakyClient(503, failures=10)
    advisor = GeminiAdvisor("k", "m", client=client, max_attempts=3, sleep=lambda s: None)
    assert advisor.generate(profile, air) is None
    assert client.calls == 3


def test_does_not_retry_permanent_errors(profile, air):
    client = FlakyClient(404, failures=10)
    advisor = GeminiAdvisor("k", "m", client=client, max_attempts=3, sleep=lambda s: None)
    assert advisor.generate(profile, air) is None
    assert client.calls == 1


def test_falls_through_to_next_model(profile, air):
    client = ModelAwareClient({"a"})
    advisor = GeminiAdvisor("k", ["a", "b"], client=client, max_attempts=1, sleep=lambda s: None)
    assert advisor.generate(profile, air)["source"] == "gemini"
    assert client.used == ["a", "b"]


def test_quota_error_skips_to_next_model_without_retrying(profile, air):
    client = ModelAwareClient({"a"}, code=429)
    advisor = GeminiAdvisor("k", ["a", "b"], client=client, max_attempts=3, sleep=lambda s: None)
    assert advisor.generate(profile, air)["source"] == "gemini"
    assert client.used == ["a", "b"]


def test_stops_trying_models_after_deadline(profile, air):
    ticks = iter(range(0, 1000, 12))  # each clock() call advances 12 seconds
    client = ModelAwareClient({"a", "b", "c"})
    advisor = GeminiAdvisor("k", ["a", "b", "c"], client=client, max_attempts=1, deadline=30, clock=lambda: next(ticks))
    assert advisor.generate(profile, air) is None
    assert client.used == ["a", "b"]  # the third model is skipped once the budget is spent


def test_real_client_uses_request_timeout(monkeypatch):
    seen = {}

    class FakeGenai:
        @staticmethod
        def Client(**kwargs):  # noqa: N802 - mirrors the SDK's name
            seen.update(kwargs)
            return object()

    monkeypatch.setattr("app.services.advisor.genai", FakeGenai)
    GeminiAdvisor("k", "m", timeout=7)._get_client()
    assert seen["http_options"].timeout == 7000
