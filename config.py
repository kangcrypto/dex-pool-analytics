"""
Configuration for DEX Pool Analytics
"""

# ─── Telegram ────────────────────────────────────
TELEGRAM_BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
TELEGRAM_CHAT_ID = "YOUR_CHAT_ID"

# ─── Wallet & Pools ─────────────────────────────
# Your wallet address to track
WALLET_ADDRESS = "YOUR_WALLET_ADDRESS"

# Pool addresses to monitor
# Get pool addresses from:
# - Meteora: https://app.meteora.ag/pools
# - Orca: https://orca.so/liquidity
# - Raydium: https://raydium.io/liquidity/
WATCHED_POOLS = [
    # Example Meteora pools (replace with your actual pools)
    # "MeteoraPoolAddress1",
    # "MeteoraPoolAddress2",
]

# ─── Settings ───────────────────────────────────
CHECK_INTERVAL = 60  # seconds between checks

# ─── Solana RPC ─────────────────────────────────
RPC_URL = "https://api.mainnet-beta.solana.com"

# ─── Alerts ────────────────────────────────────
# Send Telegram update every N seconds (default: 6 hours)
TELEGRAM_UPDATE_INTERVAL = 21600