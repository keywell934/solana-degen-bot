# 💹 Solana Degen Bot

> Automated trading for Solana memecoins & Base chain — by @keywellterusss

## ⚠️ WARNING

This is **degen software**. Use at your own risk. Not financial advice. Only trade what you can afford to lose.

## Features

```python
KEYWELLTRADER v1 — Solana Degen Engine
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  • Real-time whale wallet tracker
  • Smart money copy trader
  • New token sniper with safety check
  • MEV sandwich detector
  • Cross-DEX arbitrage scanner
```

## Quick Setup

```bash
git clone https://github.com/keywell934/solana-degen-bot
cd solana-degen-bot

# Install dependencies
pip install -r requirements.txt

# Add your wallet
export PRIVATE_KEY="your_private_key_base58"

# Run
python3 keywelltrader.py
```

## Trading Parameters

| Parameter | Value |
|-----------|-------|
| Capital per trade | ~$20 USDC |
| Target return | $2 profit |
| Max slippage | 5% |
| Stop loss | 12% |
| Take profit | 20% |

## Strategy

1. **DexScreener Boosts** — Scan latest boosted tokens on Solana
2. **Whale Copy** — Track smart money wallets, mirror their entries
3. **New Token Snipe** — Buy fresh listings with safety checks
4. **MEV Detection** — Identify sandwich attacks before buying
5. **Exit Rules** — Auto-sell at TP/SL, no emotion

## File Structure

```
├── keywelltrader.py    # Main trading engine (367 lines)
├── trader.py           # Helius RPC trader (139 lines)  
├── requirements.txt    # Python deps
└── README.md
```

## Dependencies

- `solana-py`
- `solders`
- `base58`
- `jupiter-py`

## Example Output

```
⚡ KEYWELLTRADER v1 ONLINE
━━━━━━━━━━━━━━━━━━━━━
📊 Scanning boosted tokens...
🎯 Found: $MOONKID (3min old, $12k mcap)
✅ Safety: No honeypot | No freeze | 98% LP locked
🟢 BUYING 0.5 SOL... Confirmed!
📈 TP set at +20% | SL at -12%
```
