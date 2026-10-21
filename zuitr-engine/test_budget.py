from budget import within_budget

def test_guitar_under_budget_is_affordable():
    assert within_budget(350, 500) is True

def test_guitar_over_budget_is_not_affordable():
    assert within_budget(650, 500) is False 

def test_guitar_same_budget_is_affordable():
    assert within_budget(500, 500) is True
