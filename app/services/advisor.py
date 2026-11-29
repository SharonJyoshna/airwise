"""Gemini-powered advisor that returns a structured JSON plan."""
import json
import logging
import time

logger = logging.getLogger(__name__)

REQUIRED_KEYS = ("summary", "daily_routine", "indoor_hacks", "sustainable_alternatives", "impact")
RETRYABLE_CODES = {429, 500, 502, 503, 504}


def build_prompt(profile, air):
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


def parse_plan(text):
    """Parse model output; raise ValueError if the shape is wrong."""
    plan = json.loads(text)
    missing = [k for k in REQUIRED_KEYS if k not in plan]
    if missing:
        raise ValueError(f"Model response missing keys: {missing}")
    plan["source"] = "gemini"
    return plan


class GeminiAdvisor:
    def __init__(self, api_key, models, client=None, max_attempts=2, backoff=1.0, sleep=time.sleep):
        self._api_key = api_key
        self._models = (models,) if isinstance(models, str) else tuple(models)
        self._client = client
        self._max_attempts = max_attempts
        self._backoff = backoff
        self._sleep = sleep

    @property
    def enabled(self):
        return bool(self._api_key) or self._client is not None

    def _get_client(self):
        if self._client is None:
            from google import genai
            self._client = genai.Client(api_key=self._api_key)
        return self._client

    def _request(self, prompt, model):
        from google.genai import types
        response = self._get_client().models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.4),
        )
        return parse_plan(response.text)

    def _try_model(self, model, prompt):
        """Try one model, retrying temporary errors with exponential backoff."""
        for attempt in range(self._max_attempts):
            try:
                return self._request(prompt, model)
            except Exception as exc:  # noqa: BLE001 - failure moves on to the next model
                retryable = getattr(exc, "code", None) in RETRYABLE_CODES
                if retryable and attempt < self._max_attempts - 1:
                    logger.warning("%s temporarily unavailable (attempt %d); retrying", model, attempt + 1)
                    self._sleep(self._backoff * 2 ** attempt)
                    continue
                logger.warning("Model %s failed: %s", model, exc)
                return None
        return None

    def generate(self, profile, air):
        """Return a plan from the first model that works, or None to trigger the fallback plan."""
        if not self.enabled:
            logger.warning("GEMINI_API_KEY is not set; using rule-based plan")
            return None
        prompt = build_prompt(profile, air)
        for model in self._models:
            plan = self._try_model(model, prompt)
            if plan:
                return plan
        logger.error("All Gemini models failed; using rule-based fallback plan")
        return None
