from __future__ import annotations
from .models import Factor, Guitar


ATTRIBUTE_MAPPING = {
    "neck_scale_length_inches": "scale_length_in"
}

def factor_matches(guitar: Guitar, factor: Factor) -> bool:
    """
    Decide whether a guitar earns a factor's points.
    """

    name = ATTRIBUTE_MAPPING.get(
        factor.attribute,
        factor.attribute
    )

    value = getattr(guitar, name, None)

    # Unpublished data never earns points: a guitar should not score for a property nobody can confirm it has.
    if value is None:
        return False

    if factor.data_type == "number":
        return float(value) == float(factor.target_value)

    elif factor.data_type == "boolean":
        return value == (factor.target_value.lower() == "true")

    else:
        return str(value) == factor.target_value