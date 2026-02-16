"""Optional Marketplace Insights API provider.

Requires special eBay API approval. Set SOLD_DATA_PROVIDER=insights in .env
once your application has been approved for the Marketplace Insights API.
"""

from datetime import datetime, timedelta

import requests

from src.auth import EbayAuth
from src.config import Config
from src.models import SoldCard
from src.providers.base import SoldDataProvider


class MarketplaceInsightsProvider(SoldDataProvider):
    """Fetch sold data via eBay Marketplace Insights API."""

    def __init__(self, config: Config, auth: EbayAuth):
        self.config = config
        self.auth = auth

    def fetch_sold(self, keywords: str, days_back: int) -> list[SoldCard]:
        token = self.auth.get_token()
        url = (
            f"{self.config.ebay_api_base}"
            f"/buy/marketplace_insights/v1_beta/item_sales/search"
        )
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "X-EBAY-C-MARKETPLACE-ID": "EBAY_US",
        }

        cutoff = datetime.now() - timedelta(days=days_back)
        date_filter = cutoff.strftime("%Y-%m-%dT00:00:00.000Z")

        params = {
            "q": keywords,
            "category_ids": "213",
            "filter": f"soldDate:[{date_filter}]",
            "sort": "-price.value",
            "limit": "50",
        }

        resp = requests.get(url, headers=headers, params=params, timeout=30)
        if resp.status_code != 200:
            raise RuntimeError(
                f"Marketplace Insights API returned {resp.status_code}: "
                f"{resp.text[:500]}"
            )

        data = resp.json()
        summaries = data.get("itemSales", [])
        cards = [self._parse_sale(s) for s in summaries]
        cards.sort(key=lambda c: c.price, reverse=True)
        return cards

    @staticmethod
    def _parse_sale(sale: dict) -> SoldCard:
        price_info = sale.get("lastSoldPrice", {})
        price = float(price_info.get("value", "0"))
        currency = price_info.get("currency", "USD")

        sold_date = None
        date_str = sale.get("lastSoldDate", "")
        if date_str:
            try:
                sold_date = datetime.fromisoformat(
                    date_str.replace("Z", "+00:00")
                ).replace(tzinfo=None)
            except ValueError:
                pass

        return SoldCard(
            title=sale.get("title", ""),
            price=price,
            currency=currency,
            sold_date=sold_date,
            url=sale.get("itemWebUrl", ""),
        )
