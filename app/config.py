"""Central configuration, read once from environment variables."""

import os
from dataclasses import dataclass, field

DEFAULT_MODELS = "gemini-3.8-flash,gemini-3.5-flash-lite,gemini-3.1-flash-lite"


def _models_from_env() -> tuple[str, ...]:
    raw = os.environ.get("GEMINI_MODELS", DEFAULT_MODELS)
    return tuple(name.strip() for name in raw.split(",") if name.strip())


@dataclass(frozen=True)
class Config:
    """Runtime settings. Override fields in tests; defaults come from the environment."""

    gemini_api_key: str = field(default_factory=lambda: os.environ.get("GEMINI_API_KEY", ""))
    gemini_models: tuple[str, ...] = field(default_factory=_models_from_env)
    port: int = field(default_factory=lambda: int(os.environ.get("PORT", "8080")))
    rate_limit: int = 20  # requests per window per client
    rate_window_seconds: int = 60
    cache_ttl_seconds: int = 900  # 15 minutes
    plan_cache_ttl_seconds: int = 600  # repeat requests reuse a Gemini plan and save API quota
    http_timeout_seconds: int = 5
    gemini_timeout_seconds: int = 12  # per Gemini request
    gemini_deadline_seconds: int = 30  # total time budget before using the rule-based plan
    max_request_bytes: int = 4096
