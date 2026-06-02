# 📊 DEX Pool Analytics — Solana Edition

Monitor your LP (Liquidity Provider) positions across Meteora, Orca, and Raydium. Track fee APR, impermanent loss, pool health, and get Telegram updates.

![LP](https://img.shields.io/badge/LP-Analytics-green) ![Python](https://img.shields.io/badge/Python-3.9+-blue) ![Solana](https://img.shields.io/badge/Solana-DeFi-purple)

## Features

- 📊 **Multi-protocol support** — Meteora, Orca, Raydium
- 💰 **Fee APR tracking** — Real-time fee collection rates
- 📉 **IL estimation** — Impermanent loss calculator
- 📱 **Telegram alerts** — Periodic portfolio updates
- 💵 **Position health** — In-range / out-of-range status
- 🔢 **Real-time values** — Current LP value in USD

## Quick Start

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Configure `config.py`

```python
# Telegram
TELEGRAM_BOT_TOKEN = "6123456789:AAFxxxxxxxxxxxx"
TELEGRAM_CHAT_ID = "123456789"

# Your wallet
WALLET_ADDRESS = "YourWalletAddressHere"

# Pools to monitor (from Meteora/Orca/Raydium)
WATCHED_POOLS = [
    "PoolAddress1",
    "PoolAddress2",
]
```

### 3. Run

```bash
python main.py
```

## How to Find Pool Addresses

### Meteora
1. Go to [app.meteora.ag](https://app.meteora.ag/pools)
2. Click on your LP position
3. Copy the pool address from the URL or "View on Solscan"

### Orca
1. Go to [orca.so](https://orca.so/liquidity)
2. Click your position
3. Copy the whirlpool address

### Raydium
1. Go to [raydium.io](https://raydium.io/liquidity/)
2. Click your position
3. Copy the pool address

## Understanding the Output

```
╔══════════════════════════════════════════════════════════════╗
║           📊 DEX POOL ANALYTICS — PORTFOLIO                   ║
╠══════════════════════════════════════════════════════════════╣
║ 💰 SOL Balance:           12.5000 SOL (    $18,750.00)       ║
╠══════════════════════════════════════════════════════════════╣
║ PAIR                 PROTOCOL   FEE APR       VALUE STATUS    ║
╟──────────────────────────────────────────────────────────────╢
║ SOL-USDC [stable]    Meteora      8.23%   $12,500 🟢       ║
║ SOL-MEME [volatile]  Meteora     24.50%   $ 5,200 🔴       ║
╠══════════════════════════════════════════════════════════════╣
║ TOTAL VALUE:                              $36,450.00         ║
╚══════════════════════════════════════════════════════════════╝
```

## Fee APR vs IL

| Pool Type | Fee APR | IL Risk |
|-----------|---------|---------|
| Stable (USDC/USDT) | 2-10% | Very Low |
| Correlated (SOL/SOL) | 5-15% | Low |
| Volatile (SOL/MEME) | 15-80% | High |

## License

MIT — Use freely.