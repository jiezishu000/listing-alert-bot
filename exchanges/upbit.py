"""
Upbit exchange listing scraper — NEEDS API DISCOVERY

How to find the API:
1. Open https://upbit.com/service_center/notice in Chrome
2. DevTools → Network → XHR → Reload page
3. Find the XHR request that returns notice JSON
4. Fill in the API_URL below

Fallback: if no JSON API, scrape https://upbit.com/service_center/notice HTML
"""
import re
from exchanges.__init__ import BaseExchange, Announcement


class UpbitExchange(BaseExchange):
    name = "upbit"
    poll_interval = 30

    # PLACEHOLDER — fill during implementation:
    API_URL = "https://upbit.com/api/v1/notices"

    async def fetch_latest(self, session) -> list[Announcement]:
        # Try JSON API first
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json",
            "Referer": "https://upbit.com/service_center/notice",
        }
        try:
            async with session.get(
                self.API_URL, headers=headers, params={"page": 1, "per_page": 20},
                timeout=10
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return self._parse_json(data)
        except Exception:
            pass

        # Fallback: try scraping HTML
        try:
            async with session.get(
                "https://upbit.com/service_center/notice",
                headers=headers, timeout=10
            ) as resp:
                html = await resp.text()
                return self._parse_html(html)
        except Exception:
            pass

        return []

    def _parse_json(self, data) -> list[Announcement]:
        results = []
        # TODO: parse based on actual JSON structure found during implementation
        return results

    def _parse_html(self, html: str) -> list[Announcement]:
        results = []
        # TODO: parse HTML if no JSON API available
        return results

    def _extract_coin(self, title: str) -> str:
        # Korean: "디지털자산 (TICKER) 원화 거래지원 안내"
        m = re.search(r"\((\w+)\)", title)
        if m and len(m.group(1)) <= 12:
            return m.group(1)
        return ""

    def is_listing(self, title: str) -> bool:
        # Korean listing keywords
        keywords = ["거래지원", "거래 지원", "Listing", "listing", "상장"]
        return any(k in title for k in keywords)
