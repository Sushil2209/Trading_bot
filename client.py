"""
Binance Futures Testnet client using the python-binance library.

python-binance handles:
  - HMAC-SHA256 signing automatically
  - Timestamp management
  - HTTP session management

We just configure it to point at the Futures Testnet.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from .logging_config import setup_logger

logger = setup_logger("trading_bot.client")

FUTURES_TESTNET_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error."""

    def __init__(self, status_code: int, code: int, msg: str):
        self.status_code = status_code
        self.code = code
        self.msg = msg
        super().__init__(f"[HTTP {status_code}] Binance error {code}: {msg}")


class BinanceFuturesClient:
    """
    Wrapper around python-binance pointed at the USDT-M Futures Testnet.
    """

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")

        # Point python-binance to the Futures Testnet
        self._client = Client(
            api_key=api_key,
            api_secret=api_secret,
            testnet=True,                    # ← switches to testnet endpoints
        )

        # Override the futures base URL explicitly to be safe
        self._client.FUTURES_URL = FUTURES_TESTNET_URL + "/fapi"

        logger.debug("BinanceFuturesClient initialized (testnet=True)")

    # ── Public API methods ────────────────────────────────────────────────────

    def get_account_info(self) -> Dict[str, Any]:
        """Fetch futures account balance and position info."""
        try:
            result = self._client.futures_account()
            logger.debug("Account info fetched successfully.")
            return result
        except BinanceAPIException as exc:
            logger.error("API error fetching account info: %s", exc)
            raise BinanceClientError(exc.status_code, exc.code, exc.message) from exc

    def get_exchange_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """Fetch exchange trading rules and symbol info."""
        try:
            result = self._client.futures_exchange_info()
            logger.debug("Exchange info fetched successfully.")
            return result
        except BinanceAPIException as exc:
            raise BinanceClientError(exc.status_code, exc.code, exc.message) from exc

    def place_order(self, **kwargs) -> Dict[str, Any]:
        """
        Place a new futures order.
        kwargs: symbol, side, type, quantity, price, stopPrice, timeInForce, etc.
        """
        logger.info("Placing order via python-binance: %s", kwargs)
        try:
            result = self._client.futures_create_order(**kwargs)
            logger.info(
                "Order placed: orderId=%s status=%s",
                result.get("orderId"),
                result.get("status"),
            )
            logger.debug("Full order response: %s", result)
            return result
        except BinanceAPIException as exc:
            logger.error(
                "BinanceAPIException: status=%s code=%s msg=%s",
                exc.status_code, exc.code, exc.message,
            )
            raise BinanceClientError(exc.status_code, exc.code, exc.message) from exc
        except BinanceRequestException as exc:
            logger.error("BinanceRequestException (network): %s", exc)
            raise ConnectionError(f"Network error: {exc}") from exc
        except Exception as exc:
            logger.exception("Unexpected error in place_order: %s", exc)
            raise

    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Cancel an open order by ID."""
        try:
            return self._client.futures_cancel_order(symbol=symbol, orderId=order_id)
        except BinanceAPIException as exc:
            raise BinanceClientError(exc.status_code, exc.code, exc.message) from exc

    def get_open_orders(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """List open futures orders."""
        try:
            if symbol:
                return self._client.futures_get_open_orders(symbol=symbol)
            return self._client.futures_get_open_orders()
        except BinanceAPIException as exc:
            raise BinanceClientError(exc.status_code, exc.code, exc.message) from exc

    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Fetch a specific order by ID."""
        try:
            return self._client.futures_get_order(symbol=symbol, orderId=order_id)
        except BinanceAPIException as exc:
            raise BinanceClientError(exc.status_code, exc.code, exc.message) from exc
