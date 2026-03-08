"""Binance Futures Testnet client wrapper."""

from __future__ import annotations

import os
from typing import Any, cast

from binance.client import Client
from dotenv import load_dotenv

from bot.logging_config import get_logger

logger = get_logger(__name__)


class BinanceFuturesClient:
    """Thin wrapper around python-binance Futures API calls."""

    def __init__(self) -> None:
        """Load environment variables and initialize the Binance client."""
        load_dotenv()

        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_API_SECRET")
        base_url = os.getenv("BINANCE_BASE_URL")

        missing = [
            key
            for key, value in {
                "BINANCE_API_KEY": api_key,
                "BINANCE_API_SECRET": api_secret,
                "BINANCE_BASE_URL": base_url,
            }.items()
            if not value
        ]
        if missing:
            missing_keys = ", ".join(missing)
            raise RuntimeError(f"Missing required environment variable(s): {missing_keys}")

        assert api_key is not None
        assert api_secret is not None
        assert base_url is not None

        normalized_base_url = base_url.rstrip("/")
        self.client = Client(api_key=api_key, api_secret=api_secret, testnet=True)

        # Force Futures endpoints to the configured testnet base URL.
        self.client.FUTURES_URL = f"{normalized_base_url}/fapi"
        self.client.FUTURES_DATA_URL = f"{normalized_base_url}/futures/data"
        self.client.FUTURES_COIN_URL = f"{normalized_base_url}/dapi"

        logger.info("Initialized Binance Futures client for base URL: %s", normalized_base_url)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
    ) -> dict[str, Any]:
        """Place a futures order and return raw Binance response."""
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"

        logger.debug("Futures order request params: %s", params)
        response = self.client.futures_create_order(**params)
        logger.debug("Futures order raw response: %s", response)

        return cast(dict[str, Any], response)

    def get_account_info(self) -> dict[str, Any]:
        """Return account information from Binance Futures."""
        logger.debug("Fetching futures account information")
        response = self.client.futures_account()
        logger.debug("Futures account raw response: %s", response)
        return cast(dict[str, Any], response)