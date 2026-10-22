
# price parameter defined the price of guitar
# budget parameter defined the user's budget
# if user budget is under the price of item, those items will not recommend to user as being one of the hard constraint
def within_budget(guitar, player):
    return guitar.price <= player.budget


# handedness paramenter defined guitar fit for the user
# preferred_hand parameter defined the user perferred hand to play guitar
# if these 2 values are not same, one of different group will not recommend to user
def fit_handedness(guitar, player):
    return guitar.handedness in (player.preferred_hand, "both")


# guitar_string parameter defined how many strings in guitar 
# string parameter defined the player answers of how many strings they want for the guitar
# if guitar string and user choice do not match, the item will not recommend
def guitar_strings(guitar, player):
    return guitar.total_string == player.preferred_string

