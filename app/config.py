"""Central configuration, read once from environment variables."""
import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Config:
    gemini_api_key: str = field(default_factory=lambda: os.environ.get("GEMINI_API_KEY", ""))
    gemini_models: tuple = field(default_factory=lambda: tuple(
        m.strip() for m in os.environ.get(
            "GEMINI_MODELS", "gemini-3.8-flash,gemini-3.5-flash-lite,gemini-3.1-flash-lite"
        ).split(",") if m.strip()))
    port: int = field(default_factory=lambda: int(os.environ.get("PORT", "8080")))
    rate_limit: int = 20            # requests per window per client
    rate_window_seconds: int = 60
    cache_ttl_seconds: int = 900    # 15 minutes
    http_timeout_seconds: int = 5
