"""Integration tests for the PostgreSQL repository.

These need a seeded database. When there is not one -- or psycopg is not
installed -- the whole module skips, so `pytest` still passes elsewhere.
A skip announces itself in the output; a silently absent test does not.

    ./postgres/rebuild.sh && cd backend && python3 -m pytest
"""

from __future__ import annotations

import pytest

psycopg = pytest.importorskip("psycopg", reason="psycopg is not installed")

from zuitr.config import DatabaseConfig                            # noqa: E402
from zuitr.repository.postgres import PostgresCatalogueRepository  # noqa: E402


@pytest.fixture(scope="module")
def repo() -> PostgresCatalogueRepository:
    config = DatabaseConfig()
    try:
        with psycopg.connect(config.conninfo, connect_timeout=3):
            pass
    except Exception as exc:                                       # noqa: BLE001
        pytest.skip(f"no database at {config.host}:{config.port} -- {exc}")
    return PostgresCatalogueRepository(config)

# test case 108,
def test_the_irish_catalogue_has_the_seeded_guitars(repo):
    models = {c.guitar.model for c in repo.candidates_for_country("IE")}
    assert "RG421EX" in models
    assert "Pacifica 112V" in models

# test case 109,
def test_every_candidate_carries_a_price_and_a_retailer(repo):
    for c in repo.candidates_for_country("IE"):
        assert c.price > 0
        assert c.offer.retailer

# test case 110,
def test_every_candidate_carries_its_provenance(repo):
    """The catalogue requirement: every row says where it came from."""
    for c in repo.candidates_for_country("IE"):
        assert c.guitar.source_url
        assert c.guitar.spec_checked_at is not None

# test case 111,
def test_genre_fits_are_attached_to_their_guitar(repo):
    by_model = {c.guitar.model: c for c in repo.candidates_for_country("IE")}
    assert by_model["RG421EX"].genre_fit["metal"] == 90
    assert by_model["Pacifica 112V"].genre_fit["metal"] == 45

# test case 112,
def test_the_seeded_genres_come_back(repo):
    assert set(repo.genre_codes()) >= {"metal", "rock", "blues"}

# test case 113,
def test_a_country_we_do_not_stock_gives_an_empty_list(repo):
    assert repo.candidates_for_country("FR") == []

# test case 114,
def test_a_hostile_country_code_is_a_parameter_not_a_statement(repo):
    """NFR-6: the value is sent separately from the SQL text."""
    assert repo.candidates_for_country("IE'; DROP TABLE guitar; --") == []
    assert repo.candidates_for_country("IE")        # the table is still there
