"""Business logic for validating and placing futures orders."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.client import BinanceFuturesClient
from bot.logging_config import get_logger
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = get_logger(__name__)


@dataclass(slots=True)
class OrderResult:
    """Normalized order result returned to the CLI layer."""

    success: bool
    order_id: int | None
    symbol: str | None
    side: str | None
    type: str | None
    quantity: float | None
    price: float | None
    status: str | None
    executed_qty: float | None
    avg_price: float | None
    error_message: str | None

    def to_dict(self) -> dict[str, Any]:
        """Return the result as a dictionary for interoperability."""
        return asdict(self)


def _as_float(value: Any) -> float | None:
    """Convert Binance numeric field to float when possible."""
    if value in (None, ""):
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _as_int(value: Any) -> int | None:
    """Convert Binance integer field to int when possible."""
    if value in (None, ""):
        return None

    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _failed_result(
    message: str,
    symbol: str | None,
    side: str | None,
    order_type: str | None,
    quantity: float | None,
    price: float | None,
) -> OrderResult:
    """Build a consistent failed order result."""
    return OrderResult(
        success=False,
        order_id=None,
        symbol=symbol,
        side=side,
        type=order_type,
        quantity=quantity,
        price=price,
        status=None,
        executed_qty=None,
        avg_price=None,
        error_message=message,
    )


def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
) -> OrderResult:
    """Validate input, place order, and always return a normalized result."""
    logger.info(
        "Placing %s %s order: %s %s @ %s",
        order_type.upper(),
        side.upper(),
        quantity,
        symbol,
        price,
    )

    try:
        validated_symbol = validate_symbol(symbol)
        validated_side = validate_side(side)
        validated_order_type = validate_order_type(order_type)
        validated_quantity = validate_quantity(quantity)
        validated_price = validate_price(price, validated_order_type)
    except ValueError as exc:
        message = str(exc)
        logger.error("Order validation failed: %s", message)
        return _failed_result(message, symbol, side, order_type, quantity, price)

    try:
        raw_response = BinanceFuturesClient().place_order(
            symbol=validated_symbol,
            side=validated_side,
            order_type=validated_order_type,
            quantity=validated_quantity,
            price=validated_price,
        )
    except BinanceAPIException as exc:
        api_message = getattr(exc, "message", str(exc))
        message = f"Binance API error ({exc.status_code}): {api_message}"
        logger.error(message)
        return _failed_result(
            message,
            validated_symbol,
            validated_side,
            validated_order_type,
            validated_quantity,
            validated_price,
        )
    except BinanceRequestException as exc:
        request_message = getattr(exc, "message", str(exc))
        message = f"Binance request error: {request_message}"
        logger.error(message)
        return _failed_result(
            message,
            validated_symbol,
            validated_side,
            validated_order_type,
            validated_quantity,
            validated_price,
        )
    except Exception as exc:  # noqa: BLE001
        message = f"Unexpected error: {exc}"
        logger.critical(message, exc_info=True)
        return _failed_result(
            message,
            validated_symbol,
            validated_side,
            validated_order_type,
            validated_quantity,
            validated_price,
        )

    result = OrderResult(
        success=True,
        order_id=_as_int(raw_response.get("orderId")),
        symbol=str(raw_response.get("symbol", validated_symbol)),
        side=str(raw_response.get("side", validated_side)),
        type=str(raw_response.get("type", validated_order_type)),
        quantity=_as_float(raw_response.get("origQty")) or validated_quantity,
        price=_as_float(raw_response.get("price"))
        if validated_order_type == "LIMIT"
        else validated_price,
        status=str(raw_response.get("status", "UNKNOWN")),
        executed_qty=_as_float(raw_response.get("executedQty")),
        avg_price=_as_float(raw_response.get("avgPrice")),
        error_message=None,
    )

    logger.info("Order placed successfully: order_id=%s status=%s", result.order_id, result.status)
    return result