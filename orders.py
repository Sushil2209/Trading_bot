"""
Order placement logic – sits between the CLI and the raw API client.

Responsibilities:
  - Build the correct parameter set for each order type
  - Call BinanceFuturesClient.place_order()
  - Parse and return a clean OrderResult dataclass
  - Log every step at the appropriate level
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Dict, Optional

from .client import BinanceFuturesClient, BinanceClientError
from .logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


# ── Result dataclass ──────────────────────────────────────────────────────────

@dataclass
class OrderResult:
    success: bool
    order_id: Optional[int] = None
    symbol: Optional[str] = None
    side: Optional[str] = None
    order_type: Optional[str] = None
    status: Optional[str] = None
    orig_qty: Optional[str] = None
    executed_qty: Optional[str] = None
    avg_price: Optional[str] = None
    price: Optional[str] = None
    raw: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None

    # ── Pretty printers ───────────────────────────────────────────────────────

    def print_summary(self) -> None:
        sep = "─" * 52
        if self.success:
            print(f"\n✅  Order placed successfully!")
            print(sep)
            print(f"  Order ID    : {self.order_id}")
            print(f"  Symbol      : {self.symbol}")
            print(f"  Side        : {self.side}")
            print(f"  Type        : {self.order_type}")
            print(f"  Status      : {self.status}")
            print(f"  Qty ordered : {self.orig_qty}")
            print(f"  Qty filled  : {self.executed_qty}")
            if self.avg_price and float(self.avg_price or 0) > 0:
                print(f"  Avg price   : {self.avg_price}")
            if self.price and float(self.price or 0) > 0:
                print(f"  Limit price : {self.price}")
            print(sep)
        else:
            print(f"\n❌  Order failed: {self.error}")
            print(sep)


# ── Order builder / dispatcher ────────────────────────────────────────────────

class OrderManager:
    """High-level order operations using a BinanceFuturesClient."""

    def __init__(self, client: BinanceFuturesClient):
        self._client = client

    # ── Public methods ────────────────────────────────────────────────────────

    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: Decimal,
    ) -> OrderResult:
        """Place a MARKET order."""
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": str(quantity),
        }
        logger.info(
            "Placing MARKET order | symbol=%s side=%s qty=%s",
            symbol, side, quantity,
        )
        return self._submit(params)

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: Decimal,
        price: Decimal,
        time_in_force: str = "GTC",
    ) -> OrderResult:
        """Place a LIMIT order."""
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "quantity": str(quantity),
            "price": str(price),
            "timeInForce": time_in_force,
        }
        logger.info(
            "Placing LIMIT order | symbol=%s side=%s qty=%s price=%s tif=%s",
            symbol, side, quantity, price, time_in_force,
        )
        return self._submit(params)

    def place_stop_market_order(
        self,
        symbol: str,
        side: str,
        quantity: Decimal,
        stop_price: Decimal,
    ) -> OrderResult:
        """Place a STOP_MARKET order (bonus order type)."""
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP_MARKET",
            "quantity": str(quantity),
            "stopPrice": str(stop_price),
        }
        logger.info(
            "Placing STOP_MARKET order | symbol=%s side=%s qty=%s stopPrice=%s",
            symbol, side, quantity, stop_price,
        )
        return self._submit(params)

    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: Decimal,
        price: Decimal,
        stop_price: Decimal,
        time_in_force: str = "GTC",
    ) -> OrderResult:
        """Place a STOP (stop-limit) order (bonus order type)."""
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "quantity": str(quantity),
            "price": str(price),
            "stopPrice": str(stop_price),
            "timeInForce": time_in_force,
        }
        logger.info(
            "Placing STOP_LIMIT order | symbol=%s side=%s qty=%s price=%s stopPrice=%s",
            symbol, side, quantity, price, stop_price,
        )
        return self._submit(params)

    # ── Internal ──────────────────────────────────────────────────────────────

    def _submit(self, params: Dict[str, Any]) -> OrderResult:
        try:
            raw = self._client.place_order(**params)
            logger.debug("Raw order response:\n%s", json.dumps(raw, indent=2))
            return OrderResult(
                success=True,
                order_id=raw.get("orderId"),
                symbol=raw.get("symbol"),
                side=raw.get("side"),
                order_type=raw.get("type"),
                status=raw.get("status"),
                orig_qty=raw.get("origQty"),
                executed_qty=raw.get("executedQty"),
                avg_price=raw.get("avgPrice"),
                price=raw.get("price"),
                raw=raw,
            )
        except BinanceClientError as exc:
            logger.error("BinanceClientError: %s", exc)
            return OrderResult(success=False, error=str(exc))
        except ConnectionError as exc:
            logger.error("ConnectionError: %s", exc)
            return OrderResult(success=False, error=f"Network error: {exc}")
        except TimeoutError as exc:
            logger.error("TimeoutError: %s", exc)
            return OrderResult(success=False, error=f"Request timed out: {exc}")
        except Exception as exc:
            logger.exception("Unexpected error placing order: %s", exc)
            return OrderResult(success=False, error=f"Unexpected error: {exc}")
