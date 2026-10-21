from filter import within_budget
from filter import fit_handedness

from dataclasses import dataclass

@dataclass(frozen=True)
class Guitar:

    model: str
    price: float
    handedness: str

class Player:
    budget: float
    preferred_hand: str

"""
budget
"""

def test_guitar_under_budget_is_affordable():
    guitar = Guitar(model="Ibanez RG550", price= 350.0, handedness="right")
    player = Player(budget=500.0, preferred_hand="right")
    assert within_budget(guitar, buyer) is True

def test_guitar_over_budget_is_not_affordable():
    assert within_budget(650, 500) is False 

def test_guitar_same_budget_is_affordable():
    assert within_budget(500, 500) is True


"""
handness
"""

def test_left_handed_do_not_fit_right_handed_guitar():
    left = "left"
    right = "right"
    assert fit_handedness(left, right) is False

def test_left_handed_fit_left_handed_guitar():
    left = "left"
    right = "right"
    assert fit_handedness(left, left) is True

def test_right_handed_do_not_fit_left_handed_guitar():
    left = "left"
    right = "right"
    assert fit_handedness(right, left) is False

def test_right_handed_fit_right_handed_guitar():
    left = "left"
    right = "right"
    assert fit_handedness(right, right) is True
