"""
Unit tests for the five hard limits.
"""

from __future__ import annotations

import pytest

from fake_catalogue import (
    AFFORDABLE_RIGHT_HANDED,
    LEFT_HANDED_ONLY,
    SAMPLE_CATALOGUE,
    SEVEN_STRING,
    SHORT_SCALE,
    TOO_EXPENSIVE,
    UK_ONLY,
    candidate,
)
from zuitr.domain.filters import (
    apply_hard_limits,
    fit_handedness,
    fits_tuning,
    guitar_strings,
    near_misses,
    rejection_reasons,
    ships_to_country,
    within_budget,
)
from zuitr.domain.models import BuyerLimits


@pytest.fixture
def limits() -> BuyerLimits:
    """A right-handed buyer in Ireland with 500 euro, six strings."""
    return BuyerLimits(
        budget_max=500.0,
        handedness="right",
        country_code="IE",
        string_count=6,
        tuning="e_standard",
    )


###  budget 
# budget max = 500

# test case 1, = 350 
def test_guitar_under_budget_is_affordable(limits):
    assert within_budget(candidate(price=350.0), limits) is True

# test case 2, = 1000
def test_guitar_over_budget_is_not_affordable(limits):
    assert within_budget(candidate(price=1000.0), limits) is False

# test case 3, = 500 (edge case)
def test_guitar_same_budget_is_affordable(limits):
    """The budget is a ceiling the buyer chose, not a number to stay under."""
    assert within_budget(candidate(price=500.0), limits) is True


###  handedness

# test case 4 = right-hand
def test_right_handed_fit_right_handed_guitar(limits):
    assert fit_handedness(candidate(handedness="right"), limits) is True

# test case 5, = left-hand
def test_right_handed_do_not_fit_left_handed_guitar(limits):
    assert fit_handedness(candidate(handedness="left"), limits) is False

# test case 6, = left-hand within budget with lefty
def test_left_handed_fit_left_handed_guitar():
    lefty = BuyerLimits(budget_max=500.0, handedness="left", country_code="IE")
    assert fit_handedness(candidate(handedness="left"), lefty) is True

# test case 7, = left-hand within budget with righty
def test_left_handed_do_not_fit_right_handed_guitar():
    lefty = BuyerLimits(budget_max=500.0, handedness="left", country_code="IE")
    assert fit_handedness(candidate(handedness="right"), lefty) is False

# test case 8, = both orientation within budget
def test_guitar_built_in_both_orientations_suits_anyone(limits):
    lefty = BuyerLimits(budget_max=500.0, handedness="left", country_code="IE")
    assert fit_handedness(candidate(handedness="both"), limits) is True
    assert fit_handedness(candidate(handedness="both"), lefty) is True


### strings 

# strings 6
# test case 9, = 6
def test_guitar_total_string_match_user_preferred_strings(limits):
    assert guitar_strings(candidate(string_count=6), limits) is True

# test case 10, = 7
def test_guitar_total_string_do_not_match_user_preferred_string(limits):
    assert guitar_strings(candidate(string_count=7), limits) is False

# test case 11, = 7 string guitars
def test_seven_string_buyer_gets_seven_strings():
    seven = BuyerLimits(
        budget_max=500.0, handedness="right", country_code="IE", string_count=7
    )
    assert guitar_strings(candidate(string_count=7), seven) is True
    assert guitar_strings(candidate(string_count=6), seven) is False


###  delivery 

# test case 12, = IE
def test_an_offer_in_the_buyers_country_passes(limits):
    assert ships_to_country(candidate(country="IE"), limits) is True

# test case 13, = GB
def test_an_offer_in_another_country_fails(limits):
    assert ships_to_country(candidate(country="GB"), limits) is False

# test case 14, = case sensitive
def test_country_codes_are_compared_without_regard_to_case():
    lower = BuyerLimits(budget_max=500.0, handedness="right", country_code="ie")
    assert ships_to_country(candidate(country="IE"), lower) is True


###  scale length 

# test case 15, = 24.75 (short-scale like traditional fender)
def test_standard_tuning_has_no_minimum_scale(limits):
    assert fits_tuning(candidate(scale_length_in=24.75), limits) is True

# test case 16, = 25.5 (medium-scale for mid-tuning)
def test_drop_c_needs_a_longer_scale():
    drop_c = BuyerLimits(
        budget_max=500.0, handedness="right", country_code="IE", tuning="drop_c"
    )
    assert fits_tuning(candidate(scale_length_in=24.75), drop_c) is False
    assert fits_tuning(candidate(scale_length_in=25.5), drop_c) is True

# test case 17, = low tuning (drop b tuning)
def test_a_scale_exactly_at_the_minimum_passes():
    drop_b = BuyerLimits(
        budget_max=500.0, handedness="right", country_code="IE", tuning="drop_b"
    )
    assert fits_tuning(candidate(scale_length_in=26.5), drop_b) is True

# test case 18, = fanfret
def test_a_multiscale_neck_holds_any_tuning():
    drop_b = BuyerLimits(
        budget_max=500.0, handedness="right", country_code="IE", tuning="drop_b"
    )
    fanned = candidate(scale_length_in=25.5, is_multiscale=True)
    assert fits_tuning(fanned, drop_b) is True

# test case 19, no mention tuning
def test_an_unknown_tuning_has_no_minimum():
    odd = BuyerLimits(
        budget_max=500.0, handedness="right", country_code="IE", tuning="open_g"
    )
    assert fits_tuning(candidate(scale_length_in=24.0), odd) is True


###  apply_hard_limits 

# test case 20, hard limit case 1
def test_only_candidates_passing_every_limit_survive(limits):
    survivors = apply_hard_limits(SAMPLE_CATALOGUE, limits)
    assert [c.guitar.model for c in survivors] == ["Affordable", "Short"]

# test case 21, hard limit case 2
def test_the_order_of_the_catalogue_is_preserved(limits):
    cheap = candidate(price=100.0, model="Cheap")
    mid = candidate(price=200.0, model="Mid")
    survivors = apply_hard_limits([mid, cheap], limits)
    assert [c.guitar.model for c in survivors] == ["Mid", "Cheap"]

# test case 22, hard limit case 3
def test_an_empty_catalogue_gives_an_empty_result(limits):
    assert apply_hard_limits([], limits) == []

# test case 23, hard limit case 4
def test_nothing_passing_gives_an_empty_list_rather_than_an_error():
    broke = BuyerLimits(budget_max=50.0, handedness="right", country_code="IE")
    assert apply_hard_limits(SAMPLE_CATALOGUE, broke) == []
# test case 24, hard limit case 5
def test_the_original_list_is_not_modified(limits):
    before = len(SAMPLE_CATALOGUE)
    apply_hard_limits(SAMPLE_CATALOGUE, limits)
    assert len(SAMPLE_CATALOGUE) == before


###  rejection_reasons and near misses 

# test case 25, 
def test_a_candidate_passing_everything_has_no_reasons(limits):
    assert rejection_reasons(AFFORDABLE_RIGHT_HANDED, limits) == []
# test case 26,
def test_one_failed_limit_gives_one_reason(limits):
    assert rejection_reasons(TOO_EXPENSIVE, limits) == ["budget"]
    assert rejection_reasons(LEFT_HANDED_ONLY, limits) == ["handedness"]
    assert rejection_reasons(UK_ONLY, limits) == ["delivery"]
    assert rejection_reasons(SEVEN_STRING, limits) == ["strings"]

# test case 27,
def test_several_failed_limits_come_back_in_a_fixed_order(limits):
    hopeless = candidate(
        price=900.0, country="GB", handedness="left", string_count=8
    )
    assert rejection_reasons(hopeless, limits) == [
        "budget", "handedness", "delivery", "strings",
    ]

# test case 28
def test_a_scale_failure_is_reported():
    drop_c = BuyerLimits(
        budget_max=500.0, handedness="right", country_code="IE", tuning="drop_c"
    )
    assert rejection_reasons(SHORT_SCALE, drop_c) == ["scale"]

# test case 29
def test_a_near_miss_fails_exactly_one_limit(limits):

    """What the results screen uses when nothing passes every limit."""

    models = sorted(n.candidate.guitar.model for n in near_misses(SAMPLE_CATALOGUE, limits))
    assert models == ["Expensive", "Lefty", "Seven", "UK stock"]

# test case 30
def test_a_candidate_failing_nothing_is_not_a_near_miss(limits):
    assert near_misses([AFFORDABLE_RIGHT_HANDED], limits) == []
