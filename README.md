# Agent Arcane

Minimal ARC chain trading agent for Circle's ARC EVM network. USDC is the native gas token (6 decimals). Read `arcane.py` before running with real capital.

## Quick start

1. Copy the environment template and add your private key:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set `PRIVATE_KEY` to your wallet key. The agent wallet address is derived automatically at startup.

2. Fund your wallet with testnet USDC from the [Circle Faucet](https://faucet.circle.com/) (select **Arc Testnet**). See [ARC chain docs](https://docs.arc.io/arc-chain) for network details.

3. Install dependencies:

   ```bash
   uv sync
   ```

4. Run the agent loop (DRY_RUN=true by default):

   ```bash
   uv run python arcane.py
   ```

5. Start the FastAPI control plane:

   ```bash
   uv run uvicorn api:app --reload --port 8000
   ```

   Endpoints: `GET /health`, `GET /balance`, `GET /trades`, `GET /gas`, `POST /run-cycle`.

## Strategy

The `strategy()` function in `arcane.py` is your primary extension point. It receives the current USDC balance and gas price, and returns an action (`BUY`, `SELL`, or `HOLD`), amount, and note. Replace the default no-op HOLD logic with your own ARC-native trading rules and contract calls.

## ARC specifics

- USDC is the only token in the agent wallet — it pays for gas and transfers.
- `w3.eth.get_balance()` returns USDC in smallest units (1e-6).
- `w3.eth.gas_price` is already scaled to USDC units; do not apply ETH-style conversion.

If the default RPC URL in `.env.example` is unreachable, override it in `.env`:

```
ARC_RPC_URL=https://rpc.testnet.arc.network
```

> **Warning:** `DRY_RUN=true` by default. Set `DRY_RUN=false` only when you have tested thoroughly on testnet and understand the risk of real capital loss.
