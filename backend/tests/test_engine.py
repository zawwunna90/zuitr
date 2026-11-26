# Tests for the engine, end to end over an in-memory catalogue.

from __future__ import annotations

import pytest

from fake_catalogue import candidate
from fake_repository import InMemoryCatalogueRepository
from zuitr.domain.engine import RecommendationEngine
from zuitr.domain.models import BuyerLimits, BuyerPreferences


@pytest.fixture
def limits() -> BuyerLimits:
    return BuyerLimits(
        budget_max=500.0, handedness="right", country_code="IE", string_count=6
    )


@pytest.fixture
def metal() -> BuyerPreferences:
    return BuyerPreferences(genres=["metal"])


@pytest.fixture
def catalogue():
    """Stands in for the seeded database, with the same shape of data."""
    return [
        candidate(price=389.0, model="RG421EX", genre_fit={"metal": 90, "blues": 35}),
        candidate(price=298.0, model="Pacifica 112V", genre_fit={"metal": 45, "blues": 75}),
        candidate(price=399.0, model="CV 60s Strat", genre_fit={"metal": 25, "blues": 90}),
        candidate(price=595.0, model="LP Standard 60s", genre_fit={"metal": 60, "blues": 85}),
        candidate(price=159.0, model="TE-52 LH", handedness="left", genre_fit={"metal": 20}),
        candidate(price=308.0, model="GRG7221QA", string_count=7, genre_fit={"metal": 85}),
    ]


def engine_for(catalogue, size=3):
    return RecommendationEngine(InMemoryCatalogueRepository(catalogue), shortlist_size=size)


# --- the story 1 acceptance case -------------------------------------

# test case 52,
def test_a_metal_buyer_with_500_euro_gets_the_right_three(catalogue, limits, metal):
    """As a beginner, I answer questions about genre and budget so that I
    only see guitars I can afford."""
    result = engine_for(catalogue).recommend(limits, metal)
    assert [s.candidate.guitar.model for s in result.shortlist] == [
        "RG421EX", "Pacifica 112V", "CV 60s Strat",
    ]

# test case 53,
def test_nothing_over_the_budget_is_shown(catalogue, limits, metal):
    result = engine_for(catalogue).recommend(limits, metal)
    assert all(s.candidate.price <= 500.0 for s in result.shortlist)
    assert "LP Standard 60s" not in [s.candidate.guitar.model for s in result.shortlist]

# test case 54,
def test_the_left_handed_guitar_is_not_offered_to_a_right_handed_buyer(
    catalogue, limits, metal
):
    result = engine_for(catalogue).recommend(limits, metal)
    assert "TE-52 LH" not in [s.candidate.guitar.model for s in result.shortlist]

# test case 55,
def test_a_left_handed_buyer_gets_the_left_handed_guitar(catalogue, metal):
    lefty = BuyerLimits(budget_max=500.0, handedness="left", country_code="IE")
    result = engine_for(catalogue).recommend(lefty, metal)
    assert [s.candidate.guitar.model for s in result.shortlist] == ["TE-52 LH"]

# test case 56,
def test_the_seven_string_is_not_offered_to_a_six_string_buyer(catalogue, limits, metal):
    result = engine_for(catalogue).recommend(limits, metal)
    assert "GRG7221QA" not in [s.candidate.guitar.model for s in result.shortlist]

# test case 57,
def test_changing_the_genre_changes_the_order(catalogue, limits):
    """The same catalogue, a different answer, a different shortlist."""
    blues = engine_for(catalogue).recommend(limits, BuyerPreferences(genres=["blues"]))
    assert blues.shortlist[0].candidate.guitar.model == "CV 60s Strat"


# --- every answer carries its reasons --------------------------------
# test case 58,
def test_every_recommendation_explains_itself(catalogue, limits, metal):
    result = engine_for(catalogue).recommend(limits, metal)
    for scored in result.shortlist:
        assert scored.reasons
        assert all(r.text for r in scored.reasons)


# --- counts and timing -----------------------------------------------
# test case 59,
def test_the_run_records_how_much_of_the_catalogue_survived(catalogue, limits, metal):
    result = engine_for(catalogue).recommend(limits, metal)
    assert result.candidates_before_filters == 6
    assert result.candidates_after_filters == 3

# test case 60,
def test_the_run_records_its_duration(catalogue, limits, metal):
    """NFR-1 needs a measured number, not an estimate."""
    result = engine_for(catalogue).recommend(limits, metal)
    assert result.duration_ms >= 0

# test case 61,
def test_the_shortlist_is_capped_at_the_requested_size(catalogue, limits):
    result = engine_for(catalogue, size=2).recommend(limits, BuyerPreferences())
    assert len(result.shortlist) == 2


# --- the empty and thin cases (UC-1) ---------------------------------
# test case 62,
def test_a_budget_nothing_meets_falls_back_to_near_misses(catalogue, metal):
    broke = BuyerLimits(budget_max=100.0, handedness="right", country_code="IE")
    result = engine_for(catalogue).recommend(broke, metal)
    assert result.is_empty
    assert result.near_misses
    assert "budget" in result.shortfall_reason

# test case 63,
def test_the_near_miss_names_the_limit_that_stopped_it(catalogue, metal):
    broke = BuyerLimits(budget_max=100.0, handedness="right", country_code="IE")
    result = engine_for(catalogue).recommend(broke, metal)
    assert all(m.failed_limit for m in result.near_misses)

# test case 64,
def test_a_country_we_do_not_stock_says_so(catalogue, metal):
    elsewhere = BuyerLimits(budget_max=500.0, handedness="right", country_code="FR")
    result = engine_for(catalogue).recommend(elsewhere, metal)
    assert result.is_empty
    assert "country" in result.shortfall_reason

# test case 65,
def test_fewer_results_than_asked_for_is_explained_not_padded(catalogue, metal):
    lefty = BuyerLimits(budget_max=500.0, handedness="left", country_code="IE")
    result = engine_for(catalogue).recommend(lefty, metal)
    assert len(result.shortlist) == 1
    assert result.shortfall_reason is not None

# test case 66,
def test_an_empty_catalogue_does_not_raise(limits, metal):
    result = engine_for([]).recommend(limits, metal)
    assert result.is_empty
    assert result.shortlist == []
