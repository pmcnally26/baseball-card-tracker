from abc import ABC, abstractmethod

from src.models import ActiveListing, SoldCard


class SoldDataProvider(ABC):
    """Abstract interface for fetching recently sold baseball cards."""

    @abstractmethod
    def fetch_sold(self, keywords: str, days_back: int) -> list[SoldCard]:
        """Return sold cards matching keywords within the last N days."""
        ...


class ActiveListingsProvider(ABC):
    """Abstract interface for fetching active (for-sale) baseball card listings."""

    @abstractmethod
    def search_active(self, query: str, limit: int = 20) -> list[ActiveListing]:
        """Return active listings matching the query string."""
        ...
