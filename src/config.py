from dataclasses import dataclass
import os

from dotenv import load_dotenv


@dataclass
class Config:
    ebay_client_id: str
    ebay_client_secret: str
    ebay_environment: str  # "sandbox" or "production"
    sold_data_provider: str  # "scraper" or "insights"
    search_keywords: str
    sold_days_back: int
    top_n: int
    match_threshold: int

    @property
    def ebay_api_base(self) -> str:
        if self.ebay_environment == "production":
            return "https://api.ebay.com"
        return "https://api.sandbox.ebay.com"

    @property
    def ebay_web_base(self) -> str:
        if self.ebay_environment == "production":
            return "https://www.ebay.com"
        return "https://www.sandbox.ebay.com"


def load_config() -> Config:
    load_dotenv()

    client_id = os.getenv("EBAY_CLIENT_ID", "")
    client_secret = os.getenv("EBAY_CLIENT_SECRET", "")
    if not client_id or not client_secret:
        raise ValueError(
            "EBAY_CLIENT_ID and EBAY_CLIENT_SECRET must be set in .env"
        )

    return Config(
        ebay_client_id=client_id,
        ebay_client_secret=client_secret,
        ebay_environment=os.getenv("EBAY_ENVIRONMENT", "sandbox"),
        sold_data_provider=os.getenv("SOLD_DATA_PROVIDER", "scraper"),
        search_keywords=os.getenv("SEARCH_KEYWORDS", "baseball cards"),
        sold_days_back=int(os.getenv("SOLD_DAYS_BACK", "7")),
        top_n=int(os.getenv("TOP_N", "10")),
        match_threshold=int(os.getenv("MATCH_THRESHOLD", "70")),
    )
