from __future__ import annotations

from .client import BinanceFuturesClient, BinanceClientError
from .logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
) -> dict:
    """
    Route an order through the Binance Futures client and return the response dict.
    All validation is expected to have been done before calling this.
    """
    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        return response
    except BinanceClientError:
        raise
    except Exception as exc:
        logger.exception("Unexpected error while placing order: %s", exc)
        raise


def format_order_summary(params: dict) -> str:
    lines = [
        "",
        "┌─────────────────────────────────────┐",
        "│         ORDER REQUEST SUMMARY        │",
        "├─────────────────────────────────────┤",
    ]
    for k, v in params.items():
        if v is not None:
            lines.append(f"│  {k:<18}: {str(v):<16} │")
    lines.append("└─────────────────────────────────────┘")
    return "\n".join(lines)


def format_order_response(response: dict) -> str:
    fields = [
        ("orderId",     response.get("orderId", "N/A")),
        ("symbol",      response.get("symbol", "N/A")),
        ("side",        response.get("side", "N/A")),
        ("type",        response.get("type", "N/A")),
        ("status",      response.get("status", "N/A")),
        ("executedQty", response.get("executedQty", "0")),
        ("avgPrice",    response.get("avgPrice", "N/A")),
        ("price",       response.get("price", "N/A")),
    ]
    lines = [
        "",
        "┌─────────────────────────────────────┐",
        "│         ORDER RESPONSE DETAILS       │",
        "├─────────────────────────────────────┤",
    ]
    for label, value in fields:
        lines.append(f"│  {label:<18}: {str(value):<16} │")
    lines.append("└─────────────────────────────────────┘")
    return "\n".join(lines)
