#!/usr/bin/env python3
"""
cli.py – Command-line entry point for the Binance Futures Testnet trading bot.

Usage examples:
  # Market BUY
  python cli.py --api-key KEY --api-secret SECRET \\
                --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python cli.py --api-key KEY --api-secret SECRET \\
                --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000

  # Stop-Market BUY (bonus)
  python cli.py --api-key KEY --api-secret SECRET \\
                --symbol BTCUSDT --side BUY --type STOP_MARKET \\
                --quantity 0.001 --stop-price 60000

  # Stop-Limit SELL (bonus)
  python cli.py --api-key KEY --api-secret SECRET \\
                --symbol BTCUSDT --side SELL --type STOP \\
                --quantity 0.001 --price 58000 --stop-price 59000

  # Use environment variables instead of flags:
  export BINANCE_API_KEY=your_key
  export BINANCE_API_SECRET=your_secret
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
"""

from __future__ import annotations

import argparse
import os
import sys

from bot import (
    BinanceFuturesClient,
    OrderManager,
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
    setup_logger,
)

logger = setup_logger("trading_bot.cli")


# ── Argument parser ───────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet – order placement CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # Credentials (can also come from environment variables)
    creds = parser.add_argument_group("API credentials")
    creds.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY", ""),
        help="Binance API key (or set BINANCE_API_KEY env var)",
    )
    creds.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET", ""),
        help="Binance API secret (or set BINANCE_API_SECRET env var)",
    )

    # Order parameters
    order = parser.add_argument_group("Order parameters")
    order.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    order.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        type=str.upper,
        help="Order direction: BUY or SELL",
    )
    order.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET", "STOP"],
        type=str.upper,
        help="Order type",
    )
    order.add_argument("--quantity", required=True, help="Order quantity (e.g., 0.001)")
    order.add_argument(
        "--price",
        default=None,
        help="Limit price – required for LIMIT / STOP orders",
    )
    order.add_argument(
        "--stop-price",
        dest="stop_price",
        default=None,
        help="Stop trigger price – required for STOP / STOP_MARKET orders",
    )
    order.add_argument(
        "--time-in-force",
        dest="time_in_force",
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time-in-force for LIMIT / STOP orders (default: GTC)",
    )

    return parser


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    # ── Print request summary ─────────────────────────────────────────────────
    print("\n" + "═" * 52)
    print("  🤖  Binance Futures Testnet – Trading Bot")
    print("═" * 52)

    # ── Validate inputs ───────────────────────────────────────────────────────
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValueError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"\n❌  Validation error: {exc}\n")
        return 1

    # ── Print order request summary ───────────────────────────────────────────
    print("\n📋  Order Request Summary")
    print("─" * 52)
    print(f"  Symbol       : {symbol}")
    print(f"  Side         : {side}")
    print(f"  Type         : {order_type}")
    print(f"  Quantity     : {quantity}")
    if price is not None:
        print(f"  Price        : {price}")
    if stop_price is not None:
        print(f"  Stop Price   : {stop_price}")
    if order_type in ("LIMIT", "STOP"):
        print(f"  TimeInForce  : {args.time_in_force}")
    print("─" * 52)

    logger.info(
        "Order request | symbol=%s side=%s type=%s qty=%s price=%s stopPrice=%s",
        symbol, side, order_type, quantity, price, stop_price,
    )

    # ── Validate credentials ──────────────────────────────────────────────────
    if not args.api_key or not args.api_secret:
        msg = (
            "API key/secret not provided. "
            "Use --api-key / --api-secret or set "
            "BINANCE_API_KEY / BINANCE_API_SECRET environment variables."
        )
        logger.error(msg)
        print(f"\n❌  {msg}\n")
        return 1

    # ── Build client and dispatch order ───────────────────────────────────────
    try:
        client = BinanceFuturesClient(api_key=args.api_key, api_secret=args.api_secret)
    except ValueError as exc:
        logger.error("Client init failed: %s", exc)
        print(f"\n❌  {exc}\n")
        return 1

    manager = OrderManager(client)

    print("\n⏳  Submitting order to Binance Futures Testnet…")

    if order_type == "MARKET":
        result = manager.place_market_order(symbol, side, quantity)

    elif order_type == "LIMIT":
        result = manager.place_limit_order(
            symbol, side, quantity, price, args.time_in_force  # type: ignore[arg-type]
        )

    elif order_type == "STOP_MARKET":
        result = manager.place_stop_market_order(symbol, side, quantity, stop_price)  # type: ignore[arg-type]

    elif order_type == "STOP":
        result = manager.place_stop_limit_order(
            symbol, side, quantity, price, stop_price, args.time_in_force  # type: ignore[arg-type]
        )

    else:
        logger.error("Unhandled order type: %s", order_type)
        print(f"\n❌  Unhandled order type: {order_type}\n")
        return 1

    # ── Display result ────────────────────────────────────────────────────────
    result.print_summary()

    if result.success:
        logger.info(
            "Order result | orderId=%s status=%s executedQty=%s avgPrice=%s",
            result.order_id,
            result.status,
            result.executed_qty,
            result.avg_price,
        )
        return 0
    else:
        return 1


if __name__ == "__main__":
    sys.exit(main())
