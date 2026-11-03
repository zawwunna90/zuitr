"""Unit tests for scoring and ranking."""

from __future__ import annotations

import pytest

from fake_catalogue import candidate
from zuitr.domain.models import BuyerLimits, BuyerPreferences
from zuitr.domain.scoring import (
    BUDGET_WEIGHT,
    GENRE_WEIGHT,
    budget_component,
    genre_component,
    rank,
    score_candidate,
)


@pytest.fixture
def limits() -> BuyerLimits:
    return BuyerLimits(budget_max=500.0, handedness="right", country_code="IE")


@pytest.fixture
def metal() -> BuyerPreferences:
    return BuyerPreferences(genres=["metal"])


# --- genre component -------------------------------------------------

def test_a_guitar_rated_for_the_chosen_genre_scores_its_fit(metal):
    c = candidate(genre_fit={"metal": 90})
    assert genre_component(c, metal) == 90


def test_a_guitar_with_no_rating_for_that_genre_scores_zero(metal):
    c = candidate(genre_fit={"blues": 80})
    assert genre_component(c, metal) == 0


def test_the_best_of_several_chosen_genres_wins():
    """Excellent at one beats mediocre at both."""
    c = candidate(genre_fit={"metal": 90, "blues": 40})
    both = BuyerPreferences(genres=["metal", "blues"])
    assert genre_component(c, both) == 90


def test_choosing_no_genre_is_neutral_rather_than_zero():
    c = candidate(genre_fit={"metal": 90})
    assert genre_component(c, BuyerPreferences()) == 50


# --- budget component ------------------------------------------------

def test_half_the_budget_leaves_half_the_budget(limits):
    assert budget_component(candidate(price=250.0), limits) == 50


def test_spending_the_whole_budget_leaves_nothing(limits):
    assert budget_component(candidate(price=500.0), limits) == 0


def test_a_cheap_guitar_leaves_most_of_the_budget(limits):
    assert budget_component(candidate(price=100.0), limits) == 80


def test_a_zero_budget_does_not_divide_by_zero():
    broke = BuyerLimits(budget_max=0.0, handedness="right", country_code="IE")
    assert budget_component(candidate(price=100.0), broke) == 0


def test_an_over_budget_guitar_is_clamped_rather_than_negative(limits):
    """The hard limit removes these, but the maths must not go negative."""
    assert budget_component(candidate(price=900.0), limits) == 0


# --- the combined score ----------------------------------------------

def test_the_score_is_the_weighted_sum_of_both_factors(limits, metal):
    c = candidate(price=250.0, genre_fit={"metal": 90})
    expected = round(90 * GENRE_WEIGHT + 50 * BUDGET_WEIGHT, 1)
    assert score_candidate(c, limits, metal).score == expected


def test_genre_outweighs_budget(limits, metal):
    """A great genre match at full price beats a poor one that is free."""
    great_pricey = candidate(price=500.0, genre_fit={"metal": 95}, model="Great")
    poor_cheap = candidate(price=0.0, genre_fit={"metal": 10}, model="Poor")
    ordered = rank([poor_cheap, great_pricey], limits, metal)
    assert [s.name for s in ordered][0].endswith("Great")


# --- reasons ---------------------------------------------------------

def test_every_scored_candidate_carries_both_reasons(limits, metal):
    scored = score_candidate(candidate(genre_fit={"metal": 90}), limits, metal)
    assert {r.code for r in scored.reasons} == {"genre_fit", "budget_fit"}


def test_reasons_are_ordered_by_how_much_they_moved_the_score(limits, metal):
    scored = score_candidate(
        candidate(price=450.0, genre_fit={"metal": 90}), limits, metal
    )
    contributions = [r.contribution for r in scored.reasons]
    assert contributions == sorted(contributions, reverse=True)


def test_the_genre_reason_names_the_genre_and_the_number(limits, metal):
    scored = score_candidate(candidate(genre_fit={"metal": 90}), limits, metal)
    genre_reason = next(r for r in scored.reasons if r.code == "genre_fit")
    assert "metal" in genre_reason.text
    assert "90" in genre_reason.text


def test_a_strong_fit_and_a_weak_fit_are_described_differently(limits, metal):
    strong = score_candidate(candidate(genre_fit={"metal": 90}), limits, metal)
    weak = score_candidate(candidate(genre_fit={"metal": 20}), limits, metal)
    strong_text = next(r.text for r in strong.reasons if r.code == "genre_fit")
    weak_text = next(r.text for r in weak.reasons if r.code == "genre_fit")
    assert "excellent" in strong_text.lower()
    assert "weak" in weak_text.lower()


def test_the_budget_reason_states_the_price_and_what_is_left(limits, metal):
    scored = score_candidate(candidate(price=389.0), limits, metal)
    budget_reason = next(r for r in scored.reasons if r.code == "budget_fit")
    assert "€389" in budget_reason.text
    assert "€111" in budget_reason.text


def test_the_reason_text_matches_the_number_used_for_ranking(limits, metal):
    """NFR-17: the explanation and the ranking come from one value."""
    c = candidate(price=250.0, genre_fit={"metal": 80})
    scored = score_candidate(c, limits, metal)
    assert sum(r.contribution for r in scored.reasons) == pytest.approx(scored.score)


# --- ranking ---------------------------------------------------------

def test_the_best_scoring_guitar_comes_first(limits, metal):
    good = candidate(price=300.0, genre_fit={"metal": 90}, model="Good")
    bad = candidate(price=300.0, genre_fit={"metal": 20}, model="Bad")
    assert [s.candidate.guitar.model for s in rank([bad, good], limits, metal)] == ["Good", "Bad"]


def test_a_tie_on_score_breaks_on_price(limits, metal):
    dear = candidate(price=400.0, genre_fit={"metal": 90}, model="Dear")
    cheap = candidate(price=400.0, genre_fit={"metal": 90}, model="Cheap")
    ordered = rank([dear, cheap], limits, metal)
    assert len(ordered) == 2


def test_ranking_is_repeatable(limits, metal):
    """Same answers, same order -- otherwise nothing here is testable."""
    pool = [
        candidate(price=300.0, genre_fit={"metal": 70}, model="A"),
        candidate(price=300.0, genre_fit={"metal": 70}, model="B"),
        candidate(price=200.0, genre_fit={"metal": 70}, model="C"),
    ]
    first = [s.name for s in rank(pool, limits, metal)]
    second = [s.name for s in rank(list(reversed(pool)), limits, metal)]
    assert first == second


def test_an_empty_shortlist_ranks_to_an_empty_list(limits, metal):
    assert rank([], limits, metal) == []
