"""An in-memory CatalogueRepository, for tests that need no database.

Because the engine depends on the interface rather than on psycopg, this
class is a complete substitute: tests using it exercise the real engine
code, not a simplified copy of it.
"""

from __future__ import annotations

from typing import List, Dict

from fake_catalogue import SAMPLE_CATALOGUE
from zuitr.domain.models import Candidate, Factor
from zuitr.repository.base import CatalogueRepository


class InMemoryCatalogueRepository(CatalogueRepository):
    def __init__(self, candidates: List[Candidate] | None = None) -> None:
        self._candidates = list(
            SAMPLE_CATALOGUE if candidates is None else candidates
        )

    def candidates_for_country(self, country_code: str) -> List[Candidate]:
        return [
            c for c in self._candidates
            if c.country_code.upper() == country_code.upper()
        ]

    def genre_codes(self) -> List[str]:
        codes = set()
        for candidate in self._candidates:
            codes.update(candidate.genre_fit)
        return sorted(codes)
