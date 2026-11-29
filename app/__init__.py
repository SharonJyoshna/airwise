"""Application factory."""
import os

from flask import Flask

from app.config import Config
from app.routes import bp
from app.security import apply_security_headers
from app.services.advisor import GeminiAdvisor
from app.services.air_quality import AirQualityClient
from app.services.planner import PlanService
from app.utils.cache import TTLCache
from app.utils.rate_limiter import RateLimiter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def create_app(config=None, planner=None):
    """Build the Flask app. `planner` can be injected for testing."""
    config = config or Config()
    app = Flask(__name__, static_folder=os.path.join(ROOT, "static"), static_url_path="")
    app.config["PORT"] = config.port
    if planner is None:
        air = AirQualityClient(config.http_timeout_seconds, TTLCache(config.cache_ttl_seconds))
        advisor = GeminiAdvisor(config.gemini_api_key, config.gemini_models)
        planner = PlanService(air, advisor)
    app.extensions["airwise"] = {
        "planner": planner,
        "limiter": RateLimiter(config.rate_limit, config.rate_window_seconds),
    }
    app.register_blueprint(bp)
    app.after_request(apply_security_headers)
    return app
