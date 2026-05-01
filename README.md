# 🤖 Binance Futures Testnet – Trading Bot

A lightweight Python CLI application that places orders on the **Binance USDT-M Futures Testnet**. Built with a clean separation between the API client layer and the CLI layer, structured logging, and robust input validation.

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Public package interface
│   ├── client.py            # Binance REST client (signing, requests, error handling)
│   ├── orders.py            # Order placement logic + OrderResult dataclass
│   ├── validators.py        # CLI input validation
│   └── logging_config.py   # Rotating file + console logging setup
├── cli.py                   # CLI entry point (argparse)
├── logs/
│   ├── market_order.log     # Sample MARKET order log
│   └── limit_order.log      # Sample LIMIT order log
├── README.md
└── requirements.txt
```

---

## ⚙️ Setup

### 1. Prerequisites
- Python 3.8 or higher
- A Binance Futures **Testnet** account

### 2. Get Testnet API Credentials
1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in (GitHub/Google login is supported)
3. Go to **API Key** → generate a new key pair
4. Copy your **API Key** and **Secret Key**

### 3. Install Dependencies
```bash
cd trading_bot
pip install -r requirements.txt
```

### 4. Set Credentials (recommended)
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

Or pass them directly via flags (see examples below).

---

## 🚀 How to Run

### General syntax
```bash
python cli.py [--api-key KEY] [--api-secret SECRET] \
              --symbol SYMBOL \
              --side   BUY|SELL \
              --type   MARKET|LIMIT|STOP_MARKET|STOP \
              --quantity QTY \
             [--price PRICE] \
             [--stop-price STOP_PRICE] \
             [--time-in-force GTC|IOC|FOK]
```

---

### Examples

#### ✅ MARKET BUY
```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

#### ✅ LIMIT SELL
```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 70000
```

#### ✅ MARKET SELL (ETHUSDT)
```bash
python cli.py \
  --symbol ETHUSDT \
  --side SELL \
  --type MARKET \
  --quantity 0.01
```

#### ✅ LIMIT BUY with custom TimeInForce
```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type LIMIT \
  --quantity 0.002 \
  --price 60000 \
  --time-in-force IOC
```

#### ✅ STOP-MARKET (bonus order type)
```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type STOP_MARKET \
  --quantity 0.001 \
  --stop-price 60000
```

#### ✅ STOP-LIMIT (bonus order type)
```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --type STOP \
  --quantity 0.001 \
  --price 58000 \
  --stop-price 59000
```

---

## 📋 Sample Output

```
════════════════════════════════════════════════════
  🤖  Binance Futures Testnet – Trading Bot
════════════════════════════════════════════════════

📋  Order Request Summary
────────────────────────────────────────────────────
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Quantity     : 0.001
────────────────────────────────────────────────────

⏳  Submitting order to Binance Futures Testnet…

✅  Order placed successfully!
────────────────────────────────────────────────────
  Order ID    : 4458352771
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Status      : FILLED
  Qty ordered : 0.001
  Qty filled  : 0.001
  Avg price   : 64823.50
────────────────────────────────────────────────────
```

---

## 📊 Logging

All activity is logged to `logs/trading_bot.log` (rotating, max 5 MB × 3 backups).

| Level   | Where           | What                                         |
|---------|-----------------|----------------------------------------------|
| DEBUG   | File only       | Raw API requests, responses, server-time sync |
| INFO    | File + Console  | Order placed/result, validation steps         |
| ERROR   | File + Console  | API errors, network failures, bad input       |

Sample log files are included:
- `logs/market_order.log` – successful MARKET BUY
- `logs/limit_order.log`  – successful LIMIT SELL (status: NEW / open)

---

## 🏗️ Architecture

| Module              | Responsibility                                                    |
|---------------------|-------------------------------------------------------------------|
| `bot/client.py`     | HMAC signing, HTTP requests, server-time sync, error translation  |
| `bot/orders.py`     | Builds order params, dispatches to client, returns `OrderResult`  |
| `bot/validators.py` | Pure-function input validation; raises `ValueError` on bad input  |
| `bot/logging_config.py` | One-call logger factory; rotating file + console handlers     |
| `cli.py`            | Argparse wiring, prints summaries, maps args → `OrderManager`     |

---

## ⚠️ Assumptions & Notes

1. **Testnet only** – the base URL is hardcoded to `https://testnet.binancefuture.com`. Do **not** use real credentials here.
2. **Quantity precision** – Binance enforces per-symbol step-size rules. If you receive a `-1111` error, adjust your quantity to the correct precision (e.g., BTC: 3 decimal places).
3. **Credentials** – `BINANCE_API_KEY` / `BINANCE_API_SECRET` environment variables take precedence as a safer alternative to passing secrets on the command line.
4. **No `python-binance` dependency** – all API calls use the `requests` library with manual HMAC-SHA256 signing, keeping the dependency footprint minimal.
5. **Clock drift** – the client automatically syncs with Binance server time at startup to prevent `Timestamp for this request is outside of the recvWindow` errors.

---

## 📦 Dependencies

```
requests>=2.31.0
```

> The standard library (`argparse`, `hmac`, `hashlib`, `logging`, `decimal`) handles everything else.
