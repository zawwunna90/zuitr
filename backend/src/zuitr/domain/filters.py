"""Hard limits: the first stage of the recommendation engine.

FR-19: any guitar that breaks a hard limit is dropped. A hard limit is a
fact about the buyer that makes an instrument unusable, not merely a worse
fit -- a left-handed player cannot play a right-handed neck at all.

There are five:

    budget      the price is above what the buyer can spend
    handedness  the neck is the wrong way round
    delivery    no offer reaches the buyer's country
    strings     the wrong number of strings
    scale       the neck is too short to hold the chosen tuning

Every check has the same ``(candidate, limits)`` signature, which is what
lets ``apply_hard_limits`` run all five in one comprehension instead of a
wall of ``and``.

Weight is not a hard limit: too many catalogue entries never publish one,
so filtering on it would silently delete good guitars. It is scored
instead, in scoring.py.
"""

from __future__ import annotations

from typing import Iterable, List

from .models import MIN_SCALE_FOR_TUNING, BuyerLimits, Candidate, NearMiss


def within_budget(candidate: Candidate, limits: BuyerLimits) -> bool:
    """True when the offer price is within the buyer's budget.

    The budget is a ceiling the buyer chose, not a number to stay under,
    so a guitar priced exactly at the ceiling is affordable and passes.
    """
    return candidate.price <= limits.budget_max


def fit_handedness(candidate: Candidate, limits: BuyerLimits) -> bool:
    """True when the buyer can physically play this instrument.

    ``handedness`` is "right", "left", or "both" for a model built in
    either orientation. A "both" guitar suits every buyer.

    Compared with ``==`` rather than ``is``: ``is`` asks whether two names
    point at the same object, and only appears to work for strings because
    CPython reuses short literals. A value arriving from the database or a
    JSON request body is a different object with the same characters.
    """
    return candidate.guitar.handedness in (limits.handedness, "both")


def guitar_strings(candidate: Candidate, limits: BuyerLimits) -> bool:
    """True when the guitar has the number of strings the buyer asked for.

    A seven-string neck is not a six-string with one more string on it;
    someone who asked for six should never be shown one.
    """
    return candidate.guitar.string_count == limits.string_count


def ships_to_country(candidate: Candidate, limits: BuyerLimits) -> bool:
    """True when this offer can reach the buyer's country.

    Codes are stored upper case, but a buyer's answer can arrive lower
    case from the client, so both sides are folded before comparing.
    """
    return candidate.country_code.upper() == limits.country_code.upper()


def fits_tuning(candidate: Candidate, limits: BuyerLimits) -> bool:
    """True when the neck is long enough to hold the buyer's tuning.

    A multiscale (fan fret) neck gives the lowest string extra length, so
    it satisfies the requirement whatever its stated scale length.

    A tuning absent from MIN_SCALE_FOR_TUNING has no minimum, which is the
    case decided first so the rest of the function stays flat.
    """
    minimum = MIN_SCALE_FOR_TUNING.get(limits.tuning)
    if minimum is None:
        return True
    if candidate.guitar.is_multiscale:
        return True
    return candidate.guitar.scale_length_in >= minimum


# The five checks, paired with the code each one reports when it fails.
# Order matters: rejection_reasons returns failures in this order, and the
# results screen shows the first one.
HARD_LIMITS = (
    ("budget", within_budget),
    ("handedness", fit_handedness),
    ("delivery", ships_to_country),
    ("strings", guitar_strings),
    ("scale", fits_tuning),
)


def apply_hard_limits(
    candidates: Iterable[Candidate], limits: BuyerLimits
) -> List[Candidate]:
    """Return only the candidates that pass every hard limit.

    Input order is preserved: ranking happens later and must not be
    quietly influenced here.
    """
    return [
        c for c in candidates
        if all(check(c, limits) for _, check in HARD_LIMITS)
    ]


def rejection_reasons(candidate: Candidate, limits: BuyerLimits) -> List[str]:
    """List the limits this candidate fails, as short codes.

    Returns an empty list when the candidate passes everything. The codes
    match the ``failed_limit`` CHECK constraint on the recommendation
    table, so what is shown and what is stored cannot drift apart.
    """
    return [code for code, check in HARD_LIMITS if not check(candidate, limits)]


def near_misses(
    candidates: Iterable[Candidate], limits: BuyerLimits
) -> List[NearMiss]:
    """Candidates that fail exactly one hard limit.

    UC-1: when nothing passes every limit, the results screen shows these
    and names the limit, rather than showing an empty page.
    """
    found = []
    for candidate in candidates:
        reasons = rejection_reasons(candidate, limits)
        if len(reasons) == 1:
            found.append(NearMiss(candidate=candidate, failed_limit=reasons[0]))
    return found
