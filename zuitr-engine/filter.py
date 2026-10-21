from dataclasses import dataclass

@dataclass(frozen=True)
class Guitar:

    model: str
    price: float
    handedness: str

class Player:
    budget: float
    preferred_hand: str
    

# price is guitar price
# budget is user budget
# if user budget is under the price of item, those items will not recommend to user
def within_budget(guitar, player):
    return guitar.price <= player.budget


# handedness is guitar fit for user
# preferred_hand is user perferred hand to play guitar
# if these 2 values are not same, one of different group will not recommend to user
def fit_handedness(guitar, player):
    return guitar.handedness in (player.preferred_hand, "both")


   
