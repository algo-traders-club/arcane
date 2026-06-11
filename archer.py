"""
Archer — Minimal ARC Chain Trading Agent
~200 lines. Read every line before you run it with real capital.
"""

import asyncio
import logging

from chain import get_gas_price, get_usdc_balance, send_tx, to_usdc_units, w3
from config import settings
from db import init_db, log_trade

logger = logging.getLogger("archer")


async def strategy(balance_usdc: float, gas_price: int) -> dict:
    """
    THE STRATEGY FUNCTION — replace this with your logic.

    Returns a dict: {"action": "BUY"|"SELL"|"HOLD", "amount_usdc": float, "note": str}
    Default: always HOLD. Students implement their own logic here.
    """
    return {"action": "HOLD", "amount_usdc": 0.0, "note": "Default strategy: no-op"}


async def run_cycle(wallet_address: str) -> None:
    """Run one agent loop iteration."""
    balance = get_usdc_balance(wallet_address)
    gas_price = get_gas_price()

    logger.info(f"Balance: {balance:.6f} USDC | Gas price: {gas_price} units")

    decision = await strategy(balance, gas_price)
    action = decision["action"]
    amount = decision["amount_usdc"]
    note = decision.get("note", "")

    tx_hash = "0xNONE"
    gas_used = 0

    if action in ("BUY", "SELL") and amount > 0:
        tx = {
            "from": wallet_address,
            "to": wallet_address,
            "value": to_usdc_units(amount),
            "gas": 21000,
            "gasPrice": gas_price,
        }
        tx_hash = send_tx(tx)
        gas_used = 21000

    log_trade(
        dry_run=settings.DRY_RUN,
        action=action,
        amount_usdc=amount,
        tx_hash=tx_hash,
        gas_used=gas_used,
        note=note,
    )

    logger.info(f"Cycle complete | action={action} | tx={tx_hash}")


async def main() -> None:
    """Start the agent loop."""
    init_db()
    acct = w3.eth.account.from_key(settings.PRIVATE_KEY)
    wallet = acct.address

    logger.info(f"Agent Archer starting | wallet={wallet} | dry_run={settings.DRY_RUN}")
    if settings.DRY_RUN:
        logger.warning("DRY RUN MODE ACTIVE — no real transactions")
    else:
        logger.warning("LIVE MODE — real USDC will be spent")

    while True:
        try:
            await run_cycle(wallet)
        except Exception as e:
            logger.error(f"Cycle error: {e}", exc_info=True)
            log_trade(
                dry_run=settings.DRY_RUN,
                action="ERROR",
                amount_usdc=0,
                tx_hash="0xERROR",
                gas_used=0,
                note=str(e),
            )

        await asyncio.sleep(settings.POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    logging.basicConfig(level=settings.LOG_LEVEL)
    asyncio.run(main())
