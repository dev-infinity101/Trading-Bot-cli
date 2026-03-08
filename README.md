# Trading Bot (Binance Futures Testnet)

A Python CLI trading bot for placing USDT-M Futures Testnet MARKET and LIMIT orders through Binance.

## Prerequisites

- Python 3.10+
- Binance Futures Testnet account: <https://demo.binance.com>
- Binance Testnet API key and secret

## Setup

1. Clone the repository and enter the project:

```bash
git clone <your-repo-url>
cd trading_bot
```

2. Create and activate virtual environment:

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure environment variables:

```bash
cp .env.example .env
# Edit .env and fill your Binance testnet credentials
```

## Usage

### Help

```bash
python cli.py --help
```

### Place Orders

Market Buy:

```bash
python cli.py place BTCUSDT BUY --type MARKET --qty 0.001
```

Market Sell:

```bash
python cli.py place BTCUSDT SELL --type MARKET --qty 0.001
```

Limit Buy:

```bash
python cli.py place BTCUSDT BUY --type LIMIT --qty 0.001 --price 50000
```

Limit Sell:

```bash
python cli.py place BTCUSDT SELL --type LIMIT --qty 0.001 --price 70000
```

### Account Check

```bash
python cli.py account
```

## Example Output

```text
?-------------------------- Order Request Summary --------------------------?
� Symbol     BTCUSDT                                                        �
� Side       BUY                                                            �
� Type       MARKET                                                         �
� Quantity   0.001                                                          �
� Price      MARKET                                                         �
?----------------------------------------------------------------------------?
?----------------------------- Order Confirmed -----------------------------?
� Order ID       123456789                                                  �
� Symbol         BTCUSDT                                                    �
� Side           BUY                                                        �
� Type           MARKET                                                     �
� Status         FILLED                                                     �
� Executed Qty   0.001                                                      �
� Avg Price      64250.1                                                    �
?----------------------------------------------------------------------------?
? Order placed successfully
```

## Project Structure

```text
trading_bot/
  bot/
    __init__.py            # Package exports
    client.py              # Binance Futures API wrapper
    orders.py              # Business logic + exception mapping
    validators.py          # Pure validation utilities
    logging_config.py      # Logger factory + rotating file handlers
  cli.py                   # Typer + Rich command-line interface
  .env.example             # Environment template
  .gitignore               # Ignore local secrets/runtime files
  README.md                # Project documentation
  requirements.txt         # Pinned dependencies
  logs/                    # Created at runtime; includes bot.log
```

## Assumptions

- Targets USDT-M Futures Demo Trading only (demo.binance.com)
- No position management or order cancellation
- Minimum order notional: $100 USDT (Binance exchange rule)
- Tested on Python 3.10+, Windows 11

## Log Files

- Runtime logs are written to `logs/bot.log`.
- The log captures validation steps, request payloads, raw responses, order summaries, and errors.
- API keys and secrets are never logged.

## Quality Checks

```bash
ruff check .
mypy .
```