"""Domain types for the recommendation engine.

These are plain data holders with no logic and no database connection.
Everything the engine does is a function over these shapes, which is what
lets the whole engine be unit tested without PostgreSQL running.

Notes for someone coming from Java:

* ``@dataclass`` writes the constructor, ``equals`` and ``toString``.  It
  is close to a Java ``record``.
* ``frozen=True`` makes instances immutable, so no function can quietly
  edit a catalogue row while a recommendation is being worked out.
* ``Optional[float]`` means "a float or None".  None is Python's null.
* Type hints are not enforced at runtime -- they are for the reader, the
  editor and tools like mypy.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Guitar:
    """One instrument's specification.

    Price is deliberately absent: the same guitar costs different amounts
    in different shops and countries, so price belongs to :class:`Offer`.
    """

    guitar_id: int
    brand: str
    model: str
    handedness: str          # "right", "left" or "both"
    string_count: int
    scale_length_in: float
    is_multiscale: bool
    body_shape: str
    pickup_layout: str
    pickup_output: str       # "low", "medium", "high"
    pickup_active: bool
    bridge_type: str
    neck_joint: str
    fret_count: int
    weight_kg: Optional[float] = None
    image_url: Optional[str] = None
    source_url: Optional[str] = None
    spec_checked_at: Optional[date] = None

    @property
    def name(self) -> str:
        return f"{self.brand} {self.model}"


@dataclass(frozen=True)
class Offer:
    """One shop's price for one guitar in one country."""

    offer_id: int
    retailer: str
    country_code: str
    price: float
    currency_code: str = "EUR"
    product_url: str = ""
    in_stock: bool = True
    price_checked_at: Optional[date] = None


@dataclass(frozen=True)
class Candidate:
    """A guitar paired with the offer being considered for this buyer.

    The engine always works on candidates, never on bare guitars: a guitar
    with no offer in the buyer's country cannot be recommended at all.

    ``genre_fit`` maps a genre code to how well this guitar suits it,
    0--100.  It comes from the ``guitar_genre`` join table.
    """

    guitar: Guitar
    offer: Offer
    genre_fit: Dict[str, int] = field(default_factory=dict)

    @property
    def price(self) -> float:
        return self.offer.price

    @property
    def country_code(self) -> str:
        return self.offer.country_code

    @property
    def name(self) -> str:
        return self.guitar.name


@dataclass(frozen=True)
class BuyerLimits:
    """The hard limits, taken from the buyer's answers.

    A hard limit removes a guitar from consideration entirely.  Weight is
    deliberately absent: too many catalogue entries never publish one, so
    filtering on it would silently delete good guitars.  It is scored
    instead.
    """

    budget_max: float
    handedness: str          # "right" or "left"
    country_code: str
    string_count: int = 6
    tuning: str = "e_standard"


@dataclass(frozen=True)
class BuyerPreferences:
    """The soft signals: what the buyer wants, rather than what they need.

    Unlike a hard limit, nothing here removes a guitar -- these only move
    it up or down the ranking.
    """

    genres: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class Reason:
    """One sentence explaining part of a guitar's position in the ranking.

    NFR-17: the number the engine ranked by and the sentence the buyer
    reads are produced together, here, so the application cannot explain
    one thing and rank by another.
    """

    code: str                # "genre_fit", "budget_fit"
    text: str                # what the buyer reads
    contribution: float      # how much this moved the score


@dataclass(frozen=True)
class ScoredCandidate:
    """A candidate with its score and the reasons for it."""

    candidate: Candidate
    score: float
    reasons: List[Reason]

    @property
    def name(self) -> str:
        return self.candidate.name


@dataclass(frozen=True)
class NearMiss:
    """A guitar that failed exactly one hard limit.

    Shown when nothing passes every limit, so the buyer gets "this one is
    40 euro over budget" instead of an empty screen (UC-1).
    """

    candidate: Candidate
    failed_limit: str


# The lowest scale length, in inches, that will hold each tuning at
# sensible string tension.  Kept as data rather than a chain of ifs, so the
# rule can be corrected without touching the function that reads it.
#
# A tuning absent from this mapping has no minimum.
MIN_SCALE_FOR_TUNING = {
    "drop_c": 25.5,
    "c_standard": 25.5,
    "drop_b": 26.5,
    "b_standard": 26.5,
}
