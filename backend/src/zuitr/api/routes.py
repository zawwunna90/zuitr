"""The Flask application.

The route is deliberately thin: validate, call the engine, serialise. Every
decision worth testing lives in the domain layer, which is why these tests
are about HTTP status codes rather than about guitars.
"""

from __future__ import annotations

from flask import Blueprint, Flask, jsonify, request
from flask_cors import CORS

from ..domain.engine import RecommendationEngine
from ..repository.base import CatalogueRepository
from .schemas import (
    InvalidRequest,
    limits_from_request,
    preferences_from_request,
    recommendation_to_json,
)

api = Blueprint("api", __name__, url_prefix="/api")


@api.get("/health")
def health():
    return jsonify({"status": "ok"})


@api.get("/genres")
def genres():
    """The questionnaire reads its genre options from the catalogue, so it
    cannot offer a style no guitar has been rated for."""
    repository: CatalogueRepository = api.repository
    return jsonify({"genres": repository.genre_codes()})


@api.post("/recommendations")
def recommendations():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "A JSON object is required."}), 400

    repository: CatalogueRepository = api.repository
    try:
        limits = limits_from_request(body)
        preferences = preferences_from_request(body, repository.genre_codes())
    except InvalidRequest as exc:
        return jsonify({"error": str(exc)}), 400

    engine = RecommendationEngine(repository)
    result = engine.recommend(limits, preferences)
    return jsonify(recommendation_to_json(result))


def create_app(repository: CatalogueRepository, cors_origins=None) -> Flask:
    """Build the app around a repository.

    The repository is passed in rather than constructed here, so the tests
    hand it an in-memory list and the real server hands it PostgreSQL --
    the same inversion the engine uses.
    """
    app = Flask(__name__)
    CORS(app, origins=cors_origins or ["http://localhost:5173"])
    api.repository = repository
    app.register_blueprint(api)
    return app
