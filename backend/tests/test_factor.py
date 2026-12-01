from fake_catalogue import guitar
from zuitr.domain.matching import factor_matches
from zuitr.domain.models import Factor


# test case 133, a humbucker guitar matches a humbucker factor
def test_a_text_attribute_matches_when_the_values_are_equal():
    factor = Factor("pickup_type", "humbucker", 20, 2, "Cancels hum.")
    assert factor_matches(guitar(pickup_type="humbucker"), factor) is True

# test case 134, mixed does not match with humbucker
def test_a_mixed_output_does_not_match_with_humbucker_guitar():
    factor = Factor("pickup_type", "humbucker", 20, 2, "Mixed not match")
    assert factor_matches(guitar(pickup_type="mixed"), factor) is False

# test case 135, fret count 24 matches a number
def test_fret_count_matches_a_number_factor_with_same_target():
    factor = Factor("fret_count", "24", 10, 1, "Same fret count", data_type="number")
    assert factor_matches(guitar(fret_count=24), factor) is True
    assert factor_matches(guitar(fret_count=22), factor) is False

# test case 136, pickup active False match a boolean factor
def test_active_pickup_false_matches_a_bool_factor_with_target_false():
    factor = Factor("pickup_active", "false", 10, 3, "Match target_value", data_type="boolean")
    assert factor_matches(guitar(pickup_active=False), factor) is True
    assert factor_matches(guitar(pickup_active=True), factor) is False

# test case 137, no match any target for (None) attribute
def test_a_guitar_with_no_tonewood_never_matches():
    factor = Factor("body_material", "Mahogany", 10, 2, "No tonewood information")
    assert factor_matches(guitar(body_material=None), factor) is False

    
# test case 138, float match with string factor from dict
def test_neck_scale_length_factor_matches_a_guitar_in_float():
    factor = Factor("neck_scale_length_inches", "25.5", 20, 5, "Long scale", data_type="number")
    assert factor_matches(guitar(scale_length_in=25.5), factor) is True

# test case 139, numbers are compared as numbers, not as text
def test_a_number_factor_compares_values_not_spelling():
    """
    '24.0' and 24 are the same number but different text.
    """
    factor = Factor("fret_count", "24.0", 10, 1, "Two full octaves.", data_type="number")
    assert factor_matches(guitar(fret_count=24), factor) is True
