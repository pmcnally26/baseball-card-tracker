import re
from datetime import datetime, timedelta
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup

from src.config import Config
from src.models import SoldCard
from src.providers.base import SoldDataProvider

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


class EbaySoldScraper(SoldDataProvider):
    """Scrape eBay's completed/sold listings page."""

    def __init__(self, config: Config):
        self.config = config

    def fetch_sold(self, keywords: str, days_back: int) -> list[SoldCard]:
        url = self._build_url(keywords)
        cards: list[SoldCard] = []
        cutoff = datetime.now() - timedelta(days=days_back)

        # Fetch up to 3 pages
        for page in range(1, 4):
            page_url = f"{url}&_pgn={page}"
            resp = requests.get(page_url, headers=_HEADERS, timeout=30)
            if resp.status_code != 200:
                break

            page_cards = self._parse_page(resp.text, cutoff)
            if not page_cards:
                break
            cards.extend(page_cards)

        # Sort by price descending
        cards.sort(key=lambda c: c.price, reverse=True)
        return cards

    def _build_url(self, keywords: str) -> str:
        encoded = quote_plus(keywords)
        base = self.config.ebay_web_base
        # Category 213 = Baseball Cards
        return (
            f"{base}/sch/i.html"
            f"?_nkw={encoded}"
            f"&_sacat=213"
            f"&LH_Sold=1"
            f"&LH_Complete=1"
            f"&_sop=16"  # Sort: Price + Shipping: highest first
            f"&_ipg=120"
        )

    def _parse_page(
        self, html: str, cutoff: datetime
    ) -> list[SoldCard]:
        soup = BeautifulSoup(html, "lxml")
        cards: list[SoldCard] = []

        # eBay uses s-item class for search result items
        items = soup.select(".s-item")

        for item in items:
            try:
                card = self._parse_item(item, cutoff)
                if card:
                    cards.append(card)
            except Exception:
                continue

        return cards

    def _parse_item(
        self, item: BeautifulSoup, cutoff: datetime
    ) -> SoldCard | None:
        # Title
        title_el = item.select_one(".s-item__title")
        if not title_el:
            return None
        title = title_el.get_text(strip=True)
        if title.lower().startswith("shop on ebay"):
            return None

        # Price
        price_el = item.select_one(".s-item__price")
        if not price_el:
            return None
        price_text = price_el.get_text(strip=True)
        price = self._parse_price(price_text)
        if price is None:
            return None

        # URL
        link_el = item.select_one("a.s-item__link")
        url = link_el["href"] if link_el and link_el.has_attr("href") else ""

        # Date — eBay shows "Sold  Jan 15, 2025" or similar
        date_el = item.select_one(".s-item__title--tagblock .POSITIVE")
        sold_date = None
        if date_el:
            date_text = date_el.get_text(strip=True)
            sold_date = self._parse_date(date_text)

        # Filter by cutoff date if we have a date
        if sold_date and sold_date < cutoff:
            return None

        return SoldCard(
            title=title,
            price=price,
            sold_date=sold_date,
            url=url,
        )

    @staticmethod
    def _parse_price(text: str) -> float | None:
        """Extract numeric price from text like '$1,234.56' or '$50.00'."""
        # Handle price ranges by taking the first price
        text = text.split(" to ")[0]
        match = re.search(r"[\$£€]\s*([\d,]+\.?\d*)", text)
        if not match:
            return None
        return float(match.group(1).replace(",", ""))

    @staticmethod
    def _parse_date(text: str) -> datetime | None:
        """Parse 'Sold  Feb 10, 2025' style date strings."""
        cleaned = re.sub(r"^Sold\s+", "", text, flags=re.IGNORECASE).strip()
        for fmt in ("%b %d, %Y", "%b %d %Y", "%m/%d/%Y"):
            try:
                return datetime.strptime(cleaned, fmt)
            except ValueError:
                continue
        return None
