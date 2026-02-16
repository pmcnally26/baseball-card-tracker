import base64
import time

import requests

from src.config import Config


class EbayAuth:
    def __init__(self, config: Config):
        self.config = config
        self._token: str = ""
        self._expires_at: float = 0.0

    def get_token(self) -> str:
        """Return a valid app token, refreshing if needed."""
        # Refresh if token expires within 5 minutes
        if self._token and time.time() < self._expires_at - 300:
            return self._token
        self._refresh_token()
        return self._token

    def _refresh_token(self) -> None:
        url = f"{self.config.ebay_api_base}/identity/v1/oauth2/token"
        credentials = (
            f"{self.config.ebay_client_id}:{self.config.ebay_client_secret}"
        )
        b64_credentials = base64.b64encode(credentials.encode()).decode()

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Authorization": f"Basic {b64_credentials}",
        }
        data = {
            "grant_type": "client_credentials",
            "scope": "https://api.ebay.com/oauth/api_scope",
        }

        resp = requests.post(url, headers=headers, data=data, timeout=30)
        resp.raise_for_status()

        body = resp.json()
        self._token = body["access_token"]
        expires_in = body.get("expires_in", 7200)
        self._expires_at = time.time() + expires_in
