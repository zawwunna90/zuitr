"""The recommendation engine: the one entry point the web layer calls.

It does four things in order:

    1. ask the repository for every candidate that can reach the buyer
    2. drop the ones that break a hard limit          (filters.py)
    3. score and order what is left                   (scoring.py)
    4. if nothing survived, gather the near misses    (UC-1)

Nothing here opens a database connection or knows what HTTP is. It is
handed a CatalogueRepository and returns a Recommendation; the Flask
route turns that into JSON, and the tests hand it a list in memory.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import List, Optional

from .filters import apply_hard_limits, near_misses
from .models import BuyerLimits, BuyerPreferences, NearMiss, ScoredCandidate
from .scoring import rank

# FR-21: show up to this many. Fewer is fine -- the buyer is better served
# by two good answers than by three padded with a bad one.
DEFAULT_SHORTLIST_SIZE = 3


@dataclass(frozen=True)
class Recommendation:
    """What one run of the engine produced.

    The counts and the duration are kept because the evaluation chapter
    needs to state what the system actually did: how much of the
    catalogue survived the limits, and how long NFR-1 took.
    """

    shortlist: List[ScoredCandidate] = field(default_factory=list)
    near_misses: List[NearMiss] = field(default_factory=list)
    candidates_before_filters: int = 0
    candidates_after_filters: int = 0
    duration_ms: int = 0
    shortfall_reason: Optional[str] = None

    @property
    def is_empty(self) -> bool:
        return not self.shortlist


class RecommendationEngine:
    """Turns a buyer's answers into an ordered, explained shortlist."""

    def __init__(self, repository, shortlist_size: int = DEFAULT_SHORTLIST_SIZE) -> None:
        self._repository = repository
        self._shortlist_size = shortlist_size

    def recommend(
        self,
        limits: BuyerLimits,
        preferences: BuyerPreferences,
    ) -> Recommendation:
        started = time.perf_counter()

        candidates = self._repository.candidates_for_country(limits.country_code)
        survivors = apply_hard_limits(candidates, limits)
        shortlist = rank(survivors, limits, preferences)[: self._shortlist_size]

        misses: List[NearMiss] = []
        shortfall: Optional[str] = None

        if not shortlist:
            # UC-1: an empty screen tells the buyer nothing. Show what
            # came closest and name the single limit that stopped it.
            misses = near_misses(candidates, limits)
            shortfall = self._shortfall_reason(candidates, misses)
        elif len(shortlist) < self._shortlist_size:
            # FR-21: fewer than asked for is not a failure, but the screen
            # should say why rather than look broken.
            shortfall = (
                f"Only {len(shortlist)} of the guitars we stock in "
                f"{limits.country_code.upper()} match your answers."
            )

        elapsed_ms = int((time.perf_counter() - started) * 1000)

        return Recommendation(
            shortlist=shortlist,
            near_misses=misses,
            candidates_before_filters=len(candidates),
            candidates_after_filters=len(survivors),
            duration_ms=elapsed_ms,
            shortfall_reason=shortfall,
        )

    @staticmethod
    def _shortfall_reason(candidates, misses) -> str:
        """Say why the shortlist is empty, in the buyer's terms."""
        if not candidates:
            return "We do not stock any guitars in your country yet."
        if not misses:
            return (
                "Nothing in stock matches your answers, and nothing comes "
                "close enough to suggest. Try raising your budget."
            )
        limits_hit = sorted({m.failed_limit for m in misses})
        readable = {
            "budget": "your budget",
            "handedness": "which hand you play with",
            "delivery": "where you are",
            "strings": "the number of strings",
            "scale": "the tuning you want",
        }
        named = ", ".join(readable.get(code, code) for code in limits_hit)
        return f"Nothing matched every answer. These came closest, held back by {named}."
