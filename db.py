"""
Listing Monitor — SQLite Database
"""
import sqlite3
import threading
from datetime import datetime
from typing import Optional


class Database:
    def __init__(self, db_path: str):
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self._init_schema()

    def _init_schema(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS announcements (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                exchange    TEXT NOT NULL,
                exchange_id TEXT NOT NULL,
                title       TEXT NOT NULL,
                url         TEXT,
                coin        TEXT,
                is_listing  INTEGER DEFAULT 1,
                detected_at TIMESTAMP DEFAULT (datetime('now')),
                announced_at TIMESTAMP,
                UNIQUE(exchange, exchange_id)
            );
            CREATE TABLE IF NOT EXISTS subscribers (
                chat_id      INTEGER PRIMARY KEY,
                subscribed_at TIMESTAMP DEFAULT (datetime('now')),
                active       INTEGER DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS exchange_state (
                exchange     TEXT PRIMARY KEY,
                last_id      TEXT,
                last_checked TIMESTAMP
            );
        """)
        self.conn.commit()

    # --- State tracking ---
    def get_last_id(self, exchange: str) -> Optional[str]:
        row = self.conn.execute(
            "SELECT last_id FROM exchange_state WHERE exchange = ?", (exchange,)
        ).fetchone()
        return row["last_id"] if row else None

    def set_last_id(self, exchange: str, last_id: str):
        with self._lock:
            self.conn.execute(
                """INSERT INTO exchange_state (exchange, last_id, last_checked)
                   VALUES (?, ?, datetime('now'))
                   ON CONFLICT(exchange) DO UPDATE SET last_id=excluded.last_id, last_checked=datetime('now')""",
                (exchange, last_id),
            )
            self.conn.commit()

    # --- Announcements ---
    def is_new(self, exchange: str, exchange_id: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM announcements WHERE exchange=? AND exchange_id=?",
            (exchange, exchange_id),
        ).fetchone()
        return row is None

    def add_announcement(self, exchange: str, exchange_id: str, title: str,
                         url: str = "", coin: str = "", is_listing: int = 1,
                         announced_at: str = ""):
        with self._lock:
            self.conn.execute(
                """INSERT OR IGNORE INTO announcements
                   (exchange, exchange_id, title, url, coin, is_listing, announced_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (exchange, exchange_id, title, url, coin, is_listing,
                 announced_at or datetime.utcnow().isoformat()),
            )
            self.conn.commit()

    def get_recent(self, limit: int = 5) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM announcements WHERE is_listing=1 ORDER BY detected_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]

    # --- Subscribers ---
    def get_active_subscribers(self) -> list[int]:
        rows = self.conn.execute(
            "SELECT chat_id FROM subscribers WHERE active=1"
        ).fetchall()
        return [r["chat_id"] for r in rows]

    def add_subscriber(self, chat_id: int) -> bool:
        with self._lock:
            try:
                self.conn.execute(
                    """INSERT INTO subscribers (chat_id) VALUES (?)""",
                    (chat_id,),
                )
                self.conn.commit()
                return True
            except sqlite3.IntegrityError:
                self.conn.execute(
                    "UPDATE subscribers SET active=1 WHERE chat_id=?",
                    (chat_id,),
                )
                self.conn.commit()
                return False

    def remove_subscriber(self, chat_id: int):
        with self._lock:
            self.conn.execute(
                "UPDATE subscribers SET active=0 WHERE chat_id=?",
                (chat_id,),
            )
            self.conn.commit()

    def subscriber_count(self) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) AS cnt FROM subscribers WHERE active=1"
        ).fetchone()
        return row["cnt"] if row else 0

    def announcement_count(self) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) AS cnt FROM announcements WHERE is_listing=1"
        ).fetchone()
        return row["cnt"] if row else 0
