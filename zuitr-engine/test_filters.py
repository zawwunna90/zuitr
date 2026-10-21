from filters import within_budget
from filters import fit_handedness

from dataclasses import dataclass

@dataclass(frozen=True)
class Guitar:

    model: str
    price: float
    handedness: str

@dataclass(frozen=True)
class Player:

    budget: float
    preferred_hand: str


# helper object
def guitar1(model="Ibanez Genesis", price=500.0, handedness="right"):
    return Guitar(model=model, price=price, handedness=handedness)

def player1(budget=1500.0, preferred_hand="right"):
    return Player(budget=budget, preferred_hand=preferred_hand)


# budget testing
def test_guitar_under_budget_is_affordable():
    assert within_budget(guitar1(price=500.0), player1(budget=1500.0)) is True

def test_guitar_over_budget_is_not_affordable():
    assert within_budget(guitar1(price=1000.0), player1(budget=500.0)) is False 
def test_guitar_same_budget_is_affordable():
    assert within_budget(guitar1(price=500.0), player1(budget=500.0)) is True


# handednes
def test_left_handed_do_not_fit_right_handed_guitar():
    assert fit_handedness(guitar1(handedness="right"), player1(preferred_hand="left")) is False

def test_left_handed_fit_left_handed_guitar():
    assert fit_handedness(guitar1(handedness="left"), player1(preferred_hand="left")) is True

def test_right_handed_do_not_fit_left_handed_guitar():
    assert fit_handedness(guitar1(handedness="left"), player1(preferred_hand="right")) is False

def test_right_handed_fit_right_handed_guitar():
    assert fit_handedness(guitar1(handedness="right"), player1(preferred_hand="right")) is True
