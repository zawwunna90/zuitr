from dataclasses import dataclass

@dataclass(frozen=True)
class Guitar:

    model: str
    price: float
    handedness: str


# price is guitar price
# budget is user budget
# if user budget is under the price of item, those items will not recommend to user
def within_budget(price, budget):
    return budget >= price


# handedness is guitar fit for user
# preferred_hand is user perferred hand to play guitar
# if these 2 values are not same, one of different group will not recommend to user
def fit_handedness(handedness, preferred_hand):
    return handedness == preferred_hand


   
