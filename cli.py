"""Typer CLI entrypoint for the Binance Futures Testnet trading bot."""

from __future__ import annotations

from typing import Any

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.client import BinanceFuturesClient
from bot.orders import OrderResult
from bot.orders import place_order as place_order_service

app = typer.Typer(name="trading-bot", help="Binance Futures Testnet CLI", rich_markup_mode="rich")
console = Console()


def _format_number(value: float | None) -> str:
    """Format optional numeric values for display."""
    if value is None:
        return "-"
    return f"{value:.8f}".rstrip("0").rstrip(".")


def _safe_float(value: Any) -> float:
    """Safely parse values for display-oriented account output."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _render_order_request_panel(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
) -> None:
    """Render the pending order summary panel."""
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold yellow")
    table.add_column(style="white")

    table.add_row("Symbol", symbol)
    table.add_row("Side", side)
    table.add_row("Type", order_type)
    table.add_row("Quantity", _format_number(quantity))
    table.add_row("Price", "MARKET" if price is None else _format_number(price))

    panel = Panel(
        table,
        title="[bold yellow]Order Request Summary[/bold yellow]",
        border_style="yellow",
    )
    console.print(panel)


def _render_success_panel(result: OrderResult) -> None:
    """Render successful order details panel."""
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold green")
    table.add_column(style="white")

    table.add_row("Order ID", str(result.order_id or "-"))
    table.add_row("Symbol", result.symbol or "-")
    table.add_row("Side", result.side or "-")
    table.add_row("Type", result.type or "-")
    table.add_row("Status", result.status or "-")
    table.add_row("Executed Qty", _format_number(result.executed_qty))
    table.add_row("Avg Price", _format_number(result.avg_price))

    panel = Panel(table, title="[bold green]Order Confirmed[/bold green]", border_style="green")
    console.print(panel)
    console.print("[bold green]? Order placed successfully[/bold green]")


def _render_failure_panel(result: OrderResult) -> None:
    """Render failed order details panel."""
    error_message = result.error_message or "Unknown error"
    panel = Panel(error_message, title="[bold red]Order Failed[/bold red]", border_style="red")
    console.print(panel)
    console.print("[bold red]? Order failed[/bold red]")


@app.command()
def place(
    symbol: str = typer.Argument(..., help="Trading pair symbol, for example BTCUSDT"),
    side: str = typer.Argument(..., help="Order side: BUY or SELL"),
    order_type: str = typer.Option(..., "--type", "-t", help="Order type: MARKET or LIMIT"),
    quantity: float = typer.Option(..., "--qty", "-q", help="Order quantity"),
    price: float | None = typer.Option(None, "--price", "-p", help="Price for LIMIT orders"),
) -> None:
    """Place a Futures Testnet order."""
    _render_order_request_panel(symbol, side, order_type, quantity, price)

    result = place_order_service(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
    )

    if result.success:
        _render_success_panel(result)
        return

    _render_failure_panel(result)
    raise typer.Exit(code=1)


@app.command()
def account() -> None:
    """Show key account balances from Futures Testnet."""
    try:
        account_info = BinanceFuturesClient().get_account_info()
    except Exception as exc:  # noqa: BLE001
        panel = Panel(
            str(exc),
            title="[bold red]Account Lookup Failed[/bold red]",
            border_style="red",
        )
        console.print(panel)
        raise typer.Exit(code=1) from exc

    assets = account_info.get("assets", [])
    usdt: dict[str, Any] = next(
        (
            asset
            for asset in assets
            if isinstance(asset, dict) and asset.get("asset") == "USDT"
        ),
        {},
    )

    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan")
    table.add_column(style="white")

    table.add_row("Asset", str(usdt.get("asset", "USDT")))
    table.add_row(
        "Available Balance",
        _format_number(_safe_float(usdt.get("availableBalance", 0.0))),
    )
    table.add_row(
        "Wallet Balance",
        _format_number(_safe_float(usdt.get("walletBalance", 0.0))),
    )
    table.add_row(
        "Unrealized PnL",
        _format_number(_safe_float(usdt.get("unrealizedProfit", 0.0))),
    )

    panel = Panel(table, title="[bold cyan]Futures Account (USDT)[/bold cyan]", border_style="cyan")
    console.print(panel)


if __name__ == "__main__":
    app()