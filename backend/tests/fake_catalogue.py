"""A small in-memory catalogue for the unit tests.

Six guitars, chosen so that every hard limit has something that fails it
and something that passes it. No database is involved: the engine is pure
functions over the domain types, so its tests do not need PostgreSQL.

``**overrides`` collects keyword arguments into a dict and ``**base``
spreads one back out, so a test can say ``candidate(string_count=7)`` and
leave the other fields alone. That keeps each test about the one thing it
is testing.
"""

from __future__ import annotations

from zuitr.domain.models import Candidate, Guitar, Offer

_next_id = [0]


def _new_id() -> int:
    _next_id[0] += 1
    return _next_id[0]


def guitar(**overrides) -> Guitar:
    base = dict(
        guitar_id=_new_id(),
        brand="Maker",
        model="Standard",
        handedness="right",
        string_count=6,
        scale_length_in=25.5,
        is_multiscale=False,
        body_shape="s_type",
        pickup_layout="SSS",
        pickup_output="medium",
        pickup_active=False,
        bridge_type="fixed",
        neck_joint="bolt_on",
        fret_count=22,
    )
    base.update(overrides)
    return Guitar(**base)


def offer(**overrides) -> Offer:
    base = dict(
        offer_id=_new_id(),
        retailer="Test Shop",
        country_code="IE",
        price=400.0,
    )
    base.update(overrides)
    return Offer(**base)


def candidate(
    price: float = 400.0,
    country: str = "IE",
    genre_fit: dict | None = None,
    **guitar_fields,
) -> Candidate:
    """The shorthand most tests use."""
    return Candidate(
        guitar=guitar(**guitar_fields),
        offer=offer(price=price, country_code=country),
        genre_fit=genre_fit or {},
    )


AFFORDABLE_RIGHT_HANDED = candidate(price=350.0, model="Affordable")
TOO_EXPENSIVE = candidate(price=950.0, model="Expensive")
LEFT_HANDED_ONLY = candidate(price=400.0, model="Lefty", handedness="left")
SEVEN_STRING = candidate(price=420.0, model="Seven", string_count=7)
SHORT_SCALE = candidate(price=380.0, model="Short", scale_length_in=24.75)
UK_ONLY = candidate(price=300.0, country="GB", model="UK stock")

SAMPLE_CATALOGUE = [
    AFFORDABLE_RIGHT_HANDED,
    TOO_EXPENSIVE,
    LEFT_HANDED_ONLY,
    SEVEN_STRING,
    SHORT_SCALE,
    UK_ONLY,
]
