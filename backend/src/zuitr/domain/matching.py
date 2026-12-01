from __future__ import annotations

ATTRIBUTE_MAPPING = {
    "neck_scale_length_inches": "scale_length_in"
}

def factor_matches(guitar: Guitar, factor: Factor) -> bool:
    """
    This function decides whether a guitar's earn a factor points
    """

    name = ATTRIBUTE_MAPPING.get(
        factor.attribute,
        factor.attribute
    )

    value = getattr(guitar, name, None)

    if value is None:
        return False

    if factor.data_type == "number":
        return float(value) == float(factor.target_value)

    elif factor.data_type == "boolean":
        return value == (factor.target_value.lower() == "true")

    else:
        return str(value) == factor.target_value