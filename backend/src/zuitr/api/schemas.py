"""Turning HTTP input into domain objects, and domain objects into JSON.

Kept apart from the routes so that validation is testable on its own, and
so the domain never learns what a request body looks like.

NFR-7: every field is checked before use. A request that fails any check
raises InvalidRequest, which the route turns into 400 with a message the
client can show. Nothing unvalidated reaches the engine or the database.
"""

from __future__ import annotations

from typing import Any, Dict, List

from ..domain.engine import Recommendation
from ..domain.models import BuyerLimits, BuyerPreferences

VALID_HANDEDNESS = {"right", "left"}
VALID_TUNINGS = {
    "e_standard", "drop_d", "drop_c", "c_standard", "drop_b", "b_standard",
}
MAX_BUDGET = 100_000
MAX_STRINGS = 12


class InvalidRequest(ValueError):
    """The request body cannot be turned into a valid question set."""


def _require_number(body: Dict[str, Any], key: str) -> float:
    value = body.get(key)
    if value is None:
        raise InvalidRequest(f"'{key}' is required.")
    # A JSON boolean is an int in Python, so it would pass a naive check.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InvalidRequest(f"'{key}' must be a number.")
    return float(value)


def limits_from_request(body: Dict[str, Any]) -> BuyerLimits:
    budget = _require_number(body, "budget_max")
    if budget <= 0 or budget > MAX_BUDGET:
        raise InvalidRequest(f"'budget_max' must be between 1 and {MAX_BUDGET}.")

    handedness = str(body.get("handedness", "")).strip().lower()
    if handedness not in VALID_HANDEDNESS:
        raise InvalidRequest("'handedness' must be 'right' or 'left'.")

    country = str(body.get("country_code", "IE")).strip().upper()
    if len(country) != 2 or not country.isalpha():
        raise InvalidRequest("'country_code' must be a two-letter country code.")

    strings = body.get("string_count", 6)
    if isinstance(strings, bool) or not isinstance(strings, int):
        raise InvalidRequest("'string_count' must be a whole number.")
    if not 4 <= strings <= MAX_STRINGS:
        raise InvalidRequest(f"'string_count' must be between 4 and {MAX_STRINGS}.")

    tuning = str(body.get("tuning", "e_standard")).strip().lower()
    if tuning not in VALID_TUNINGS:
        raise InvalidRequest(f"'tuning' must be one of: {', '.join(sorted(VALID_TUNINGS))}.")

    return BuyerLimits(
        budget_max=budget,
        handedness=handedness,
        country_code=country,
        string_count=strings,
        tuning=tuning,
    )


def preferences_from_request(body: Dict[str, Any], known_genres: List[str]) -> BuyerPreferences:
    raw = body.get("genres", [])
    if raw is None:
        raw = []
    if not isinstance(raw, list):
        raise InvalidRequest("'genres' must be a list.")

    genres = [str(g).strip().lower() for g in raw if str(g).strip()]
    unknown = [g for g in genres if g not in known_genres]
    if unknown:
        raise InvalidRequest(f"Unknown genre: {', '.join(unknown)}.")
    return BuyerPreferences(genres=genres)


def recommendation_to_json(result: Recommendation) -> Dict[str, Any]:
    """The response shape the React client reads."""
    return {
        "shortlist": [
            {
                "guitar_id": s.candidate.guitar.guitar_id,
                "brand": s.candidate.guitar.brand,
                "model": s.candidate.guitar.model,
                "name": s.name,
                "price": s.candidate.price,
                "currency": s.candidate.offer.currency_code,
                "retailer": s.candidate.offer.retailer,
                "product_url": s.candidate.offer.product_url,
                "image_url": s.candidate.guitar.image_url,
                "score": s.score,
                "reasons": [
                    {"code": r.code, "text": r.text, "contribution": r.contribution}
                    for r in s.reasons
                ],
                # Shown beside the price so the buyer knows how fresh it is.
                "price_checked_at": _as_date(s.candidate.offer.price_checked_at),
                "source_url": s.candidate.guitar.source_url,
            }
            for s in result.shortlist
        ],
        "near_misses": [
            {
                "name": m.candidate.name,
                "price": m.candidate.price,
                "failed_limit": m.failed_limit,
                "product_url": m.candidate.offer.product_url,
            }
            for m in result.near_misses
        ],
        "shortfall_reason": result.shortfall_reason,
        "stats": {
            "candidates_before_filters": result.candidates_before_filters,
            "candidates_after_filters": result.candidates_after_filters,
            "duration_ms": result.duration_ms,
        },
    }


def _as_date(value) -> str | None:
    return value.isoformat() if value is not None else None
