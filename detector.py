"""
Listing Detection Engine — polls exchanges, detects new listings, broadcasts
"""
import asyncio
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ListingDetector:
    def __init__(self, db, bot, exchanges):
        self.db = db
        self.bot = bot
        self.exchanges = exchanges

    async def run(self, session):
        """Single detection cycle: poll all exchanges → detect new → notify."""
        subscribers = self.db.get_active_subscribers()
        for exchange in self.exchanges:
            try:
                announcements = await exchange.fetch_latest(session)
                newest_id = None
                for ann in announcements:
                    if newest_id is None:
                        newest_id = ann.exchange_id
                    if not self.db.is_new(ann.exchange, ann.exchange_id):
                        continue
                    if not ann.is_listing:
                        continue
                    # Save to DB
                    self.db.add_announcement(
                        exchange=ann.exchange,
                        exchange_id=ann.exchange_id,
                        title=ann.title,
                        url=ann.url,
                        coin=ann.coin,
                        is_listing=ann.is_listing,
                        announced_at=ann.announced_at,
                    )
                    # Broadcast to subscribers
                    msg = self._format_alert(ann)
                    if subscribers:
                        await self.bot.broadcast(msg, subscribers)
                    logger.info(f"NEW LISTING: {ann.exchange} - {ann.coin or ann.title[:40]}")
                    await asyncio.sleep(0.1)

                # Update state tracker
                if newest_id:
                    self.db.set_last_id(exchange.name, newest_id)

            except asyncio.CancelledError:
                raise
            except Exception as e:
                logger.error(f"{exchange.name} poll failed: {e}", exc_info=True)

    def _format_alert(self, ann) -> str:
        coin_tag = f" ${ann.coin}" if ann.coin else ""
        return (
            f"🔔 <b>New Listing</b>\n"
            f"Exchange: {ann.exchange.upper()}{coin_tag}\n"
            f"{ann.title}\n"
            f"🔗 <a href='{ann.url}'>View Announcement</a>"
        )
