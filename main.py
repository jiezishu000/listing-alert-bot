"""
Listing Monitor — Main Entry Point
"""
import asyncio
import logging
import os
import signal
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import aiohttp
from config import Config
from db import Database
from bot import TelegramBot
from detector import ListingDetector
from exchanges.binance import BinanceExchange
from exchanges.upbit import UpbitExchange
# from exchanges.bithumb import BithumbExchange  # v2

logger = logging.getLogger(__name__)


async def _polling_loop(detector: ListingDetector, session: aiohttp.ClientSession,
                        exchanges: list):
    """Run detection checks continuously."""
    while True:
        await detector.run(session)
        await asyncio.sleep(30)


async def main():
    config = Config.from_env()
    if not config.is_ready():
        print("ERROR: TELEGRAM_BOT_TOKEN not set in .env")
        sys.exit(1)

    # Setup logging
    logging.basicConfig(
        level=getattr(logging, config.log_level, logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # Init DB
    os.makedirs(os.path.dirname(config.db_path) or ".", exist_ok=True)
    db = Database(config.db_path)

    # Init Bot
    bot = TelegramBot(config.telegram_bot_token, db)

    # Init exchanges
    exchanges = [
        BinanceExchange(),
        UpbitExchange(),
        # BithumbExchange(),  # v2
    ]

    # Init detector
    detector = ListingDetector(db, bot, exchanges)

    # Graceful shutdown
    loop = asyncio.get_running_loop()
    stop_event = asyncio.Event()

    def _signal_handler():
        logger.info("Shutting down...")
        bot.stop()
        stop_event.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _signal_handler)
        except NotImplementedError:
            # Windows doesn't support add_signal_handler
            pass

    # Main loop
    async with aiohttp.ClientSession() as session:
        # Inject session into bot for sends
        bot.set_session(session)

        tasks = [
            asyncio.create_task(bot.poll_updates(session)),
            asyncio.create_task(_polling_loop(detector, session, exchanges)),
        ]
        logger.info("Listing Monitor started. Polling every 30s.")
        print("✅ Listing Monitor running. Commands via Telegram.")

        if sys.platform == "win32":
            # On Windows, wait for keyboard interrupt
            try:
                await asyncio.gather(*tasks)
            except KeyboardInterrupt:
                bot.stop()
                for t in tasks:
                    t.cancel()
        else:
            await stop_event.wait()
            for t in tasks:
                t.cancel()

    logger.info("Shutdown complete.")


if __name__ == "__main__":
    asyncio.run(main())
