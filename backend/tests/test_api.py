"""Tests for the HTTP layer.

These are about status codes, validation and response shape. Whether the
right guitar comes back is settled in test_engine.py -- testing it again
through HTTP would be slower and would tell us nothing new.

Flask's test client sends requests without starting a server or opening a
socket, so these run as fast as the unit tests.
"""

from __future__ import annotations

import pytest

from fake_catalogue import candidate
from fake_repository import InMemoryCatalogueRepository
from zuitr.api.routes import create_app

CATALOGUE = [
    candidate(price=389.0, model="RG421EX", genre_fit={"metal": 90, "blues": 35}),
    candidate(price=298.0, model="Pacifica 112V", genre_fit={"metal": 45, "blues": 75}),
    candidate(price=595.0, model="LP Standard 60s", genre_fit={"metal": 60, "blues": 85}),
]

VALID = {
    "budget_max": 500,
    "handedness": "right",
    "country_code": "IE",
    "string_count": 6,
    "genres": ["metal"],
}


@pytest.fixture
def client():
    app = create_app(InMemoryCatalogueRepository(CATALOGUE))
    app.config.update(TESTING=True)
    return app.test_client()


def post(client, **overrides):
    body = {**VALID, **overrides}
    return client.post("/api/recommendations", json=body)


# --- the happy path --------------------------------------------------
# test case 67,
def test_health_reports_ok(client):
    assert client.get("/api/health").get_json() == {"status": "ok"}

# test case 68,
def test_the_genre_list_comes_from_the_catalogue(client):
    assert set(client.get("/api/genres").get_json()["genres"]) == {"metal", "blues"}

# test case 69,
def test_a_valid_request_returns_a_shortlist(client):
    body = post(client).get_json()
    assert [g["model"] for g in body["shortlist"]] == ["RG421EX", "Pacifica 112V"]

# test case 70,
def test_every_result_carries_its_reasons_and_its_link(client):
    for guitar in post(client).get_json()["shortlist"]:
        assert guitar["reasons"]
        assert guitar["product_url"] is not None
        assert guitar["score"] >= 0

# test case 71,
def test_the_response_reports_what_the_engine_did(client):
    stats = post(client).get_json()["stats"]
    assert stats["candidates_before_filters"] == 3
    assert stats["candidates_after_filters"] == 2
    assert stats["duration_ms"] >= 0

# test case 72,
def test_nothing_over_budget_reaches_the_client(client):
    models = [g["model"] for g in post(client).get_json()["shortlist"]]
    assert "LP Standard 60s" not in models

# test case 73,
def test_an_impossible_budget_returns_near_misses_not_an_error(client):
    body = post(client, budget_max=50).get_json()
    assert body["shortlist"] == []
    assert body["near_misses"]
    assert body["shortfall_reason"]


# --- validation (NFR-7) ----------------------------------------------
# test case 74,
def test_a_body_that_is_not_an_object_is_rejected(client):
    assert client.post("/api/recommendations", json=[1, 2, 3]).status_code == 400

# test case 75,
def test_a_request_with_no_body_is_rejected(client):
    assert client.post("/api/recommendations").status_code == 400

# test case 76,
def test_a_missing_budget_is_rejected(client):
    response = client.post("/api/recommendations", json={"handedness": "right"})
    assert response.status_code == 400
    assert "budget_max" in response.get_json()["error"]

# test case 77,
@pytest.mark.parametrize("bad", [0, -100, "lots", None, True, 10**9])
def test_a_budget_that_is_not_a_sensible_number_is_rejected(client, bad):
    assert post(client, budget_max=bad).status_code == 400

# test case 78,
@pytest.mark.parametrize("bad", ["", "both", "sideways", 7])
def test_an_invalid_handedness_is_rejected(client, bad):
    assert post(client, handedness=bad).status_code == 400

# test case 79,
@pytest.mark.parametrize("bad", ["IRL", "I", "12", ""])
def test_an_invalid_country_code_is_rejected(client, bad):
    assert post(client, country_code=bad).status_code == 400

# test case 80,
@pytest.mark.parametrize("bad", [0, 3, 99, "six", 6.5, True])
def test_an_invalid_string_count_is_rejected(client, bad):
    assert post(client, string_count=bad).status_code == 400

# test case 81,
def test_an_unknown_tuning_is_rejected(client):
    assert post(client, tuning="open_g").status_code == 400

# test case 82,
def test_a_genre_the_catalogue_does_not_know_is_rejected(client):
    response = post(client, genres=["polka"])
    assert response.status_code == 400
    assert "polka" in response.get_json()["error"]

# test case 83,
def test_genres_must_be_a_list(client):
    assert post(client, genres="metal").status_code == 400

# test case 84,
def test_no_genre_at_all_is_allowed(client):
    """The buyer may skip the question; everything is then neutral."""
    assert post(client, genres=[]).status_code == 200


# --- input is normalised, not trusted --------------------------------
# test case 85,
def test_handedness_and_country_are_case_insensitive(client):
    assert post(client, handedness="RIGHT", country_code="ie").status_code == 200

# test case 86,
def test_sql_in_a_field_is_rejected_by_validation_not_sent_onward(client):
    response = post(client, country_code="IE'; DROP TABLE guitar; --")
    assert response.status_code == 400
