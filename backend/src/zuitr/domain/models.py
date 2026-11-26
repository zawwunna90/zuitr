from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional


# data class for guitar - one instrument's specification.

# Price is intentionally absent: the same guitar costs different amounts
# in different shops and countries, so price belongs to Offer. This is because 
# the price is not a property of the guitar, but of the offer.

@dataclass(frozen=True)
class Guitar:

    guitar_id: int
    brand: str
    model: str
    handedness: str    # right, left or both
    string_count: int
    scale_length_in: float
    is_multiscale: bool   # true or false
    body_shape: str
    pickup_layout: str
    pickup_output: str   # low, medium, high
    pickup_active: bool
    bridge_type: str
    neck_joint: str
    fret_count: int
    weight_kg: Optional[float] = None
    image_url: Optional[str] = None
    source_url: Optional[str] = None
    spec_checked_at: Optional[date] = None
    pickup_type: Optional[str] = None     # single_coil, humbucker, p90, mixed
    body_type: Optional[str] = None       # solid, semi_hollow
    body_material: Optional[str] = None   

    @property
    def name(self) -> str:
        return f"{self.brand} {self.model}"


# dataclass for offer - one shop's price for one guitar in one country.

@dataclass(frozen=True)
class Offer:

    offer_id: int
    retailer: str
    country_code: str
    price: float
    currency_code: str = "EUR"
    product_url: str = ""
    in_stock: bool = True
    price_checked_at: Optional[date] = None


# dataclass for candidate - a guitar paired with the offer being considered for this buyer.

# The engine always works on candidates, never on bare guitars: a guitar with no offer in the buyer's country cannot be recommended at all.
# 'genre_fit' maps a genre code to how well this guitar suits it, 0-100.  It comes from the 'guitar_genre' join table.

@dataclass(frozen=True)
class Candidate:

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

# dataclass for buyerLimits - the hard limits, taken from the buyer's answers.

# A hard limit removes a guitar from consideration entirely.  Weight is deliberately absent: too many catalogue entries never publish one, 
# so filtering on it would silently delete good guitars.  It is scored instead.

@dataclass(frozen=True)
class BuyerLimits:

    budget_max: float
    handedness: str    # "right" or "left"
    country_code: str
    string_count: int = 6
    tuning: str = "e_standard"

#dataclass for buyerPreferences - the soft signals: what the buyer wants, rather than what they need.

# Unlike a hard limit, nothing here removes a guitar -- these only move it up or down the ranking.

@dataclass(frozen=True)
class BuyerPreferences:

    genres: List[str] = field(default_factory=list)

# dataclass for factor - one reason an answer favours a guitar.

# Mirrors one row of option_factor: an attribute, the value the answer prefers, how much a match is worth, and the sentence that says why. 
# The weight and the explanation travel together in one object, exactly as they sit together in one database row. 
# Nothing downstream can get hold of the number without the sentence also being to hand -- which is what makes it impossible to rank by one thing and explain another.
# The data_type is the attribute.data_type: how to read target_value.

@dataclass(frozen=True)
class Factor:

    attribute: str          
    target_value: str  # always text
    weight: int
    rank: int
    explanation: str
    is_disputed: bool = False
    data_type: str = "text"   # attribute.data_type: how to read target_value

# dataclass for reason - one sentence explaining part of a guitar's position in the ranking.

# NFR-17: the number the engine ranked by and the sentence the buyer reads are produced together, here, 
# so the application cannot explain one thing and rank by another.

@dataclass(frozen=True)
class Reason:

    code: str    # "genre_fit", "budget_fit"
    text: str    # what the buyer reads
    contribution: float    # how much this moved the score

# dataclass for scoredCandidate - a candidate with its score and the reasons for it.

@dataclass(frozen=True)
class ScoredCandidate:

    candidate: Candidate
    score: float
    reasons: List[Reason]

    @property
    def name(self) -> str:
        return self.candidate.name

# dataclass for near miss - a guitar that failed exactly one hard limit.
# Shown when nothing passes every limit, so the buyer gets "this one is 40 euro over budget" instead of an empty screen (UC-1). This is to avoid an empty screen.

@dataclass(frozen=True)
class NearMiss:

    candidate: Candidate
    failed_limit: str


# The lowest scale length, in inches, that will hold each tuning at sensible string tension.  
# Kept as data rather than a chain of ifs, so the rule can be corrected without touching the function that reads it.
# A tuning absent from this mapping has no minimum.

MIN_SCALE_FOR_TUNING = {
    "drop_c": 25.5,
    "c_standard": 25.5,
    "drop_b": 26.5,
    "b_standard": 26.5,
}
