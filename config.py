"""
Listing Monitor — Configuration
"""
import os
from dataclasses import dataclass


@dataclass
class Config:
    telegram_bot_token: str = ""
    poll_interval: int = 30
    db_path: str = "data/monitor.db"
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "Config":
        return cls(
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
            poll_interval=int(os.getenv("POLL_INTERVAL", "30")),
            db_path=os.getenv("DB_PATH", "data/monitor.db"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )

    def is_ready(self) -> bool:
        return bool(self.telegram_bot_token)
