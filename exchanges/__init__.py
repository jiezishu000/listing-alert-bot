"""
Exchange base class — all exchange scrapers inherit from this
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class Announcement:
    exchange: str
    exchange_id: str
    title: str
    url: str = ""
    coin: str = ""
    is_listing: int = 1
    announced_at: str = ""


class BaseExchange(ABC):
    name: str = ""
    poll_interval: int = 30

    @abstractmethod
    async def fetch_latest(self, session) -> list[Announcement]:
        ...

    def is_listing(self, title: str) -> bool:
        return True
