# MEMEAGENT AI

Autonomous Solana memecoin research and trading agent. The initial release is **paper-trading only**. It does not broadcast transactions, launch tokens, or move funds.

## Current status

- Project scaffold and CLI
- Read-only live Solana discovery using DexScreener profiles/boosts and pair data
- Survival-state display before scanning
- Risk-policy checks
- Paper portfolio and trade journal
- Wallet generation utility (creates a local keypair; never uploads it)
- Live trading, token launch, and automated signing: intentionally not implemented yet

## Requirements

- Python 3.11+
- macOS / Linux / Windows
- A separate Solana wallet for future live use (never use your main wallet)

## Setup (macOS / Linux)

```bash
cd memeagent-ai
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m memeagent
```

## Commands

```bash
python -m memeagent                 # show status
python -m memeagent scan            # live read-only Solana token scanner
python -m memeagent paper           # run a paper-trading example
python -m memeagent wallet-new      # create a local Solana keypair
```

`wallet-new` writes `data/wallet.json`. Keep this file private, never commit it, never paste its contents into chat, and back it up securely. A generated keypair is not funded and is not connected to any trading service.

## Bankroll survival rule

The configured starting bankroll is **$8 USD**. The agent must never assume it can
recover losses or receive automatic top-ups.

- At or below **$1.00 USD** estimated portfolio value: enter `LOW_FUNDS`; stop opening
  new positions and launching tokens. Permit only risk-reducing exits if fees and
  liquidity allow.
- At **$0.00 USD**: enter terminal `DEAD` state; halt all automated actions and do
  not restart or request funds automatically. Manual review is required.
- USD valuation requires a trustworthy price/balance feed. Until that is connected,
  the survival module can only be tested with supplied values; it is not a live monitor.

The $1 reserve is a configurable operating buffer, not a guarantee that the wallet can
pay network fees or avoid losses.

## Initial risk policy

Defaults are deliberately conservative and can be changed in `config/risk.json`:

- max allocation: 0.5 SOL
- max single trade: 0.02 SOL
- minimum SOL reserve: 0.05 SOL
- max daily loss: 0.05 SOL
- live trading: disabled
- token launches: disabled

The policy code is a local guardrail, not a guarantee against losses, bugs, malicious tokens, RPC failures, or transaction exploits.

## Scanner behavior

The scanner reads DexScreener's public token-profile and latest-boost feeds, then
enriches discovered Solana addresses with pair metrics. It reports price, liquidity,
24h volume, pool age, recent buys/sells, a transparent heuristic research score, and
risk flags. Paid boosts are discovery metadata only, not evidence of quality.

The scanner does not prove a token is safe, sellable, or free from malicious contract
behavior. It is read-only and does not connect to a wallet or place trades. USD bankroll
status is currently the configured starting value, not yet a live mark-to-market wallet
valuation; that monitor is a separate next step.

## Planned integrations

1. Add independent contract/token authority checks and live wallet valuation
2. Jupiter Swap API V2 quote adapter
3. Solana transaction simulation and explicit transaction policy checks
4. Separate launch adapter for Pump.fun
5. Dashboard, alerts, persistent database, and backtesting

Do not enable live trading until transaction decoding, destination/program allowlists, simulation, slippage checks, spend limits, and emergency-stop behavior have been independently tested.
