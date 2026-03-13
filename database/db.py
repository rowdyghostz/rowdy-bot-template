"""
Database Manager — Rowdy Shop Template
Async SQLite — Users + generic key-value store
Extend with your own tables per project.
"""

import aiosqlite
import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


class Database:
    """Async database manager. Add your own tables in init()."""

    def __init__(self, db_path: str):
        self.db_path = db_path

    async def init(self):
        """Initialize base tables. Add your own here."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.executescript("""
                -- Core user tracking
                CREATE TABLE IF NOT EXISTS users (
                    user_id     INTEGER PRIMARY KEY,
                    username    TEXT,
                    first_name  TEXT,
                    is_banned   INTEGER DEFAULT 0,
                    data        TEXT DEFAULT '{}',
                    created_at  TEXT DEFAULT (datetime('now')),
                    last_active TEXT DEFAULT (datetime('now'))
                );

                -- Generic key-value store (settings, state, etc)
                CREATE TABLE IF NOT EXISTS kv_store (
                    key   TEXT PRIMARY KEY,
                    value TEXT
                );

                -- ┌────────────────────────────────────────┐
                -- │  ADD YOUR PROJECT TABLES BELOW HERE     │
                -- └────────────────────────────────────────┘

            """)
            await db.commit()
        logger.info("Database initialized.")

    # ── User Operations ────────────────────────

    async def upsert_user(self, user_id: int, username: str = None, first_name: str = None):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO users (user_id, username, first_name)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = COALESCE(excluded.username, username),
                    first_name = COALESCE(excluded.first_name, first_name),
                    last_active = datetime('now')
            """, (user_id, username, first_name))
            await db.commit()

    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def get_user_count(self) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT COUNT(*) FROM users")
            return (await cursor.fetchone())[0]

    async def get_active_today(self) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT COUNT(*) FROM users WHERE date(last_active) = date('now')"
            )
            return (await cursor.fetchone())[0]

    async def get_all_user_ids(self) -> List[int]:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT user_id FROM users WHERE is_banned = 0")
            return [r[0] for r in await cursor.fetchall()]

    async def ban_user(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET is_banned = 1 WHERE user_id = ?", (user_id,))
            await db.commit()

    async def unban_user(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET is_banned = 0 WHERE user_id = ?", (user_id,))
            await db.commit()

    # ── Key-Value Store ────────────────────────

    async def kv_set(self, key: str, value: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO kv_store (key, value) VALUES (?, ?)",
                (key, value)
            )
            await db.commit()

    async def kv_get(self, key: str) -> Optional[str]:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT value FROM kv_store WHERE key = ?", (key,))
            row = await cursor.fetchone()
            return row[0] if row else None

    async def kv_delete(self, key: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM kv_store WHERE key = ?", (key,))
            await db.commit()

    # ── Raw Query (for your custom tables) ─────

    async def execute(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Run a raw query and return dicts. For custom project tables."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(query, params)
            if query.strip().upper().startswith("SELECT"):
                return [dict(r) for r in await cursor.fetchall()]
            await db.commit()
            return []
