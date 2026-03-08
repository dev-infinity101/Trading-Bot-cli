"""Input validation helpers for order placement."""

from __future__ import annotations

from bot.logging_config import get_logger

logger = get_logger(__name__)


def validate_symbol(symbol: str) -> str:
    """Normalize and validate a futures trading symbol."""
    logger.debug("Validating symbol input: %r", symbol)
    normalized = symbol.strip().upper()

    if not normalized:
        raise ValueError("Symbol is required and cannot be empty.")

    logger.debug("Validated symbol: %s", normalized)
    return normalized


def validate_side(side: str) -> str:
    """Validate order side and return canonical uppercase value."""
    logger.debug("Validating side input: %r", side)
    normalized = side.strip().upper()

    if normalized not in {"BUY", "SELL"}:
        raise ValueError("Side must be BUY or SELL.")

    logger.debug("Validated side: %s", normalized)
    return normalized


def validate_order_type(order_type: str) -> str:
    """Validate order type and return canonical uppercase value."""
    logger.debug("Validating order type input: %r", order_type)
    normalized = order_type.strip().upper()

    if normalized not in {"MARKET", "LIMIT"}:
        raise ValueError("Order type must be MARKET or LIMIT.")

    logger.debug("Validated order type: %s", normalized)
    return normalized


def validate_quantity(quantity: float) -> float:
    """Validate quantity as a positive numeric value."""
    logger.debug("Validating quantity input: %r", quantity)

    try:
        normalized = float(quantity)
    except (TypeError, ValueError) as exc:
        raise ValueError("Quantity must be a number greater than 0.") from exc

    if normalized <= 0:
        raise ValueError("Quantity must be greater than 0.")

    logger.debug("Validated quantity: %s", normalized)
    return normalized


def validate_price(price: float | None, order_type: str) -> float | None:
    """Validate price based on order type rules."""
    canonical_order_type = validate_order_type(order_type)
    logger.debug("Validating price input: %r for order type: %s", price, canonical_order_type)

    if canonical_order_type == "LIMIT":
        if price is None:
            raise ValueError("Price is required for LIMIT orders.")

        try:
            normalized_price = float(price)
        except (TypeError, ValueError) as exc:
            raise ValueError("Price must be a number greater than 0 for LIMIT orders.") from exc

        if normalized_price <= 0:
            raise ValueError("Price must be greater than 0 for LIMIT orders.")

        logger.debug("Validated limit price: %s", normalized_price)
        return normalized_price

    if price is not None:
        raise ValueError("Price must not be provided for MARKET orders.")

    logger.debug("Validated market price: None")
    return None