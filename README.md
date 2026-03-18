# 📈 Binance Futures Testnet Trading Bot

A clean, structured Python CLI application for placing orders on the **Binance Futures Testnet (USDT-M)**.  
Supports Market and Limit orders with full input validation, structured logging, and proper error handling.

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package metadata
│   ├── client.py            # Binance REST client (auth, signing, HTTP)
│   ├── orders.py            # Order placement logic + OrderResult dataclass
│   ├── validators.py        # Input validation helpers
│   └── logging_config.py   # File + console logging setup
├── cli.py                   # CLI entry point (argparse)
├── logs/
│   └── trading_bot.log      # Auto-created on first run
├── .env                     # Your API credentials (never commit this)
├── .gitignore
├── README.md
└── requirements.txt
```

---

## ⚙️ Setup

### 1. Clone / download the project

```bash
git clone https://github.com/your-username/trading-bot.git
cd trading_bot
```

### 2. Create a virtual environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Binance Futures Testnet credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Click **API Key** → generate a new key pair
4. Copy your **API Key** and **Secret Key**

### 5. Create a `.env` file in the project root

```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

> ⚠️ Never commit this file. It is already listed in `.gitignore`.

---

## 🚀 How to Run

### Basic syntax

```bash
python cli.py --symbol SYMBOL --side BUY|SELL --type TYPE --quantity QTY [--price PRICE]
```

> Credentials are loaded automatically from your `.env` file.

---

### ▶️ 1. MARKET BUY

Places a market order that fills immediately at the current testnet price.

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
```

---

### ▶️ 2. MARKET SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.002
```

---

### ▶️ 3. LIMIT BUY

Places a buy order at a specific price. The price must be **below** the current market price so it sits in the order book.

> ⚠️ **Testnet note:** The testnet enforces a maximum LIMIT price cap (e.g. ~$75,000 for BTCUSDT). Always set your LIMIT BUY price below the current testnet market price to avoid a `-4016` error.

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.002 --price 74000
```

---

### ▶️ 4. LIMIT SELL

Places a sell order at a specific price. Set the price **above** the current market price so it sits as `NEW` in the order book.

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 90000
```

---

### ▶️ 5. Passing credentials inline (alternative to .env)

```bash
python cli.py \
  --api-key YOUR_KEY \
  --api-secret YOUR_SECRET \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.002
```

---

### ▶️ 6. Enable verbose DEBUG logging

Shows full API request and response details in the console.

```bash
python cli.py --log-level DEBUG --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
```

---

## 📋 All CLI Options

| Flag | Required | Description |
|------|----------|-------------|
| `--symbol` | ✅ | Trading pair (e.g. `BTCUSDT`, `ETHUSDT`) |
| `--side` | ✅ | `BUY` or `SELL` |
| `--type` | ✅ | `MARKET` or `LIMIT` |
| `--quantity` | ✅ | Order quantity — must be > 0 and meet Binance's minimum notional ($100) |
| `--price` | For LIMIT only | Limit price (not needed for MARKET) |
| `--time-in-force` | No | `GTC` (default), `IOC`, `FOK` — applies to LIMIT orders only |
| `--api-key` | No* | Binance API key (*uses `.env` by default) |
| `--api-secret` | No* | Binance API secret (*uses `.env` by default) |
| `--log-level` | No | `DEBUG`, `INFO` (default), `WARNING`, `ERROR` |

---

## ⚠️ Common Errors & Fixes

| Error Code | Message | Fix |
|------------|---------|-----|
| `-4164` | Order's notional must be ≥ 100 | Increase quantity (e.g. `0.002` for BTCUSDT) |
| `-4016` | Limit price can't be higher than X | Set LIMIT BUY price below the cap shown in the error |
| `-1111` | Precision is over the maximum | Round quantity to 3 decimal places for BTCUSDT |
| `-2014` | API key format invalid | Check your `.env` file for typos |
| `-1021` | Timestamp out of range | Sync your system clock |

---

## 📊 Sample Output

```
2026-03-19 00:18:00 | INFO | cli | ============================================================
2026-03-19 00:18:00 | INFO | cli | ORDER REQUEST SUMMARY
2026-03-19 00:18:00 | INFO | cli | ============================================================
2026-03-19 00:18:00 | INFO | cli |   Symbol     : BTCUSDT
2026-03-19 00:18:00 | INFO | cli |   Side       : BUY
2026-03-19 00:18:00 | INFO | cli |   Type       : MARKET
2026-03-19 00:18:00 | INFO | cli |   Quantity   : 0.002
2026-03-19 00:18:00 | INFO | cli | ============================================================
2026-03-19 00:18:00 | INFO | bot.orders | Placing MARKET BUY order | symbol=BTCUSDT qty=0.002
2026-03-19 00:18:01 | INFO | bot.orders | MARKET order placed | orderId=12860340871 status=NEW executedQty=0.000 avgPrice=0.00
2026-03-19 00:18:01 | INFO | cli | ============================================================
2026-03-19 00:18:01 | INFO | cli | ORDER RESPONSE
2026-03-19 00:18:01 | INFO | cli | ============================================================
2026-03-19 00:18:01 | INFO | cli |   ✅  Order placed successfully
2026-03-19 00:18:01 | INFO | cli |      Order ID       : 12860340871
2026-03-19 00:18:01 | INFO | cli |      Symbol         : BTCUSDT
2026-03-19 00:18:01 | INFO | cli |      Side           : BUY
2026-03-19 00:18:01 | INFO | cli |      Status         : NEW
2026-03-19 00:18:01 | INFO | cli |      Orig Qty       : 0.002
2026-03-19 00:18:01 | INFO | cli |      Executed Qty   : 0.000
2026-03-19 00:18:01 | INFO | cli | ============================================================
```

---

## 📝 Logging

- All logs are written to `logs/trading_bot.log` automatically on first run.
- The file rotates at 5 MB with up to 3 backups kept.
- Console output respects `--log-level` (default: `INFO`).
- The log file always captures `DEBUG`-level entries including full API request params and response bodies.
- API signatures are **never logged** for security.

---

## 🏗️ Architecture

| Layer | File | Responsibility |
|-------|------|----------------|
| CLI | `cli.py` | Argument parsing, input orchestration, logging output |
| Orders | `bot/orders.py` | Order type logic, `OrderResult` dataclass |
| Client | `bot/client.py` | HTTP calls, HMAC-SHA256 signing, error handling |
| Validators | `bot/validators.py` | Input sanitisation and type coercion |
| Logging | `bot/logging_config.py` | Rotating file + console dual-handler setup |

---

## ⚠️ Assumptions & Notes

1. **Testnet only** – Base URL is hardcoded to `https://testnet.binancefuture.com`. Do **not** use real API credentials.
2. **Minimum notional** – Each order must be worth at least **$100**. Use `0.002` BTC or more.
3. **LIMIT BUY price cap** – The testnet enforces a maximum price for LIMIT BUY orders (visible in the `-4016` error). Always set your price below that cap.
4. **LIMIT SELL price** – Set above the current market price so the order rests as `NEW` in the book.
5. **Quantity precision** – BTCUSDT supports up to 3 decimal places (e.g. `0.002`).
6. **Position mode** – Uses default one-way (`BOTH`) position mode. Hedge mode is not supported.
7. **Conditional order types** – STOP_MARKET, TAKE_PROFIT_MARKET, and TRAILING_STOP_MARKET require Binance's Algo Order API (`/fapi/v1/order/algo`), which is unavailable on the Futures Testnet standard endpoint. Only MARKET and LIMIT are supported.

---

## 🔧 Error Handling

| Scenario | Behaviour |
|----------|-----------|
| Missing required flag | `argparse` error with usage hint |
| Invalid symbol / side / type | Validation error logged, exit code 1 |
| Negative or zero quantity | Validation error logged, exit code 1 |
| Missing price for LIMIT | Validation error logged, exit code 1 |
| Binance API error (4xx) | Error code + message logged, exit code 1 |
| Network timeout / failure | Exception logged with URL, exit code 1 |
| Invalid API credentials | Binance `-2014`/`-1002` caught and logged gracefully |

---

## 📦 requirements.txt

```
requests>=2.31.0
python-dotenv>=1.0.0
```