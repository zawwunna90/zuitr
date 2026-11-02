"""Tests for the repository interface, using the in-memory implementation.

These run anywhere: no database, no psycopg. The PostgreSQL tests live in
test_repository_postgres.py, which skips itself when there is no database
to talk to -- kept in a separate file because a module-level skip would
otherwise take these with it.
"""

from __future__ import annotations

from fake_catalogue import candidate
from fake_repository import InMemoryCatalogueRepository
from zuitr.repository.base import CatalogueRepository


def test_the_fake_satisfies_the_interface():
    """Instantiating an ABC subclass with a missing method raises TypeError."""
    assert isinstance(InMemoryCatalogueRepository(), CatalogueRepository)


def test_only_offers_in_the_asked_country_come_back():
    repo = InMemoryCatalogueRepository([
        candidate(country="IE", model="Irish"),
        candidate(country="GB", model="British"),
    ])
    assert [c.guitar.model for c in repo.candidates_for_country("IE")] == ["Irish"]


def test_the_country_argument_is_not_case_sensitive():
    repo = InMemoryCatalogueRepository([candidate(country="IE", model="Irish")])
    assert len(repo.candidates_for_country("ie")) == 1


def test_a_country_with_no_offers_gives_an_empty_list():
    repo = InMemoryCatalogueRepository([candidate(country="IE")])
    assert repo.candidates_for_country("FR") == []


def test_genre_codes_are_collected_from_the_catalogue():
    repo = InMemoryCatalogueRepository([
        candidate(genre_fit={"metal": 90, "rock": 60}),
        candidate(genre_fit={"blues": 70}),
    ])
    assert repo.genre_codes() == ["blues", "metal", "rock"]
