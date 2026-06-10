import logging

from web3 import Web3

from config import settings

logger = logging.getLogger("arcane.chain")

USDC_DECIMALS = 6

w3 = Web3(Web3.HTTPProvider(settings.ARC_RPC_URL))
if not w3.is_connected():
    raise ConnectionError(f"Cannot connect to ARC RPC: {settings.ARC_RPC_URL}")


def to_usdc_units(amount: float) -> int:
    """Convert human USDC to chain units (6 decimals)."""
    return int(amount * 1_000_000)


def from_usdc_units(units: int) -> float:
    """Convert chain units to human USDC (6 decimals)."""
    return units / 1_000_000


def get_usdc_balance(address: str) -> float:
    """Return the USDC balance for an address in human units."""
    balance_units = w3.eth.get_balance(Web3.to_checksum_address(address))
    return from_usdc_units(balance_units)


def get_gas_price() -> int:
    """Return the current gas price in raw USDC units from the node."""
    return w3.eth.gas_price


def send_tx(tx_dict: dict) -> str:
    """Sign and send a transaction, or simulate in DRY_RUN mode."""
    account = w3.eth.account.from_key(settings.PRIVATE_KEY)
    from_address = tx_dict.get("from", account.address)

    if "nonce" not in tx_dict:
        tx_dict["nonce"] = w3.eth.get_transaction_count(
            Web3.to_checksum_address(from_address)
        )

    if settings.DRY_RUN:
        logger.info(f"DRY RUN tx: {tx_dict}")
        return f"0xDRYRUN_{tx_dict['nonce']}"

    if "chainId" not in tx_dict:
        tx_dict["chainId"] = w3.eth.chain_id

    signed = account.sign_transaction(tx_dict)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    return tx_hash.hex()
