from fake_catalogue import guitar
from zuitr.domain.matching import factor_matches
from zuitr.domain.models import Factor


# test case 123, a humbucker guitar matches a humbucker factor
def test_a_text_attribute_matches_when_the_values_are_equal():
    factor = Factor("pickup_type", "humbucker", 20, 2, "Cancels hum.")
    assert factor_matches(guitar(pickup_type="humbucker"), factor) is True