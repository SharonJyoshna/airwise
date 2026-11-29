"""Application factory."""

import os

from flask import Flask, jsonify
from flask.typing import ResponseReturnValue
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.middleware.proxy_fix import ProxyFix

from app.config import Config
from app.routes import bp
from app.security import apply_security_headers
from app.services.advisor import GeminiAdvisor
from app.services.air_quality import AirQualityClient
from app.services.planner import PlanService
from app.utils.cache import TTLCache
from app.utils.rate_limiter import RateLimiter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _too_large(_error: RequestEntityTooLarge) -> ResponseReturnValue:
    return jsonify(error="Request is too large."), 413


def create_app(config: Config | None = None, planner: PlanService | None = None) -> Flask:
    """Build the Flask app. `planner` can be injected for testing."""
    config = config or Config()
    app = Flask(__name__, static_folder=os.path.join(ROOT, "static"), static_url_path="")
    app.config["PORT"] = config.port
    app.config["MAX_CONTENT_LENGTH"] = config.max_request_bytes
    # Behind Render's proxy, trust one X-Forwarded-For hop so rate limits apply per real client.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)  # type: ignore[method-assign]
    if planner is None:
        air = AirQualityClient(config.http_timeout_seconds, TTLCache(config.cache_ttl_seconds))
        advisor = GeminiAdvisor(
            config.gemini_api_key,
            config.gemini_models,
            timeout=config.gemini_timeout_seconds,
            deadline=config.gemini_deadline_seconds,
        )
        planner = PlanService(air, advisor, TTLCache(config.plan_cache_ttl_seconds))
    app.extensions["airwise"] = {
        "planner": planner,
        "limiter": RateLimiter(config.rate_limit, config.rate_window_seconds),
    }
    app.register_blueprint(bp)
    app.register_error_handler(RequestEntityTooLarge, _too_large)
    app.after_request(apply_security_headers)
    return app
