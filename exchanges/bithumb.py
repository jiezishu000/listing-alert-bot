"""
Bithumb exchange listing scraper — V2 (WAF bypass needed)

Bithumb uses a WAF challenge page. Requires curl_cffi or Playwright.
"""
from exchanges.__init__ import BaseExchange, Announcement


class BithumbExchange(BaseExchange):
    name = "bithumb"
    poll_interval = 30
    enabled = False  # WAF bypass needed

    async def fetch_latest(self, session) -> list[Announcement]:
        raise NotImplementedError("Bithumb needs curl_cffi for WAF bypass")

    def _extract_coin(self, title: str) -> str:
        return ""
