import re

from src.models import CardIdentity

# Year pattern: 4-digit year between 1900–2099
_YEAR_RE = re.compile(r"\b(19\d{2}|20\d{2})\b")

# Grading patterns: PSA 10, BGS 9.5, SGC 98, etc.
_GRADE_RE = re.compile(
    r"\b(PSA|BGS|SGC|CGC)\s*(GEM\s*MINT\s*)?(\d{1,2}(?:\.\d)?)\b",
    re.IGNORECASE,
)

# Card number: #123, No. 123, No 123
_CARD_NUM_RE = re.compile(
    r"(?:#|No\.?\s*)(\w+(?:[/-]\w+)?)\b", re.IGNORECASE
)

# Known set names (case-insensitive matching)
_SET_NAMES = [
    "Topps Chrome", "Topps Heritage", "Topps Update", "Topps Series 1",
    "Topps Series 2", "Topps Opening Day", "Topps Allen & Ginter",
    "Topps Gypsy Queen", "Topps Gallery", "Topps Archives",
    "Topps Stadium Club", "Topps Finest", "Topps Fire",
    "Topps Holiday", "Topps Gold Label", "Topps Inception",
    "Topps Triple Threads", "Topps Five Star", "Topps Luminaries",
    "Topps Definitive", "Topps Dynasty", "Topps Diamond Icons",
    "Topps Museum Collection", "Topps Tier One", "Topps Tribute",
    "Topps Clearly Authentic",
    "Bowman Chrome", "Bowman Draft", "Bowman Sterling",
    "Bowman Platinum", "Bowman's Best", "Bowman",
    "Panini Prizm", "Panini Select", "Panini Mosaic",
    "Panini Chronicles", "Panini Immaculate", "Panini National Treasures",
    "Panini Flawless", "Panini Optic", "Panini Donruss",
    "Donruss Optic", "Donruss",
    "Upper Deck", "Fleer", "Score",
    "Topps", "Leaf",
]

# Build regex: sort longest first so "Topps Chrome" matches before "Topps"
_SET_RE = re.compile(
    r"\b(" + "|".join(re.escape(s) for s in _SET_NAMES) + r")\b",
    re.IGNORECASE,
)

# Parallel / refractor variants
_PARALLELS = [
    "Superfractor", "Gold Refractor", "Blue Refractor", "Green Refractor",
    "Red Refractor", "Orange Refractor", "Purple Refractor",
    "Black Refractor", "Pink Refractor", "Aqua Refractor",
    "Refractor", "Gold", "Silver", "Blue", "Green", "Red", "Orange",
    "Purple", "Black", "Pink", "Sapphire", "Aqua",
    "Shimmer", "Mojo", "Atomic", "Xfractor", "Prism",
    "Speckle", "Camo", "Wave", "Negative", "Sepia",
    "1st Edition", "1st Bowman Chrome", "1st Bowman",
]

_PARALLEL_RE = re.compile(
    r"\b(" + "|".join(re.escape(p) for p in _PARALLELS) + r")\b",
    re.IGNORECASE,
)

# Rookie indicators
_ROOKIE_RE = re.compile(
    r"\b(RC|Rookie|Rookie Card|1st Bowman)\b", re.IGNORECASE
)


def parse_title(title: str) -> CardIdentity:
    """Parse a baseball card listing title into structured components."""
    card = CardIdentity(raw_title=title)
    working = title

    # Extract grade
    grade_match = _GRADE_RE.search(working)
    if grade_match:
        card.grading_company = grade_match.group(1).upper()
        card.grade = grade_match.group(3)
        working = working[: grade_match.start()] + working[grade_match.end() :]

    # Extract year
    year_match = _YEAR_RE.search(working)
    if year_match:
        card.year = year_match.group(1)
        working = working[: year_match.start()] + working[year_match.end() :]

    # Extract set name
    set_match = _SET_RE.search(working)
    if set_match:
        card.set_name = set_match.group(1)
        working = working[: set_match.start()] + working[set_match.end() :]

    # Extract card number
    num_match = _CARD_NUM_RE.search(working)
    if num_match:
        card.card_number = num_match.group(1)
        working = working[: num_match.start()] + working[num_match.end() :]

    # Extract parallel
    par_match = _PARALLEL_RE.search(working)
    if par_match:
        card.parallel = par_match.group(1)
        working = working[: par_match.start()] + working[par_match.end() :]

    # Extract rookie indicator
    rc_match = _ROOKIE_RE.search(working)
    if rc_match:
        card.is_rookie = True
        working = working[: rc_match.start()] + working[rc_match.end() :]

    # Remaining tokens → player name (clean up punctuation/extra spaces)
    player = re.sub(r"[^\w\s'-]", " ", working)
    player = re.sub(r"\s+", " ", player).strip()
    # Remove common noise words
    noise = {"lot", "card", "cards", "baseball", "mlb", "sp", "ssp", "auto",
             "autograph", "relic", "patch", "jersey", "bat", "mint", "nm",
             "ex", "vg", "good", "fair", "poor", "raw", "graded"}
    tokens = [t for t in player.split() if t.lower() not in noise]
    card.player = " ".join(tokens)

    return card
