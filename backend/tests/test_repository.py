
# Using in-memory implementaion for test the repo interface.
# testing do not required database and psycopg. postgres test stay inside of test_repository_postgres.py file which skip itself where there is no database to communicate to

from __future__ import annotations

from fake_catalogue import candidate
from fake_repository import InMemoryCatalogueRepository
from zuitr.repository.base import CatalogueRepository
from zuitr.domain.models import Factor

# test case 103,
def test_the_fake_satisfies_the_interface():
    """Instantiating an ABC subclass with a missing method raises TypeError."""
    assert isinstance(InMemoryCatalogueRepository(), CatalogueRepository)

# test case 104,
def test_only_offers_in_the_asked_country_come_back():
    repo = InMemoryCatalogueRepository([
        candidate(country="IE", model="Irish"),
        candidate(country="GB", model="British"),
    ])
    assert [c.guitar.model for c in repo.candidates_for_country("IE")] == ["Irish"]

# test case 105,
def test_the_country_argument_is_not_case_sensitive():
    repo = InMemoryCatalogueRepository([candidate(country="IE", model="Irish")])
    assert len(repo.candidates_for_country("ie")) == 1

# test case 106,
def test_a_country_with_no_offers_gives_an_empty_list():
    repo = InMemoryCatalogueRepository([candidate(country="IE")])
    assert repo.candidates_for_country("FR") == []

# test case 107,
def test_genre_codes_are_collected_from_the_catalogue():
    repo = InMemoryCatalogueRepository([
        candidate(genre_fit={"metal": 90, "rock": 60}),
        candidate(genre_fit={"blues": 70}),
    ])
    assert repo.genre_codes() == ["blues", "metal", "rock"]

### User Story 2, three test cases for option factor

# test case 126, factors come back in the order the panel shows them
def test_factors_for_a_genre_come_back_in_rank_order():
    repo = InMemoryCatalogueRepository([], factors={"metal": [
        Factor("fret_count", "24", 10, 2, "Two full octaves."),
        Factor("pickup_output", "high", 30, 1, "Stays defined under distortion."),
    ]})
    ranks = [f.rank for f in repo.factors_for_genres(["metal"])["metal"]]
    assert ranks == [1, 2]


# test case 127, a genre with no factors is an empty list, not a missing key
def test_a_genre_with_no_factors_gives_an_empty_list():
    repo = InMemoryCatalogueRepository([], factors={})
    assert repo.factors_for_genres(["jazz"]) == {"jazz": []}


# test case 128, asking for two genres returns both
def test_every_requested_genre_appears_as_a_key():
    repo = InMemoryCatalogueRepository([], factors={
        "metal": [Factor("pickup_output", "high", 30, 1, "x")],
    })
    assert set(repo.factors_for_genres(["metal", "blues"])) == {"metal", "blues"}