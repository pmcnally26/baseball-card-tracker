from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class CardIdentity:
    player: str = ""
    year: str = ""
    set_name: str = ""
    card_number: str = ""
    grade: str = ""
    grading_company: str = ""
    parallel: str = ""
    is_rookie: bool = False
    raw_title: str = ""

    def search_query(self) -> str:
        """Build a Browse API search string from parsed components."""
        parts = []
        if self.year:
            parts.append(self.year)
        if self.player:
            parts.append(self.player)
        if self.set_name:
            parts.append(self.set_name)
        if self.card_number:
            parts.append(f"#{self.card_number}")
        if self.grade and self.grading_company:
            parts.append(f"{self.grading_company} {self.grade}")
        return " ".join(parts)

    def display_name(self) -> str:
        """Human-readable card description."""
        parts = []
        if self.year:
            parts.append(self.year)
        if self.set_name:
            parts.append(self.set_name)
        if self.player:
            parts.append(self.player)
        if self.card_number:
            parts.append(f"#{self.card_number}")
        if self.parallel:
            parts.append(self.parallel)
        if self.grade and self.grading_company:
            parts.append(f"{self.grading_company} {self.grade}")
        if self.is_rookie:
            parts.append("RC")
        return " ".join(parts) if parts else self.raw_title


@dataclass
class SoldCard:
    title: str
    price: float
    currency: str = "USD"
    sold_date: Optional[datetime] = None
    url: str = ""
    identity: Optional[CardIdentity] = None


@dataclass
class ActiveListing:
    title: str
    price: float
    currency: str = "USD"
    url: str = ""
    item_id: str = ""
    condition: str = ""
    identity: Optional[CardIdentity] = None


@dataclass
class ArbitrageOpportunity:
    sold_card: SoldCard
    active_listing: ActiveListing
    match_score: float = 0.0

    @property
    def price_delta(self) -> float:
        return self.active_listing.price - self.sold_card.price

    @property
    def price_delta_pct(self) -> float:
        if self.sold_card.price == 0:
            return 0.0
        return (self.price_delta / self.sold_card.price) * 100
