# Listing Alert Bot 🚀

Real-time cryptocurrency exchange listing alerts directly to your Telegram.

## Features

- **Instant Alerts** — Get notified within 30 seconds of new listing announcements
- **Multi-Exchange** — Binance, Upbit, Bithumb (more coming)
- **Zero Bloat** — Only listing announcements, no spam
- **Self-Hosted** — You control the bot, your data stays yours

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome & help |
| `/subscribe` | Subscribe to listing alerts |
| `/unsubscribe` | Stop alerts |
| `/status` | Bot health & exchange stats |
| `/list [n]` | Last n listings (default 5) |

## Quick Start

1. Create a bot via [@BotFather](https://t.me/BotFather) and get your token
2. Clone the repo
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add your token
5. Run: `python3 main.py`

## Deployment

For 24/7 operation, deploy to a VPS:

```bash
# Install dependencies
pip install aiohttp beautifulsoup4

# Copy files to VPS, then:
cp listing-monitor.service /etc/systemd/system/
systemctl enable listing-monitor
systemctl start listing-monitor
```

## Architecture

```
Telegram User ←→ Telegram API ←→ Bot (Python asyncio)
                                      ↕
                                  SQLite DB
                                      ↕
                    ┌─────────┬──────────┬──────────┐
                    │ Binance │  Upbit   │ Bithumb  │
                    └─────────┴──────────┴──────────┘
```

## Roadmap

- [x] Binance listing detection
- [ ] Upbit listing detection
- [ ] Bithumb listing detection (WAF bypass)
- [ ] OKX, Bybit, Coinbase, Gate.io
- [ ] Premium tier (custom alerts, webhooks)
- [ ] Twitter/X auto-poster

## License

MIT
