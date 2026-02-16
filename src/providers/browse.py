import requests

from src.auth import EbayAuth
from src.config import Config
from src.models import ActiveListing
from src.providers.base import ActiveListingsProvider


class BrowseApiProvider(ActiveListingsProvider):
    """Fetch active listings via eBay Browse API."""

    def __init__(self, config: Config, auth: EbayAuth):
        self.config = config
        self.auth = auth

    def search_active(
        self, query: str, limit: int = 20
    ) -> list[ActiveListing]:
        token = self.auth.get_token()
        url = f"{self.config.ebay_api_base}/buy/browse/v1/item_summary/search"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "X-EBAY-C-MARKETPLACE-ID": "EBAY_US",
        }
        params = {
            "q": query,
            "category_ids": "213",  # Baseball Cards
            "limit": str(min(limit, 50)),
            "sort": "price",
        }

        resp = requests.get(url, headers=headers, params=params, timeout=30)
        if resp.status_code != 200:
            return []

        data = resp.json()
        summaries = data.get("itemSummaries", [])
        return [self._parse_summary(s) for s in summaries]

    @staticmethod
    def _parse_summary(summary: dict) -> ActiveListing:
        price_info = summary.get("price", {})
        price = float(price_info.get("value", "0"))
        currency = price_info.get("currency", "USD")

        condition = summary.get("condition", "")
        if isinstance(condition, dict):
            condition = condition.get("conditionId", "")

        return ActiveListing(
            title=summary.get("title", ""),
            price=price,
            currency=currency,
            url=summary.get("itemWebUrl", ""),
            item_id=summary.get("itemId", ""),
            condition=str(condition),
        )
