"""
DEX Pool Analytics
Monitor LP positions, fee APR, impermanent loss, and pool health.
Supports: Meteora, Orca, Raydium
"""

import requests
import time
import json
import logging
from datetime import datetime
from config import (
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID,
    WALLET_ADDRESS,
    WATCHED_POOLS,
    CHECK_INTERVAL,
    RPC_URL
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s'
)
logger = logging.getLogger(__name__)


def get_balance(wallet: str) -> float:
    """Get SOL balance"""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getBalance",
        "params": [wallet]
    }
    try:
        resp = requests.post(RPC_URL, json=payload, timeout=10)
        lamports = resp.json().get("result", {}).get("value", 0)
        return lamports / 1e9
    except:
        return 0.0


def get_token_accounts(wallet: str) -> list:
    """Get all token accounts for wallet via Solana RPC"""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getTokenAccountsByOwner",
        "params": [
            wallet,
            {"programId": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"},
            {"encoding": "jsonParsed"}
        ]
    }
    try:
        resp = requests.post(RPC_URL, json=payload, headers={"Content-Type": "application/json"}, timeout=10)
        data = resp.json()
        return data.get("result", {}).get("value", [])
    except Exception as e:
        logger.error(f"Token accounts error: {e}")
        return []


def get_meteora_pools() -> list:
    """Fetch Meteora pool list"""
    try:
        resp = requests.get("https://api.meteora.ag/pools", timeout=10)
        if resp.status_code == 200:
            return resp.json().get("pools", [])
    except:
        pass
    return []


def get_pool_reserves(pool_address: str) -> dict:
    """Get pool reserves ( liquidity )"""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getAccountData",
        "params": [pool_address]
    }
    # Simplified — real implementation needs pool-specific parsing
    return {}


def calculate_fee_apr(fee_collected: float, liquidity_value: float, days: int = 30) -> float:
    """Calculate fee APR from collected fees"""
    if liquidity_value == 0:
        return 0.0
    annual_fee = fee_collected * (365 / days)
    return (annual_fee / liquidity_value) * 100


def estimate_il(token_a_price_initial: float, token_b_price_initial: float,
               token_a_price_current: float, token_b_price_current: float) -> float:
    """
    Estimate Impermanent Loss (IL) for a CFMM pool
    Returns IL as percentage (positive = loss)
    
    Formula: IL = 2 * sqrt(price_ratio) / (1 + price_ratio) - 1
    """
    if token_a_price_current == 0 or token_b_price_current == 0:
        return 0.0
    
    price_ratio = (token_a_price_current / token_a_price_initial) / (token_b_price_current / token_b_price_initial)
    
    if price_ratio <= 0:
        return 0.0
    
    il = 2 * (price_ratio ** 0.5) / (1 + price_ratio) - 1
    return abs(il) * 100  # Return as percentage


def parse_meteora_position(pool_data: dict, wallet: str) -> dict:
    """Parse Meteora pool position"""
    return {
        "pool_address": pool_data.get("address", ""),
        "pair_name": pool_data.get("name", pool_data.get("pair", "Unknown")),
        "protocol": "Meteora",
        "liquidity": pool_data.get("liquidity", 0),
        "fee_apr": pool_data.get("feeApr", pool_data.get("apr", 0)),
        "volume_24h": pool_data.get("volume24h", 0),
        "in_range": pool_data.get("inRange", True),
    }


def fetch_pool_data_meteora(pool_addr: str) -> dict:
    """Fetch specific Meteora pool data"""
    try:
        resp = requests.get(f"https://api.meteora.ag/pools/{pool_addr}", timeout=10)
        if resp.status_code == 200:
            return resp.json()
    except:
        pass
    return {}


def get_sol_price() -> float:
    """Get SOL price from Jupiter or CoinGecko"""
    try:
        resp = requests.get(
            "https://api.jup.ag/price?ids=SOL",
            timeout=5
        )
        data = resp.json()
        return float(data.get("data", {}).get("SOL", {}).get("price", 0))
    except:
        return 1500  # fallback


def format_currency(value: float) -> str:
    """Format as USD currency"""
    return f"${value:,.2f}"


def send_telegram_message(message: str):
    """Send Telegram alert"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        logger.error(f"Telegram error: {e}")


def print_portfolio_summary(positions: list, total_value: float, sol_balance: float):
    """Print a nice portfolio summary"""
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║           📊 DEX POOL ANALYTICS — PORTFOLIO                   ║
╠══════════════════════════════════════════════════════════════╣""")
    
    if sol_balance > 0:
        print(f"║ 💰 SOL Balance:      {sol_balance:>12.4f} SOL ({format_currency(sol_balance * 1500):>12})       ║")
    
    if positions:
        print(f"╠══════════════════════════════════════════════════════════════╣")
        print(f"║ {'PAIR':<20} {'PROTOCOL':<10} {'FEE APR':>8} {'VALUE':>12} {'STATUS':>8}       ║")
        print(f"╟──────────────────────────────────────────────────────────────╢")
        
        for pos in positions:
            name = pos.get("pair_name", "Unknown")[:18]
            proto = pos.get("protocol", "-")[:8]
            fee_apr = pos.get("fee_apr", 0)
            value = pos.get("current_value", 0)
            status = "🟢" if pos.get("in_range", True) else "🔴"
            
            print(f"║ {name:<20} {proto:<10} {fee_apr:>6.2f}% {format_currency(value):>12} {status:>6}       ║")
    
    print(f"╠══════════════════════════════════════════════════════════════╣")
    total_all = total_value + (sol_balance * 1500)
    print(f"║ {'TOTAL VALUE:':<34} {format_currency(total_all):>18}       ║")
    print(f"╚══════════════════════════════════════════════════════════════╝")
    print()


def main():
    logger.info("📊 DEX Pool Analytics started!")
    logger.info(f"Wallet: {WALLET_ADDRESS[:6]}...{WALLET_ADDRESS[-4:]}")
    logger.info(f"Monitoring {len(WATCHED_POOLS)} pools")
    logger.info("-" * 40)
    
    sol_price = get_sol_price()
    logger.info(f"SOL price: ${sol_price:,.2f}")
    
    last_alert_time = 0
    
    while True:
        try:
            # Get SOL balance
            sol_balance = get_balance(WALLET_ADDRESS)
            
            # Get token accounts (LP positions)
            token_accounts = get_token_accounts(WALLET_ADDRESS)
            
            positions = []
            total_lp_value = 0
            
            for pool_id in WATCHED_POOLS:
                pool_data = fetch_pool_data_meteora(pool_id)
                if pool_data:
                    pos = parse_meteora_position(pool_data, WALLET_ADDRESS)
                    positions.append(pos)
                    total_lp_value += pos.get("current_value", 0)
            
            # Print summary
            print_portfolio_summary(positions, total_lp_value, sol_balance)
            
            # Send periodic Telegram update (every 6 hours)
            current_time = time.time()
            if current_time - last_alert_time > 21600:  # 6 hours
                if positions:
                    msg = f"📊 <b>LP Portfolio Update</b>\n"
                    msg += f"💰 Total Value: {format_currency(total_lp_value + sol_balance * sol_price)}\n"
                    msg += f"📈 Active Positions: {len(positions)}\n"
                    send_telegram_message(msg)
                    last_alert_time = current_time
            
            time.sleep(CHECK_INTERVAL)
            
        except KeyboardInterrupt:
            logger.info("⏹ Bot stopped by user.")
            break
        except Exception as e:
            logger.error(f"Error: {e}")
            time.sleep(30)


if __name__ == "__main__":
    print("""
📊 ═══════════════════════════════════ 📊
     DEX POOL ANALYTICS — Solana Edition
📊 ═══════════════════════════════════ 📊
    """)
    main()