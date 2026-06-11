import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("archer.db")


def init_db() -> None:
    """Create the trades table if it does not exist."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                dry_run INTEGER NOT NULL,
                action TEXT NOT NULL,
                amount_usdc REAL NOT NULL,
                tx_hash TEXT NOT NULL,
                gas_used INTEGER NOT NULL,
                note TEXT NOT NULL
            )
            """
        )


def log_trade(
    dry_run: bool,
    action: str,
    amount_usdc: float,
    tx_hash: str,
    gas_used: int,
    note: str,
) -> None:
    """Insert a trade record into the database."""
    timestamp = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO trades (timestamp, dry_run, action, amount_usdc, tx_hash, gas_used, note)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (timestamp, int(dry_run), action, amount_usdc, tx_hash, gas_used, note),
        )


def get_recent_trades(limit: int = 20) -> list[dict]:
    """Return the most recent trade records as a list of dicts."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, timestamp, dry_run, action, amount_usdc, tx_hash, gas_used, note
            FROM trades
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]
