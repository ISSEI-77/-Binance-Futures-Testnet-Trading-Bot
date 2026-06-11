# Binance Futures Testnet Trading Bot

A clean Python CLI application to place **MARKET**, **LIMIT**, and **STOP_MARKET** orders on [Binance Futures Testnet (USDT-M)](https://testnet.binancefuture.com).

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper (signing, requests, error handling)
│   ├── orders.py          # Order placement logic + output formatting
│   ├── validators.py      # Input validation with clear error messages
│   └── logging_config.py  # Rotating file + console logger setup
├── cli.py                 # CLI entry point (argparse)
├── logs/
│   └── trading_bot.log    # Auto-created on first run
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Click **"Login"** → then click **"Register"** to create a free account with your email
3. Verify your email and log in
4. On the dashboard, find the **"API Key"** section (visible on the main page after login)
5. Click **"Generate HMAC_SHA256 Key"**
6. You will see two values — **copy both immediately** (Secret Key is shown only once):
   - `API Key` → this is your `BINANCE_API_KEY`
   - `Secret Key` → this is your `BINANCE_API_SECRET`

> ⚠️ The testnet gives you free fake USDT automatically — no deposit needed.

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Only one dependency: `requests`.

### 3. Set Environment Variables

**Linux / macOS:**
```bash
export BINANCE_API_KEY=your_api_key_here
export BINANCE_API_SECRET=your_secret_key_here
```

**Windows (CMD):**
```cmd
set BINANCE_API_KEY=your_api_key_here
set BINANCE_API_SECRET=your_secret_key_here
```

**Windows (PowerShell):**
```powershell
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_secret_key_here"
```

---

## How to Run

### MARKET Order (BUY)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### MARKET Order (SELL)
```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### LIMIT Order (SELL)
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```

### LIMIT Order (BUY)
```bash
python cli.py --symbol ETHUSDT --side BUY --type LIMIT --quantity 0.01 --price 2800
```

### STOP_MARKET Order (Bonus)
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 68000
```

---

## Sample Output

```
┌─────────────────────────────────────┐
│         ORDER REQUEST SUMMARY        │
├─────────────────────────────────────┤
│  symbol            : BTCUSDT         │
│  side              : BUY             │
│  type              : MARKET          │
│  quantity          : 0.001           │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│         ORDER RESPONSE DETAILS       │
├─────────────────────────────────────┤
│  orderId           : 4751823649      │
│  symbol            : BTCUSDT         │
│  side              : BUY             │
│  type              : MARKET          │
│  status            : FILLED          │
│  executedQty       : 0.001           │
│  avgPrice          : 67254.30        │
│  price             : 0               │
└─────────────────────────────────────┘

[SUCCESS] Order placed successfully!
```

---

## Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log`.

- **Console** — INFO level and above (clean output)
- **Log file** — DEBUG level (full request/response detail, rotating at 5 MB, 3 backups)

---

## Error Handling

| Scenario | Behavior |
|---|---|
| Missing API credentials | Clear message + exit |
| Invalid symbol/side/type | ValidationError with description |
| Price missing for LIMIT | ValidationError |
| API returns error code | BinanceClientError with code + message |
| Network timeout | BinanceClientError with timeout notice |
| Non-JSON API response | BinanceClientError |

---

## Assumptions

- Uses **Binance Futures Testnet USDT-M** only (`https://testnet.binancefuture.com`)
- No `.env` file support by design — credentials are passed via environment variables
- `STOP_MARKET` is used as the third order type (bonus requirement)
- Default `timeInForce` for LIMIT orders is `GTC` (Good Till Cancelled)
- No position side specified — defaults to `BOTH` (one-way mode)
