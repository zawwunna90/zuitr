"""The interface the engine reads the catalogue through.

The engine never imports psycopg and never sees SQL. It is handed
something that satisfies this interface and calls methods on it, so the
same engine runs against PostgreSQL in the application and against an
in-memory list in the tests.

That inversion is the reason the 30 filter tests need no database: the
dependency points from the concrete implementation towards this
abstraction, not the other way round.

In Java this would be an interface; ``ABC`` with ``@abstractmethod`` is
Python's nearest equivalent -- instantiating a subclass that has not
implemented every abstract method raises TypeError.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from ..domain.models import Candidate


class CatalogueRepository(ABC):
    """Read access to guitars, their offers and their genre fits."""

    @abstractmethod
    def candidates_for_country(self, country_code: str) -> List[Candidate]:
        """Every in-stock offer that can reach this country, as candidates.

        Only the country is pushed into the query. The remaining four hard
        limits are applied in the engine, so the rules live in one place
        and stay unit testable.

        The catalogue is small enough that this is the right trade now.
        When it is not, price moves into the query as well, and this
        method gains a budget argument -- at which point the engine's own
        budget check becomes a safety net rather than the only guard.
        """

    @abstractmethod
    def genre_codes(self) -> List[str]:
        """Every genre code the catalogue knows about.

        The questionnaire reads its options from here, so it cannot offer
        a style no guitar has been rated for.
        """
