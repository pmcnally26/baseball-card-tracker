from thefuzz import fuzz

from src.models import ActiveListing, CardIdentity, SoldCard

# Component weights (must sum to 100)
_WEIGHTS = {
    "player": 40,
    "year": 20,
    "set_name": 15,
    "card_number": 15,
    "grade": 10,
}


def match_score(sold: CardIdentity, active: CardIdentity) -> float:
    """Compute a weighted similarity score (0–100) between two card identities."""
    score = 0.0

    # Player name: fuzzy partial ratio
    if sold.player and active.player:
        score += (fuzz.token_sort_ratio(sold.player, active.player) / 100) * _WEIGHTS["player"]
    elif not sold.player and not active.player:
        score += _WEIGHTS["player"]

    # Year: exact match
    if sold.year and active.year:
        score += _WEIGHTS["year"] if sold.year == active.year else 0
    elif not sold.year and not active.year:
        score += _WEIGHTS["year"]

    # Set name: fuzzy match
    if sold.set_name and active.set_name:
        score += (fuzz.token_sort_ratio(sold.set_name, active.set_name) / 100) * _WEIGHTS["set_name"]
    elif not sold.set_name and not active.set_name:
        score += _WEIGHTS["set_name"]

    # Card number: exact match (normalized)
    if sold.card_number and active.card_number:
        s_num = sold.card_number.lstrip("0").upper()
        a_num = active.card_number.lstrip("0").upper()
        score += _WEIGHTS["card_number"] if s_num == a_num else 0
    elif not sold.card_number and not active.card_number:
        score += _WEIGHTS["card_number"]

    # Grade: exact match on company + grade
    if sold.grade and active.grade:
        same_co = sold.grading_company == active.grading_company
        same_grade = sold.grade == active.grade
        score += _WEIGHTS["grade"] if (same_co and same_grade) else 0
    elif not sold.grade and not active.grade:
        score += _WEIGHTS["grade"]

    return round(score, 1)


def find_best_match(
    sold_card: SoldCard,
    active_listings: list[ActiveListing],
    threshold: int = 70,
) -> tuple[ActiveListing | None, float]:
    """Find the best-matching active listing for a sold card.

    Returns (best_listing, score) or (None, 0) if no match meets the threshold.
    """
    if not sold_card.identity:
        return None, 0.0

    best: ActiveListing | None = None
    best_score = 0.0

    for listing in active_listings:
        if not listing.identity:
            continue
        score = match_score(sold_card.identity, listing.identity)
        if score > best_score:
            best_score = score
            best = listing

    if best_score >= threshold:
        return best, best_score
    return None, 0.0
