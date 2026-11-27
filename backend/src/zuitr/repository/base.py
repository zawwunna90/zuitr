# The interface that the engine reads the catalogue through. The engine never import psycopg and not see database.
# It is handed the thing that satisfy this interface and calls this methods on it.
# So the same engine runs against PSQL in application. And against an in-memory list in the tests.

# the 30 filter tests do not need database by the reason of that inversion, the dependency point from the implementation toward this
# abstraction method. not other way around. 

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from ..domain.models import Candidate, Factor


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

    @abstractmethod
    def factors_for_genres(self, genres: List[str]) -> Dict[str, List[Factor]]:
        """The scoring factors for each genre the buyer chose.

        The engine reads this to know which rules to apply when scoring a
        candidate's genre fit.

        The genres are the keys, the factors are the values.

        Asked for once per recommendation, not once per guitar: the factors
        depend on what the buyer plays, not on which guitar is being scored.
        """
        