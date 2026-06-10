from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from web3 import Web3


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    ARC_RPC_URL: str = "https://rpc.arc-testnet.circle.com"
    PRIVATE_KEY: str
    AGENT_WALLET: str = ""
    DRY_RUN: bool = True
    POLL_INTERVAL_SECONDS: int = 10
    LOG_LEVEL: str = "INFO"

    @model_validator(mode="after")
    def derive_wallet(self) -> "Settings":
        """Derive the agent wallet address from the private key."""
        if self.PRIVATE_KEY:
            self.AGENT_WALLET = Web3().eth.account.from_key(self.PRIVATE_KEY).address
        return self


settings = Settings()
