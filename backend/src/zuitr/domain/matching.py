from __future__ import annotations

ATTRIBUTE_MAPPING = {
    "neck_scale_length_inches": "scale_length_in"
}

def factor_matches(guitar: Guitar, factor: Factor) -> bool:
    """
    This function decides whether a guitar's earn a factor points
    """

    name = ATTRIBUTE_MAPPING.get(
        factor.attribute_code,
        factor.attribute_code
    )

    value = getattr(guitar, name, None)

    if value is None:
        return False
