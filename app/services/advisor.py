"""Gemini-powered advisor that returns a structured JSON plan."""

import json
import logging
import time
from collections.abc import Callable, Sequence
from typing import Any

import requests
from google import genai
from google.genai import errors, types

from app.schemas import Profile
from app.types import Air, Plan

logger = logging.getLogger(__name__)

REQUIRED_KEYS = ("summary", "daily_routine", "indoor_hacks", "sustainable_alternatives", "impact")
# 429 (quota) is deliberately not retried: quotas are per model, so the next model is the better option.
RETRYABLE_CODES = {500, 502, 503, 504}
try:  # newer google-genai versions use httpx for transport
    import httpx

    _NETWORK_ERRORS: tuple[type[Exception], ...] = (requests.RequestException, httpx.HTTPError)
except ImportError:
    _NETWORK_ERRORS = (requests.RequestException,)

# Failures we expect from the API or from a malformed model reply; anything else is a real bug.
EXPECTED_ERRORS: tuple[type[Exception], ...] = (
    errors.APIError,
    *_NETWORK_ERRORS,
    ValueError,
    TypeError,
    AttributeError,
)


def build_prompt(profile: Profile, air: Air) -> str:
    """Compose the instruction sent to the model."""
    return (
        "You are AirWise, an air-quality advisor for families. Using ONLY the data below, return JSON with keys: "
        "summary (string, 2 sentences, mention the city and AQI), daily_routine (3-5 strings), "
        "indoor_hacks (3-5 strings), sustainable_alternatives (3-4 strings), and impact: a list of "
        "{choice, effect} covering EVERY item in daily_routine and sustainable_alternatives. "
        "Each effect plainly explains the direct health or emissions impact of that choice. "
        "Tailor every item to the household's cooking fuel, commute, home type and vulnerable members. "
        "If groups includes 'alone', the user lives alone: write for one adult and do not mention family or children. "
        "Only recommend evidence-based actions (for example masks, purifiers with HEPA filters, ventilation timing, "
        "cooking exhaust, transit); do not suggest indoor plants as air cleaners. "
        "Be specific, practical and non-alarmist, and do not give medical diagnoses.\n"
        f"Profile: {json.dumps(profile.to_dict())}\nLive air: {json.dumps(air)}"
    )


def parse_plan(text: str) -> Plan:
    """Parse model output; raise ValueError if the shape is wrong."""
    plan = json.loads(text)
    if not isinstance(plan, dict):
        raise ValueError("Model response is not a JSON object")
    missing = [key for key in REQUIRED_KEYS if key not in plan]
    if missing:
        raise ValueError(f"Model response missing keys: {missing}")
    plan["source"] = "gemini"
    return plan  # type: ignore[return-value]


class GeminiAdvisor:
    """Asks Gemini for a plan, trying several models and retrying temporary errors."""

    def __init__(  # noqa: PLR0913 - tuning knobs are keyword-only and mainly for tests
        self,
        api_key: str,
        models: str | Sequence[str],
        client: Any | None = None,
        *,
        max_attempts: int = 2,
        backoff: float = 1.0,
        sleep: Callable[[float], None] = time.sleep,
        timeout: float = 12,
        deadline: float = 30,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._api_key = api_key
        self._models = (models,) if isinstance(models, str) else tuple(models)
        self._client = client
        self._max_attempts = max_attempts
        self._backoff = backoff
        self._sleep = sleep
        self._timeout = timeout
        self._deadline = deadline
        self._clock = clock

    @property
    def enabled(self) -> bool:
        return bool(self._api_key) or self._client is not None

    def _get_client(self) -> Any:
        if self._client is None:
            self._client = genai.Client(
                api_key=self._api_key,
                http_options=types.HttpOptions(timeout=int(self._timeout * 1000)),  # milliseconds
            )
        return self._client

    def _request(self, prompt: str, model: str) -> Plan:
        response = self._get_client().models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.4),
        )
        return parse_plan(response.text)

    def _try_model(self, model: str, prompt: str, started: float) -> Plan | None:
        """Try one model, retrying temporary errors with exponential backoff."""
        for attempt in range(self._max_attempts):
            if self._clock() - started > self._deadline:
                return None
            try:
                return self._request(prompt, model)
            except EXPECTED_ERRORS as exc:
                retryable = getattr(exc, "code", None) in RETRYABLE_CODES
                if retryable and attempt < self._max_attempts - 1:
                    logger.warning("%s temporarily unavailable (attempt %d); retrying", model, attempt + 1)
                    self._sleep(self._backoff * 2**attempt)
                    continue
                logger.warning("Model %s failed: %s", model, exc)
                return None
        return None

    def generate(self, profile: Profile, air: Air) -> Plan | None:
        """Return a plan from the first model that works, or None to trigger the fallback plan."""
        if not self.enabled:
            logger.warning("GEMINI_API_KEY is not set; using rule-based plan")
            return None
        prompt = build_prompt(profile, air)
        started = self._clock()
        for model in self._models:
            plan = self._try_model(model, prompt, started)
            if plan:
                return plan
        logger.error("No Gemini model answered in time; using rule-based fallback plan")
        return None
