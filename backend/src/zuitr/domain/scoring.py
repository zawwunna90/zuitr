"""Scoring and ranking: the second stage of the recommendation engine.

The hard limits in filters.py decide which guitars a buyer *can* use. This
decides the order of the ones that are left, and -- just as importantly --
produces the sentence shown beside each guitar saying why it is there.

Two factors for user story 1, because the story asks about two things:

    genre fit   how well the instrument suits what the buyer plays
    budget fit  how much of the budget is left afterwards

Genre carries most of the weight. The project's own design decision is
that the main risk for a first-time, tight-budget buyer is a genre/gear
mismatch -- an instrument that cannot make the sound they want -- not
overspending by thirty euro.

Budget is scored so that money LEFT OVER counts in a guitar's favour. A
first guitar is rarely the whole purchase: an amplifier, a lead, a strap
and a tuner still have to come out of the same money. A guitar that eats
the entire budget leaves the buyer unable to hear it.

NFR-17: the number used for ranking and the sentence shown to the buyer
are produced by the same function, from the same value, so the system
cannot explain one thing and rank by another.

Known limitation, for the evaluation chapter: nothing here models build
quality, so two guitars at the same genre fit are separated only by
price. Fit scores are curated judgements, not measurements.
"""

from __future__ import annotations

from typing import List

from .models import BuyerLimits, BuyerPreferences, Candidate, Reason, ScoredCandidate

GENRE_WEIGHT = 0.7
BUDGET_WEIGHT = 0.3

# Used when the buyer names no genre at all: neither a point for nor a
# point against any instrument.
NEUTRAL_GENRE_SCORE = 50.0


def genre_component(candidate: Candidate, preferences: BuyerPreferences) -> float:
    """How well this guitar suits the styles the buyer named, 0--100.

    The best of the chosen genres wins rather than the average: someone
    who plays blues and metal is served by an instrument that is excellent
    at one of them, not by one that is mediocre at both.
    """
    if not preferences.genres:
        return NEUTRAL_GENRE_SCORE
    return float(max(candidate.genre_fit.get(g, 0) for g in preferences.genres))


def budget_component(candidate: Candidate, limits: BuyerLimits) -> float:
    """How much of the budget this guitar leaves behind, 0--100.

    A guitar at half the budget scores 50; one that spends all of it
    scores 0. Candidates over budget never reach here -- the hard limit
    removed them -- but the result is clamped anyway so a caller that
    skips filtering cannot produce a negative score.
    """
    if limits.budget_max <= 0:
        return 0.0
    left_over = 1.0 - (candidate.price / limits.budget_max)
    return max(0.0, min(100.0, left_over * 100.0))


def _genre_phrase(fit: float) -> str:
    if fit >= 80:
        return "an excellent match for"
    if fit >= 60:
        return "a good match for"
    if fit >= 40:
        return "a workable match for"
    return "a weak match for"


def score_candidate(
    candidate: Candidate,
    limits: BuyerLimits,
    preferences: BuyerPreferences,
) -> ScoredCandidate:
    """Score one candidate and build its reasons.

    Reasons come back ordered by how much each moved the score, so the
    explanation panel leads with the factor that mattered most.
    """
    genre = genre_component(candidate, preferences)
    budget = budget_component(candidate, limits)

    genre_contribution = genre * GENRE_WEIGHT
    budget_contribution = budget * BUDGET_WEIGHT

    if preferences.genres:
        best = max(preferences.genres, key=lambda g: candidate.genre_fit.get(g, 0))
        genre_text = (
            f"{_genre_phrase(genre)} {best} "
            f"({int(genre)} out of 100)."
        ).capitalize()
    else:
        genre_text = "No style chosen, so every guitar is treated equally here."

    left = limits.budget_max - candidate.price
    budget_text = (
        f"Costs {_money(candidate.price)} and leaves {_money(left)} "
        f"of your {_money(limits.budget_max)} for an amp and cables."
    )

    reasons = [
        Reason(code="genre_fit", text=genre_text, contribution=round(genre_contribution, 1)),
        Reason(code="budget_fit", text=budget_text, contribution=round(budget_contribution, 1)),
    ]
    reasons.sort(key=lambda r: r.contribution, reverse=True)

    return ScoredCandidate(
        candidate=candidate,
        score=round(genre_contribution + budget_contribution, 1),
        reasons=reasons,
    )


def _money(amount: float) -> str:
    """Euro with no decimals when the amount is whole, as a buyer writes it."""
    if abs(amount - round(amount)) < 0.005:
        return f"€{int(round(amount))}"
    return f"€{amount:.2f}"


def rank(
    candidates: List[Candidate],
    limits: BuyerLimits,
    preferences: BuyerPreferences,
) -> List[ScoredCandidate]:
    """Score every candidate and return them best first.

    Ties break on price, then on name. Without that last step two guitars
    with identical scores and prices could come back in either order, and
    the same answers would produce a different shortlist on a different
    run -- which would make the system impossible to test or to trust.
    """
    scored = [score_candidate(c, limits, preferences) for c in candidates]
    scored.sort(key=lambda s: (-s.score, s.candidate.price, s.name))
    return scored
