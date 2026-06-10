# NOTE: Add authentication before any public deployment.

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from arcane import run_cycle
from chain import from_usdc_units, get_gas_price, get_usdc_balance, w3
from config import settings
from db import get_recent_trades, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize the database on application startup."""
    init_db()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health() -> dict:
    """Return service health and connection status."""
    return {
        "status": "ok",
        "connected": w3.is_connected(),
        "dry_run": settings.DRY_RUN,
    }


@app.get("/balance")
def balance() -> dict:
    """Return the agent wallet address and USDC balance."""
    return {
        "address": settings.AGENT_WALLET,
        "usdc_balance": get_usdc_balance(settings.AGENT_WALLET),
    }


@app.get("/trades")
def trades() -> list[dict]:
    """Return the last 20 trades from the database."""
    return get_recent_trades(20)


@app.get("/gas")
def gas() -> dict:
    """Return the current gas price in raw and human USDC units."""
    gas_price_units = get_gas_price()
    return {
        "gas_price_units": gas_price_units,
        "gas_price_usdc": from_usdc_units(gas_price_units),
    }


@app.post("/run-cycle")
async def run_cycle_endpoint() -> dict:
    """Manually trigger one agent cycle and return the resulting log entry."""
    await run_cycle(settings.AGENT_WALLET)
    recent = get_recent_trades(1)
    if not recent:
        raise HTTPException(status_code=500, detail="Cycle completed but no trade was logged")
    return recent[0]
