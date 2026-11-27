# In memory catalouge repository, for test which don't need the database.
# because engine depends on the interface instead of psycopg, and this class is a completely substituteable

from __future__ import annotations

from typing import List, Dict

from fake_catalogue import SAMPLE_CATALOGUE
from zuitr.domain.models import Candidate, Factor
from zuitr.repository.base import CatalogueRepository


class InMemoryCatalogueRepository(CatalogueRepository):
    def __init__(self, 
        candidates: List[Candidate] | None = None, 
        factors: Dict[str, List[Factor]] | None = None,
        ) -> None:
        self._candidates = list(
            SAMPLE_CATALOGUE if candidates is None else candidates
        )
        self._factors = factors or {}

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

    def factors_for_genres(self, genres: List[str]) -> Dict[str, List[Factor]]:
        return {
            g: sorted(self._factors.get(g, []), key=lambda f: f.rank)
            for g in genres
        } # dict comparison  