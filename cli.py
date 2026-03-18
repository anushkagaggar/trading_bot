#!/usr/bin/env python3
"""
cli.py - CLI entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002

  # Limit SELL
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 90000

  # Credentials from environment variables (recommended):
  #   Store BINANCE_API_KEY and BINANCE_API_SECRET in a .env file in project root.
"""

from __future__ import annotations

import argparse
import os
import sys
import textwrap

from dotenv import load_dotenv
load_dotenv()  # loads .env from project root into os.environ

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logging, get_logger
from bot.orders import place_market_order, place_limit_order
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _log_request_summary(args: argparse.Namespace, logger) -> None:
    logger.info("=" * 60)
    logger.info("ORDER REQUEST SUMMARY")
    logger.info("=" * 60)
    logger.info("  Symbol     : %s", args.symbol)
    logger.info("  Side       : %s", args.side)
    logger.info("  Type       : %s", args.type)
    logger.info("  Quantity   : %s", args.quantity)
    if args.price:
        logger.info("  Price      : %s", args.price)
    if args.type == "LIMIT":
        logger.info("  TIF        : %s", args.time_in_force)
    logger.info("=" * 60)


def _log_result(result, logger) -> None:
    logger.info("=" * 60)
    logger.info("ORDER RESPONSE")
    logger.info("=" * 60)
    for line in result.summary_lines():
        if result.success:
            logger.info("  %s", line)
        else:
            logger.error("  %s", line)
    logger.info("=" * 60)


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=textwrap.dedent(
            """\
            Binance Futures Testnet Trading Bot
            ────────────────────────────────────
            Places MARKET or LIMIT orders on Binance Futures Testnet (USDT-M).

            Credentials can be supplied via --api-key / --api-secret flags
            or via the environment variables BINANCE_API_KEY / BINANCE_API_SECRET
            (recommended: store them in a .env file in the project root).
            """
        ),
    )

    # Credentials
    creds = parser.add_argument_group("credentials (env vars preferred)")
    creds.add_argument(
        "--api-key",
        default=os.environ.get("BINANCE_API_KEY", ""),
        help="Binance API key (default: $BINANCE_API_KEY)",
    )
    creds.add_argument(
        "--api-secret",
        default=os.environ.get("BINANCE_API_SECRET", ""),
        help="Binance API secret (default: $BINANCE_API_SECRET)",
    )

    # Order parameters
    order = parser.add_argument_group("order parameters")
    order.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    order.add_argument(
        "--side", required=True, choices=["BUY", "SELL"], help="Order side"
    )
    order.add_argument(
        "--type",
        required=True,
        dest="type",
        choices=["MARKET", "LIMIT"],
        help="Order type",
    )
    order.add_argument("--quantity", required=True, help="Order quantity")
    order.add_argument(
        "--price",
        default=None,
        help="Limit price (required for LIMIT orders)",
    )
    order.add_argument(
        "--time-in-force",
        dest="time_in_force",
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time-in-force for LIMIT orders (default: GTC)",
    )

    # Misc
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Console log verbosity (default: INFO)",
    )

    return parser


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    # --- Logging setup ---
    setup_logging(args.log_level)
    logger = get_logger("cli")
    logger.info("Trading Bot started")

    # --- Validate credentials ---
    if not args.api_key or not args.api_secret:
        logger.error(
            "API credentials missing. Set BINANCE_API_KEY / BINANCE_API_SECRET "
            "in .env or pass --api-key / --api-secret flags."
        )
        return 1

    # --- Validate inputs ---
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.type)
        quantity   = validate_quantity(args.quantity)
        price      = validate_price(args.price, order_type)
    except ValueError as exc:
        logger.error("Input validation failed: %s", exc)
        return 1

    # Normalise args so summary logger is accurate
    args.symbol   = symbol
    args.side     = side
    args.type     = order_type
    args.quantity = quantity
    args.price    = price

    # --- Log request summary ---
    _log_request_summary(args, logger)

    # --- Build client ---
    try:
        client = BinanceClient(args.api_key, args.api_secret)
    except ValueError as exc:
        logger.error("Failed to initialise Binance client: %s", exc)
        return 1

    # --- Dispatch order ---
    logger.info(
        "Dispatching %s %s order | symbol=%s qty=%s",
        order_type, side, symbol, quantity,
    )

    if order_type == "MARKET":
        result = place_market_order(client, symbol, side, quantity)
    else:  # LIMIT
        result = place_limit_order(
            client, symbol, side, quantity,
            price,                  # type: ignore[arg-type]
            args.time_in_force,
        )

    # --- Log result ---
    _log_result(result, logger)

    if result.success:
        logger.info(
            "Order completed successfully | orderId=%s status=%s",
            result.order_id, result.status,
        )
        return 0
    else:
        logger.error("Order failed: %s", result.error_message)
        return 1


if __name__ == "__main__":
    sys.exit(main())