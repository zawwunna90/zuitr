"""PostgreSQL implementation of :class:`CatalogueRepository`.

Every value reaching SQL goes through a placeholder -- ``%(name)s`` -- and
is passed to ``execute`` as a parameter, never formatted into the query
text (NFR-6). psycopg sends the statement and the values separately, so a
country code of ``'IE'; DROP TABLE guitar; --`` arrives as a country code
that matches nothing, not as a second statement.
"""

from __future__ import annotations

from typing import Dict, List

import psycopg
from psycopg.rows import dict_row

from ..config import DatabaseConfig
from ..domain.models import Candidate, Factor, Guitar, Offer
from .base import CatalogueRepository

# Two queries rather than one: joining guitar_genre here would repeat
# every guitar row once per genre, and the assembly would have to undo it.
_CANDIDATES_SQL = """
    SELECT g.guitar_id, g.brand, g.model, g.handedness, g.string_count,
           g.neck_scale_length_inches, g.is_multiscale, g.body_shape,
           g.pickup_layout, g.pickup_output, g.pickup_active,
           g.bridge_type, g.neck_joint, g.fret_count, g.weight_kg,
           g.image_url, g.source_url, g.spec_checked_at,
           o.offer_id, o.price, o.currency_code, o.country_code,
           o.product_url, o.in_stock, o.price_checked_at,
           r.name AS retailer
    FROM offer o
    JOIN guitar   g ON g.guitar_id   = o.guitar_id
    JOIN retailer r ON r.retailer_id = o.retailer_id
    WHERE o.country_code = %(country)s
      AND o.in_stock IS TRUE
    ORDER BY g.guitar_id
"""

_GENRE_FIT_SQL = """
    SELECT gg.guitar_id, ge.code, gg.fit_score
    FROM guitar_genre gg
    JOIN genre ge ON ge.genre_id = gg.genre_id
    WHERE gg.guitar_id = ANY(%(guitar_ids)s)
"""

_GENRE_CODES_SQL = "SELECT code FROM genre ORDER BY genre_id"

# Factors for the genres the buyer chose
_FACTORS_SQL = """
    SELECT o.option_value AS genre,
           a.code         AS attribute,
           a.data_type,
           f.target_value, f.weight, f.rank, f.explanation, f.is_disputed
    FROM option_factor f
    JOIN option    o ON o.option_id    = f.option_id
    JOIN question  q ON q.question_id  = o.question_id
    JOIN attribute a ON a.attribute_id = f.attribute_id
    WHERE q.code = 'S3'
      AND o.option_value = ANY(%(genres)s)
    ORDER BY o.option_value, f.rank
"""


class PostgresCatalogueRepository(CatalogueRepository):
    """Reads the catalogue over a psycopg connection."""

    def __init__(self, config: DatabaseConfig | None = None) -> None:
        self._config = config or DatabaseConfig()

    def _connect(self):
        return psycopg.connect(self._config.conninfo, row_factory=dict_row)

    def candidates_for_country(self, country_code: str) -> List[Candidate]:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(_CANDIDATES_SQL, {"country": country_code.upper()})
            rows = cur.fetchall()
            if not rows:
                return []

            guitar_ids = [row["guitar_id"] for row in rows]
            cur.execute(_GENRE_FIT_SQL, {"guitar_ids": guitar_ids})
            fits: dict[int, dict[str, int]] = {}
            for fit in cur.fetchall():
                fits.setdefault(fit["guitar_id"], {})[fit["code"]] = fit["fit_score"]

        return [self._to_candidate(row, fits.get(row["guitar_id"], {})) for row in rows]

    def genre_codes(self) -> List[str]:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(_GENRE_CODES_SQL)
            return [row["code"] for row in cur.fetchall()]

# Every requested genre starts with an empty list, so a genre that
# has no rows in the database still appears as a key. 
    def factors_for_genres(self, genres: List[str]) -> Dict[str, List[Factor]]:

        result: Dict[str, List[Factor]] = {g: [] for g in genres}
        if not genres:
            return result

        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(_FACTORS_SQL, {"genres": list(genres)})
            for row in cur.fetchall():
                result[row["genre"]].append(Factor(
                    attribute=row["attribute"],
                    target_value=row["target_value"],
                    weight=row["weight"],
                    rank=row["rank"],
                    explanation=row["explanation"] or "",
                    is_disputed=row["is_disputed"],
                    data_type=row["data_type"],
                ))
        return result

    @staticmethod
    def _to_candidate(row: dict, genre_fit: dict) -> Candidate:
        """Turn one joined row into the domain types.

        This is the only place that knows column names. Everything past
        it works on Guitar, Offer and Candidate, so a schema rename
        touches this method and nothing else.
        """
        guitar = Guitar(
            guitar_id=row["guitar_id"],
            brand=row["brand"],
            model=row["model"],
            handedness=row["handedness"],
            string_count=row["string_count"],
            scale_length_in=float(row["neck_scale_length_inches"]),
            is_multiscale=row["is_multiscale"],
            body_shape=row["body_shape"],
            pickup_layout=row["pickup_layout"],
            pickup_output=row["pickup_output"],
            pickup_active=row["pickup_active"],
            bridge_type=row["bridge_type"],
            neck_joint=row["neck_joint"],
            fret_count=row["fret_count"],
            weight_kg=float(row["weight_kg"]) if row["weight_kg"] is not None else None,
            image_url=row["image_url"],
            source_url=row["source_url"],
            spec_checked_at=row["spec_checked_at"],
        )
        offer = Offer(
            offer_id=row["offer_id"],
            retailer=row["retailer"],
            country_code=row["country_code"],
            price=float(row["price"]),
            currency_code=row["currency_code"],
            product_url=row["product_url"],
            in_stock=row["in_stock"],
            price_checked_at=row["price_checked_at"],
        )
        return Candidate(guitar=guitar, offer=offer, genre_fit=genre_fit)
