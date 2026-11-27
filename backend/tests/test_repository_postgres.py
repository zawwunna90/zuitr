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
    # The catalogue requirement: every row says where it came from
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
    # NFR-6: the value is sent separately from the SQL text
    assert repo.candidates_for_country("IE'; DROP TABLE guitar; --") == []
    assert repo.candidates_for_country("IE")        # the table is still there

# test case 129, 
def test_metal_factors_come_back_in_rank_order(repo):
    metal = repo.factors_for_genres(["metal"])["metal"]
    assert [f.rank for f in metal] == [1, 2, 3, 4, 5]
    assert metal[0].attribute == "pickup_output"
    assert metal[0].weight == 30

# test case 130,
def test_the_disputed_flag_survives_the_round_trip(repo):
    metal = repo.factors_for_genres(["metal"])["metal"]
    wood = next(f for f in metal if f.attribute == "body_material")
    assert wood.is_disputed is True

# test case 131,
def test_the_data_type_comes_from_the_attribute_table(repo):
    # fret_count's target is the text '24'; data_type says to read it as a number
    metal = repo.factors_for_genres(["metal"])["metal"]
    frets = next(f for f in metal if f.attribute == "fret_count")
    assert frets.target_value == "24"
    assert frets.data_type == "number"

# test case 132,
def test_a_seeded_genre_with_no_factors_is_an_empty_list_not_a_missing_key(repo):
    # Jazz exists as a genre but has no factor rows yet
    assert repo.factors_for_genres(["jazz"]) == {"jazz": []}


