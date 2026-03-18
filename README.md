# 📈 Binance Futures Testnet Trading Bot

A clean, structured Python CLI application for placing orders on the **Binance Futures Testnet (USDT-M)**.  
Supports Market, Limit, and Stop-Market orders with full input validation, structured logging, and proper error handling.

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
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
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

### 5. Set credentials (recommended: environment variables)

```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

Or pass them as flags (see examples below).

---

## 🚀 How to Run

### Basic syntax

```bash
python cli.py [credentials] --symbol SYMBOL --side BUY|SELL --type TYPE --quantity QTY [options]
```

### ▶️ Place a MARKET BUY order

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### ▶️ Place a LIMIT SELL order

```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 86000
```

### ▶️ Place a second LIMIT BUY order (different symbol)

```bash
python cli.py \
  --symbol ETHUSDT \
  --side BUY \
  --type LIMIT \
  --quantity 0.05 \
  --price 1800
```

### ▶️ Passing credentials inline (instead of env vars)

```bash
python cli.py \
  --api-key YOUR_KEY \
  --api-secret YOUR_SECRET \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### ▶️ Enable verbose (DEBUG) logging to console

```bash
python cli.py --log-level DEBUG --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

---

## 📋 All CLI Options

| Flag | Required | Description |
|------|----------|-------------|
| `--symbol` | ✅ | Trading pair (e.g. `BTCUSDT`, `ETHUSDT`) |
| `--side` | ✅ | `BUY` or `SELL` |
| `--type` | ✅ | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | ✅ | Order quantity (positive decimal) |
| `--price` | For LIMIT | Limit price |
| `--time-in-force` | No | `GTC` (default), `IOC`, `FOK` |
| `--api-key` | No* | Binance API key (*or env var) |
| `--api-secret` | No* | Binance API secret (*or env var) |
| `--log-level` | No | `DEBUG`, `INFO` (default), `WARNING`, `ERROR` |

---

## 📊 Sample Output

```
────────────────────────────────────────────────────────────
  📋  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
────────────────────────────────────────────────────────────
────────────────────────────────────────────────────────────
  📊  ORDER RESPONSE
────────────────────────────────────────────────────────────
  ✅  Order placed successfully
     Order ID       : 4751829301
     Client OID     : web_a2b3c4d5e6f7g8h9
     Symbol         : BTCUSDT
     Side           : BUY
     Type           : MARKET
     Status         : FILLED
     Orig Qty       : 0.001
     Executed Qty   : 0.001
     Avg Fill Price : 84312.50
────────────────────────────────────────────────────────────
```

---

## 📝 Logging

- Logs are written to `logs/trading_bot.log` automatically on first run.
- The file rotates at 5 MB with up to 3 backups.
- Console output respects `--log-level` (default: `INFO`).
- The file always captures `DEBUG`-level entries (full request/response details).

---

## 🏗️ Architecture

| Layer | File | Responsibility |
|-------|------|----------------|
| CLI | `cli.py` | Argument parsing, user I/O, orchestration |
| Orders | `bot/orders.py` | Order type logic, result formatting |
| Client | `bot/client.py` | HTTP calls, HMAC signing, error handling |
| Validators | `bot/validators.py` | Input sanitisation, type coercion |
| Logging | `bot/logging_config.py` | Dual-handler logging setup |

---

## ⚠️ Assumptions & Notes

1. **Testnet only** – The base URL is hardcoded to `https://testnet.binancefuture.com`. Do **not** use real API credentials.
2. **Quantity precision** – Binance enforces symbol-specific lot sizes. If you get a `-1111` error, adjust your quantity to match the symbol's step size (e.g. `0.001` for BTCUSDT).
3. **Price precision** – Similarly, prices must respect tick size rules. Check `GET /fapi/v1/exchangeInfo` for details.
4. **Futures position mode** – The bot uses the default `BOTH` (one-way) position mode. Hedge mode is not supported.
5. **Dependencies** – Only `requests` and `python-dotenv` are required.
6. **Conditional order types** (STOP_MARKET, TAKE_PROFIT_MARKET, TRAILING_STOP_MARKET) require Binance's Algo Order API (`/fapi/v1/order/algo`), which is unavailable on the Futures Testnet standard endpoint. Only MARKET and LIMIT are supported here.

---

## 🔧 Error Handling

| Scenario | Behaviour |
|----------|-----------|
| Missing required flag | `argparse` error with usage hint |
| Invalid symbol/side/type | Validation error message, exit code 1 |
| Negative or zero quantity | Validation error message, exit code 1 |
| Missing price for LIMIT | Validation error message, exit code 1 |
| Binance API error (e.g. -1111) | Error logged + printed, exit code 1 |
| Network timeout / connection error | Exception logged + printed, exit code 1 |
| Invalid API credentials | Binance returns -2014/-1002, handled gracefully |

---

## 📦 requirements.txt

```
requests>=2.31.0
python-dotenv>=1.0.0
```