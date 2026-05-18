"""
Binance exchange listing scraper
"""
import re
from datetime import datetime
from exchanges.__init__ import BaseExchange, Announcement


class BinanceExchange(BaseExchange):
    name = "binance"
    poll_interval = 30

    API_URL = (
        "https://www.binance.com/bapi/composite/v1/public/cms/article/list/query"
    )
    CATALOG_ID = 48  # New Cryptocurrency Listing

    async def fetch_latest(self, session) -> list[Announcement]:
        params = {
            "type": 1,
            "pageNo": 1,
            "pageSize": 15,
            "catalogId": self.CATALOG_ID,
        }
        async with session.get(self.API_URL, params=params) as resp:
            data = await resp.json()

        articles = data["data"]["catalogs"][0]["articles"]
        results = []
        for a in articles:
            ann = Announcement(
                exchange=self.name,
                exchange_id=str(a["id"]),
                title=a["title"],
                url=f"https://www.binance.com/en/support/announcement/{a['code']}",
                coin=self._extract_coin(a["title"]),
                is_listing=1 if self._is_listing(a["title"]) else 0,
                announced_at=datetime.fromtimestamp(
                    a["releaseDate"] / 1000
                ).isoformat(),
            )
            results.append(ann)
        return results

    def _extract_coin(self, title: str) -> str:
        # Prioritize ticker in parentheses: "Will List GENSYN (AIGENSYN)"
        m = re.search(r"\((\w+)\)", title)
        if m and len(m.group(1)) <= 12:
            return m.group(1)
        # Fallback: word after "List"
        m = re.search(r"List\s+(\w+)", title)
        if m and len(m.group(1)) <= 12:
            return m.group(1)
        return ""

    def _is_listing(self, title: str) -> bool:
        # Filter out Futures perpetual contracts
        if "Futures Will Launch" in title and "Perpetual" in title:
            return False
        if "Futures" in title and "Perpetual" in title:
            return False
        if "Will List" in title or "will list" in title.lower():
            return True
        return "Listing" in title or "listing" in title

    def is_listing(self, title: str) -> bool:
        return self._is_listing(title)
