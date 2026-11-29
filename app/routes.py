"""HTTP endpoints."""
from flask import Blueprint, current_app, jsonify, request

from app.exceptions import CityNotFoundError, ValidationError
from app.schemas import parse_profile

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return current_app.send_static_file("index.html")


@bp.get("/healthz")
def health():
    return {"ok": True}


@bp.post("/api/advice")
def advice():
    ext = current_app.extensions["airwise"]
    if not ext["limiter"].allow(request.remote_addr):
        return jsonify(error="Too many requests. Try again in a minute."), 429
    try:
        profile = parse_profile(request.get_json(silent=True))
        return jsonify(ext["planner"].create(profile))
    except ValidationError as exc:
        return jsonify(error=str(exc)), 400
    except CityNotFoundError:
        return jsonify(error="Could not find air data for that city."), 404
