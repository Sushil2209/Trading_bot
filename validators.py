"""
Input validation for CLI parameters before they reach the API layer.
Raises ValueError with a human-readable message on bad input.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Optional


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET", "STOP"}


def validate_symbol(symbol: str) -> str:
    """
    Ensure symbol is a non-empty uppercase string (e.g., BTCUSDT).
    """
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValueError("Symbol cannot be empty.")
    if not symbol.isalnum():
        raise ValueError(f"Symbol '{symbol}' must be alphanumeric (e.g., BTCUSDT).")
    return symbol


def validate_side(side: str) -> str:
    """
    Ensure side is BUY or SELL.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(f"Side must be one of {VALID_SIDES}, got '{side}'.")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Ensure order type is one of the supported types.
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Order type must be one of {VALID_ORDER_TYPES}, got '{order_type}'."
        )
    return order_type


def validate_quantity(quantity: str) -> Decimal:
    """
    Parse and validate quantity — must be a positive number.
    """
    try:
        qty = Decimal(str(quantity))
    except InvalidOperation:
        raise ValueError(f"Quantity '{quantity}' is not a valid number.")
    if qty <= 0:
        raise ValueError(f"Quantity must be greater than 0, got {qty}.")
    return qty


def validate_price(price: Optional[str], order_type: str) -> Optional[Decimal]:
    """
    - LIMIT / STOP orders  → price is required and must be > 0.
    - MARKET orders        → price must be None / not supplied.
    """
    if order_type in ("LIMIT", "STOP"):
        if price is None:
            raise ValueError(f"Price is required for {order_type} orders.")
        try:
            p = Decimal(str(price))
        except InvalidOperation:
            raise ValueError(f"Price '{price}' is not a valid number.")
        if p <= 0:
            raise ValueError(f"Price must be greater than 0, got {p}.")
        return p
    # MARKET / STOP_MARKET
    if price is not None:
        raise ValueError(
            f"Price should not be provided for {order_type} orders; omit --price."
        )
    return None


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[Decimal]:
    """
    Stop price is required for STOP / STOP_MARKET orders.
    """
    if order_type in ("STOP", "STOP_MARKET"):
        if stop_price is None:
            raise ValueError(f"--stop-price is required for {order_type} orders.")
        try:
            sp = Decimal(str(stop_price))
        except InvalidOperation:
            raise ValueError(f"Stop price '{stop_price}' is not a valid number.")
        if sp <= 0:
            raise ValueError(f"Stop price must be greater than 0, got {sp}.")
        return sp
    return None
