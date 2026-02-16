import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.models import ActiveListing, CardIdentity, SoldCard
from src.parsing.matcher import find_best_match, match_score


def _make_identity(**kwargs) -> CardIdentity:
    return CardIdentity(**kwargs)


def test_identical_cards_score_100():
    a = _make_identity(
        player="Mike Trout", year="2023", set_name="Topps Chrome",
        card_number="1", grade="10", grading_company="PSA",
    )
    b = _make_identity(
        player="Mike Trout", year="2023", set_name="Topps Chrome",
        card_number="1", grade="10", grading_company="PSA",
    )
    assert match_score(a, b) == 100.0


def test_different_players_low_score():
    a = _make_identity(
        player="Mike Trout", year="2023", set_name="Topps Chrome",
        card_number="1",
    )
    b = _make_identity(
        player="Shohei Ohtani", year="2023", set_name="Topps Chrome",
        card_number="1",
    )
    score = match_score(a, b)
    # Same year, set, card number (50pts) but different player
    assert score < 80


def test_different_year_loses_20():
    a = _make_identity(player="Mike Trout", year="2023")
    b = _make_identity(player="Mike Trout", year="2022")
    score = match_score(a, b)
    # Player match ~40, year mismatch 0, empty fields match
    assert score < 85


def test_grade_mismatch():
    a = _make_identity(
        player="Mike Trout", grade="10", grading_company="PSA",
    )
    b = _make_identity(
        player="Mike Trout", grade="9", grading_company="PSA",
    )
    score = match_score(a, b)
    # Grade mismatch loses 10 points
    full = _make_identity(
        player="Mike Trout", grade="10", grading_company="PSA",
    )
    full_score = match_score(a, full)
    assert full_score > score


def test_find_best_match_returns_best():
    sold = SoldCard(
        title="2023 Topps Chrome Mike Trout #1 PSA 10",
        price=500.0,
        identity=_make_identity(
            player="Mike Trout", year="2023", set_name="Topps Chrome",
            card_number="1", grade="10", grading_company="PSA",
        ),
    )
    listings = [
        ActiveListing(
            title="2023 Topps Chrome Mike Trout #1 PSA 10",
            price=450.0,
            identity=_make_identity(
                player="Mike Trout", year="2023", set_name="Topps Chrome",
                card_number="1", grade="10", grading_company="PSA",
            ),
        ),
        ActiveListing(
            title="2022 Topps Shohei Ohtani #100",
            price=200.0,
            identity=_make_identity(
                player="Shohei Ohtani", year="2022", set_name="Topps",
                card_number="100",
            ),
        ),
    ]
    best, score = find_best_match(sold, listings, threshold=70)
    assert best is not None
    assert best.price == 450.0
    assert score == 100.0


def test_find_best_match_no_match_below_threshold():
    sold = SoldCard(
        title="2023 Topps Chrome Mike Trout #1 PSA 10",
        price=500.0,
        identity=_make_identity(
            player="Mike Trout", year="2023", set_name="Topps Chrome",
            card_number="1", grade="10", grading_company="PSA",
        ),
    )
    listings = [
        ActiveListing(
            title="2020 Panini Prizm Fernando Tatis Jr #5",
            price=100.0,
            identity=_make_identity(
                player="Fernando Tatis Jr", year="2020",
                set_name="Panini Prizm", card_number="5",
            ),
        ),
    ]
    best, score = find_best_match(sold, listings, threshold=70)
    assert best is None
    assert score == 0.0


def test_empty_fields_both_sides():
    a = _make_identity(player="Mike Trout")
    b = _make_identity(player="Mike Trout")
    score = match_score(a, b)
    # All empty fields match, player matches
    assert score == 100.0
