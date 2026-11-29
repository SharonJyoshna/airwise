import json

from app.services.advisor import GeminiAdvisor, build_prompt, parse_plan

VALID = {"summary": "s", "daily_routine": [], "indoor_hacks": [],
         "sustainable_alternatives": [], "impact": []}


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
            error = RuntimeError("boom")
            error.code = self.code
            raise error
        return type("Resp", (), {"text": json.dumps(VALID)})()


class ModelAwareClient:
    """Fails with 503 for the models listed in `bad`."""
    def __init__(self, bad):
        self.models = self
        self.bad, self.used = bad, []

    def generate_content(self, model, **kwargs):
        self.used.append(model)
        if model in self.bad:
            error = RuntimeError("overloaded")
            error.code = 503
            raise error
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
    assert GeminiAdvisor("k", "m", client=FakeClient(error=RuntimeError("x"))).generate(profile, air) is None
    assert GeminiAdvisor("k", "m", client=FakeClient("not json")).generate(profile, air) is None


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
