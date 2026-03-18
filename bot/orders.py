"""
Order placement logic.

Each function builds the appropriate parameter set, delegates to the
BinanceClient for the actual HTTP call, then formats and returns a
standardised OrderResult.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------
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
    client_order_id: Optional[str] = None
    raw: Dict[str, Any] = field(default_factory=dict)
    error_message: Optional[str] = None

    def summary_lines(self) -> list[str]:
        lines = []
        if self.success:
            lines.append("✅  Order placed successfully")
            lines.append(f"   Order ID       : {self.order_id}")
            lines.append(f"   Client OID     : {self.client_order_id}")
            lines.append(f"   Symbol         : {self.symbol}")
            lines.append(f"   Side           : {self.side}")
            lines.append(f"   Type           : {self.order_type}")
            lines.append(f"   Status         : {self.status}")
            lines.append(f"   Orig Qty       : {self.orig_qty}")
            lines.append(f"   Executed Qty   : {self.executed_qty}")
            if self.avg_price and self.avg_price != "0":
                lines.append(f"   Avg Fill Price : {self.avg_price}")
            if self.price and self.price != "0":
                lines.append(f"   Limit Price    : {self.price}")
        else:
            lines.append("❌  Order failed")
            lines.append(f"   Reason         : {self.error_message}")
        return lines


# ---------------------------------------------------------------------------
# Internal helper
# ---------------------------------------------------------------------------
def _parse_result(raw: Dict[str, Any]) -> OrderResult:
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
        client_order_id=raw.get("clientOrderId"),
        raw=raw,
    )


# ---------------------------------------------------------------------------
# Order functions
# ---------------------------------------------------------------------------

def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: str,
) -> OrderResult:
    """Place a MARKET order."""
    logger.info(
        "Placing MARKET %s order | symbol=%s qty=%s",
        side, symbol, quantity,
    )
    try:
        raw = client.place_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=quantity,
        )
        result = _parse_result(raw)
        logger.info(
            "MARKET order placed | orderId=%s status=%s executedQty=%s avgPrice=%s",
            result.order_id, result.status, result.executed_qty, result.avg_price,
        )
        return result
    except BinanceAPIError as exc:
        logger.error("BinanceAPIError placing MARKET order: %s", exc)
        return OrderResult(success=False, error_message=str(exc))
    except Exception as exc:
        logger.error("Unexpected error placing MARKET order: %s", exc, exc_info=True)
        return OrderResult(success=False, error_message=f"Unexpected error: {exc}")


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: str,
    price: str,
    time_in_force: str = "GTC",
) -> OrderResult:
    """Place a LIMIT order."""
    logger.info(
        "Placing LIMIT %s order | symbol=%s qty=%s price=%s tif=%s",
        side, symbol, quantity, price, time_in_force,
    )
    try:
        raw = client.place_order(
            symbol=symbol,
            side=side,
            type="LIMIT",
            quantity=quantity,
            price=price,
            timeInForce=time_in_force,
        )
        result = _parse_result(raw)
        logger.info(
            "LIMIT order placed | orderId=%s status=%s price=%s",
            result.order_id, result.status, result.price,
        )
        return result
    except BinanceAPIError as exc:
        logger.error("BinanceAPIError placing LIMIT order: %s", exc)
        return OrderResult(success=False, error_message=str(exc))
    except Exception as exc:
        logger.error("Unexpected error placing LIMIT order: %s", exc, exc_info=True)
        return OrderResult(success=False, error_message=f"Unexpected error: {exc}")