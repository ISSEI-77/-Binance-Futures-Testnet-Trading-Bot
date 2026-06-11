#!/usr/bin/env python3
"""
cli.py — Entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
  python cli.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.001
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT  --quantity 0.001 --price 50000
  python cli.py --symbol BTCUSDT --side BUY  --type STOP_MARKET --quantity 0.001 --stop-price 58000
"""

from __future__ import annotations

import argparse
import os
import sys

from bot.client import BinanceFuturesClient, BinanceClientError
from bot.logging_config import setup_logger
from bot.orders import format_order_response, format_order_summary, place_order
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = setup_logger("trading_bot.cli")


def get_credentials() -> tuple[str, str]:
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print(
            "\n[ERROR] Missing API credentials.\n"
            "Set environment variables before running:\n"
            "  export BINANCE_API_KEY=your_key\n"
            "  export BINANCE_API_SECRET=your_secret\n"
        )
        sys.exit(1)

    return api_key, api_secret


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot — place MARKET, LIMIT, or STOP_MARKET orders.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python cli.py --symbol BTCUSDT --side BUY  --type MARKET     --quantity 0.001\n"
            "  python cli.py --symbol BTCUSDT --side SELL --type LIMIT      --quantity 0.001 --price 50000\n"
            "  python cli.py --symbol BTCUSDT --side BUY  --type STOP_MARKET --quantity 0.001 --stop-price 58000\n"
        ),
    )
    parser.add_argument("--symbol",     required=True,  help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",       required=True,  help="BUY or SELL")
    parser.add_argument("--type",       required=True,  dest="order_type", help="MARKET | LIMIT | STOP_MARKET")
    parser.add_argument("--quantity",   required=True,  help="Order quantity (positive float)")
    parser.add_argument("--price",      required=False, default=None, help="Limit price (required for LIMIT orders)")
    parser.add_argument("--stop-price", required=False, default=None, dest="stop_price", help="Stop price (required for STOP_MARKET orders)")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # ── Validate inputs ──────────────────────────────────────────────
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.quantity)

        # Price logic
        price: float | None = None
        stop_price: float | None = None

        if order_type == "LIMIT":
            price = validate_price(args.price, order_type)

        elif order_type == "STOP_MARKET":
            if args.stop_price is None:
                raise ValidationError("--stop-price is required for STOP_MARKET orders.")
            stop_price = validate_price(args.stop_price, order_type)

    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"\n[VALIDATION ERROR] {exc}\n")
        sys.exit(1)

    # ── Build request summary ────────────────────────────────────────
    summary_params = {
        "symbol":     symbol,
        "side":       side,
        "type":       order_type,
        "quantity":   quantity,
        "price":      price,
        "stop_price": stop_price,
    }
    logger.info("Order params validated: %s", {k: v for k, v in summary_params.items() if v is not None})
    print(format_order_summary({k: v for k, v in summary_params.items() if v is not None}))

    # ── Connect and place order ──────────────────────────────────────
    api_key, api_secret = get_credentials()
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)

    try:
        response = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except BinanceClientError as exc:
        logger.error("Order failed: %s", exc)
        print(f"\n[FAILED] Order was NOT placed.\nReason: {exc}\n")
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
        print(f"\n[ERROR] Unexpected error: {exc}\n")
        sys.exit(1)

    print(format_order_response(response))
    print("\n[SUCCESS] Order placed successfully!\n")


if __name__ == "__main__":
    main()
