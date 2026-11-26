"""Acceptance test for user story 1, end to end.

    As a beginner, I answer questions about genre and budget
    so that I only see guitars I can afford.

Unlike every other test in this suite, this one uses the real stack: the
Flask app, the real PostgreSQL repository and the seeded catalogue. It is
the test that says the story is finished, so it is deliberately written in
the story's own terms -- a buyer answering questions, not a function
returning a value.

Needs a seeded database; skips with a message when there is not one.

    ./postgres/rebuild.sh && cd backend && python3 -m pytest
"""

from __future__ import annotations

import pytest

psycopg = pytest.importorskip("psycopg", reason="psycopg is not installed")

from zuitr.api.routes import create_app                            # noqa: E402
from zuitr.config import DatabaseConfig                            # noqa: E402
from zuitr.repository.postgres import PostgresCatalogueRepository  # noqa: E402


@pytest.fixture(scope="module")
def client():
    config = DatabaseConfig()
    try:
        with psycopg.connect(config.conninfo, connect_timeout=3):
            pass
    except Exception as exc:                                       # noqa: BLE001
        pytest.skip(f"no database at {config.host}:{config.port} -- {exc}")

    app = create_app(PostgresCatalogueRepository(config))
    app.config.update(TESTING=True)
    return app.test_client()


def ask(client, **answers):
    body = {
        "budget_max": 500,
        "handedness": "right",
        "country_code": "IE",
        "string_count": 6,
        "genres": ["metal"],
        **answers,
    }
    response = client.post("/api/recommendations", json=body)
    assert response.status_code == 200, response.get_json()
    return response.get_json()

# test case 115,
def test_a_beginner_with_500_euro_who_plays_metal_gets_an_affordable_shortlist(client):
    body = ask(client)
    models = [g["model"] for g in body["shortlist"]]

    assert models == ["RG421EX", "Pacifica 112V", "Classic Vibe 60s Stratocaster"]
    assert all(g["price"] <= 500 for g in body["shortlist"])

# test case 116,
def test_the_top_guitar_is_the_one_that_suits_metal_best(client):
    top = ask(client)["shortlist"][0]
    genre_reason = next(r for r in top["reasons"] if r["code"] == "genre_fit")
    assert "metal" in genre_reason["text"]
    assert "90" in genre_reason["text"]

# test case 117,
def test_every_guitar_shown_says_why_it_is_there(client):
    for guitar in ask(client)["shortlist"]:
        codes = {r["code"] for r in guitar["reasons"]}
        assert codes == {"genre_fit", "budget_fit"}
        assert all(r["text"].strip() for r in guitar["reasons"])

# test case 118,
def test_every_guitar_shown_carries_a_price_a_shop_and_a_date(client):
    """The buyer can see how fresh the price is before clicking through."""
    for guitar in ask(client)["shortlist"]:
        assert guitar["price"] > 0
        assert guitar["retailer"] == "Thomann"
        assert guitar["price_checked_at"]
        assert guitar["product_url"].startswith("https://")

# test case 119,
def test_the_guitar_over_budget_is_never_shown(client):
    """The Epiphone is 595 euro: affordable at 700, absent at 500."""
    assert "Les Paul Standard 60s" not in [g["model"] for g in ask(client)["shortlist"]]
    richer = [g["model"] for g in ask(client, budget_max=700)["shortlist"]]
    assert "Les Paul Standard 60s" in richer

# test case 120,
def test_a_left_handed_buyer_gets_the_left_handed_guitar(client):
    body = ask(client, handedness="left", genres=["country"])
    assert [g["model"] for g in body["shortlist"]] == ["TE-52 NA LH Vintage Series"]

# test case 121,
def test_a_right_handed_buyer_never_sees_the_left_handed_guitar(client):
    assert "TE-52 NA LH Vintage Series" not in [g["model"] for g in ask(client)["shortlist"]]

# test case 122,
def test_a_seven_string_buyer_gets_seven_string_guitars(client):
    body = ask(client, string_count=7, budget_max=600)
    models = [g["model"] for g in body["shortlist"]]
    assert "GRG7221QA" in models
    assert "RGMS7 Multiscale" in models
    assert "RG421EX" not in models

# test case 123,
def test_changing_only_the_genre_changes_the_shortlist(client):
    """The point of asking about genre at all."""
    metal = [g["model"] for g in ask(client, genres=["metal"])["shortlist"]]
    blues = [g["model"] for g in ask(client, genres=["blues"])["shortlist"]]
    assert metal[0] == "RG421EX"
    assert blues[0] == "Classic Vibe 60s Stratocaster"

# test case 124,
def test_a_budget_nothing_meets_explains_itself_instead_of_showing_nothing(client):
    """UC-1: an empty screen tells the buyer nothing."""
    body = ask(client, budget_max=120)
    assert body["shortlist"] == []
    assert body["near_misses"]
    assert "budget" in body["shortfall_reason"]

# test case 125,
def test_the_answer_comes_back_within_a_second(client):
    """NFR-1, measured rather than assumed."""
    assert ask(client)["stats"]["duration_ms"] < 1000
