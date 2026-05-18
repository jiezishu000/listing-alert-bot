"""
Telegram Bot — raw API via aiohttp, no third-party library
"""
import asyncio
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class TelegramBot:
    BASE = "https://api.telegram.org/bot{token}/"

    def __init__(self, token: str, db):
        self.token = token
        self.db = db
        self.base_url = self.BASE.format(token=token)
        self._offset = 0
        self._running = True
        self._start_time = datetime.utcnow()

    def set_session(self, session):
        self._session = session

    async def poll_updates(self, session):
        """Long-poll for incoming commands (30s timeout)"""
        while self._running:
            try:
                params = {
                    "offset": self._offset,
                    "timeout": 30,
                    "allowed_updates": ["message"],
                }
                async with session.get(
                    self.base_url + "getUpdates", params=params
                ) as resp:
                    data = await resp.json()

                for update in data.get("result", []):
                    self._offset = update["update_id"] + 1
                    await self._handle(update.get("message", {}))
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Poll error: {e}")
                await asyncio.sleep(5)

    async def _handle(self, msg: dict):
        chat_id = msg.get("chat", {}).get("id")
        if not chat_id:
            return
        text = (msg.get("text") or "").strip()

        if text == "/start":
            await self._cmd_start(chat_id)
        elif text == "/subscribe":
            await self._cmd_subscribe(chat_id)
        elif text == "/unsubscribe":
            await self._cmd_unsubscribe(chat_id)
        elif text == "/status":
            await self._cmd_status(chat_id)
        elif text.startswith("/list"):
            parts = text.split()
            n = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 5
            await self._cmd_list(chat_id, n)

    # --- Commands ---

    async def _cmd_start(self, chat_id: int):
        text = (
            "🚀 <b>Listing Alert Bot</b>\n\n"
            "Real-time crypto exchange listing alerts.\n\n"
            "<b>Commands:</b>\n"
            "/subscribe  - Get instant listing alerts\n"
            "/unsubscribe- Stop alerts\n"
            "/status     - Bot health & exchange stats\n"
            "/list [n]   - Last n listings (default 5)\n\n"
            "Powered by fast polling — alerts in under 30s."
        )
        await self._send(chat_id, text)

    async def _cmd_subscribe(self, chat_id: int):
        added = self.db.add_subscriber(chat_id)
        if added:
            await self._send(chat_id, "✅ <b>Subscribed!</b>\nYou'll receive alerts for new listings.")
        else:
            await self._send(chat_id, "✅ Already subscribed — alerts are active.")

    async def _cmd_unsubscribe(self, chat_id: int):
        self.db.remove_subscriber(chat_id)
        await self._send(chat_id, "❌ <b>Unsubscribed.</b>\nUse /subscribe to re-enable.")

    async def _cmd_status(self, chat_id: int):
        uptime = datetime.utcnow() - self._start_time
        hours = int(uptime.total_seconds() // 3600)
        mins = int((uptime.total_seconds() % 3600) // 60)

        # Get per-exchange status from DB
        last_binance = self.db.get_last_id("binance") or "never"
        last_upbit = self.db.get_last_id("upbit") or "never"

        text = (
            "📊 <b>Bot Status</b>\n\n"
            f"⏱ Uptime: {hours}h {mins}m\n"
            f"👤 Subscribers: {self.db.subscriber_count()}\n"
            f"📋 Total listings: {self.db.announcement_count()}\n\n"
            "<b>Exchanges:</b>\n"
            f"• Binance: ✅ (last: {last_binance[:19]})\n"
            f"• Upbit:   ⏳ (last: {last_upbit[:19]})\n"
            f"• Bithumb: ⏸ Disabled (v2)\n"
        )
        await self._send(chat_id, text)

    async def _cmd_list(self, chat_id: int, n: int):
        recents = self.db.get_recent(n)
        if not recents:
            await self._send(chat_id, "No listings detected yet.")
            return

        lines = ["📋 <b>Recent Listings:</b>\n"]
        for i, r in enumerate(recents, 1):
            coin_tag = f" ${r['coin']}" if r["coin"] else ""
            lines.append(
                f"{i}. [{r['exchange'].upper()}{coin_tag}]\n"
                f"   {r['title'][:80]}\n"
                f"   {r['detected_at'][:19]}\n"
            )
        await self._send(chat_id, "\n".join(lines))

    # --- Broadcasting ---

    async def broadcast(self, text: str, subscribers: list[int]):
        """Send message to all active subscribers with rate limiting."""
        for chat_id in subscribers:
            try:
                await self._send(chat_id, text)
                await asyncio.sleep(0.05)  # Telegram rate limit: ~20 msg/s
            except Exception as e:
                logger.warning(f"Broadcast failed to {chat_id}: {e}")

    async def _send(self, chat_id: int, text: str, parse_mode: str = "HTML"):
        s = getattr(self, "_session", None)
        if s is None:
            logger.error("No session set on bot")
            return
        async with s.post(
            self.base_url + "sendMessage",
            json={
                "chat_id": chat_id,
                "text": text,
                "parse_mode": parse_mode,
            },
        ) as resp:
            if resp.status != 200:
                body = await resp.text()
                logger.warning(f"sendMessage error {resp.status}: {body}")
            return await resp.json()

    def stop(self):
        self._running = False
