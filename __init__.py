"""
trading_bot.bot – Binance Futures Testnet trading bot package.
"""
from .client import BinanceFuturesClient, BinanceClientError
from .orders import OrderManager, OrderResult
from .validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)
from .logging_config import setup_logger

__all__ = [
    "BinanceFuturesClient",
    "BinanceClientError",
    "OrderManager",
    "OrderResult",
    "validate_symbol",
    "validate_side",
    "validate_order_type",
    "validate_quantity",
    "validate_price",
    "validate_stop_price",
    "setup_logger",
]
