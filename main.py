"""
╔══════════════════════════════════════════╗
║    ROWDY SHOP — Bot Template             ║
║              by Rowdy Shop 👻           ║
╚══════════════════════════════════════════╝

Run:  python main.py
"""

import asyncio
import logging
import sys

from telegram.ext import Application

from config import BOT_TOKEN, DATABASE_PATH
from database.db import Database
from handlers import register_handlers

# ── Logging ─────────────────────────────────
logging.basicConfig(
    format="%(asctime)s │ %(name)-20s │ %(levelname)-8s │ %(message)s",
    level=logging.INFO,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("bot.log", encoding="utf-8"),
    ],
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger("rowdy")


# ── Post-Init ──────────────────────────────
async def post_init(app: Application):
    db = Database(DATABASE_PATH)
    await db.init()
    app.bot_data["db"] = db
    logger.info("✅ Database ready.")

    me = await app.bot.get_me()
    logger.info(f"🤖 Bot live: @{me.username}  ({me.id})")
    logger.info("👻 Rowdy Shop Template is running!")


# ── Main ────────────────────────────────────
def main():
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("❌ Set BOT_TOKEN in .env before running!")
        sys.exit(1)

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    register_handlers(app)

    logger.info("Starting polling...")
    app.run_polling(
        drop_pending_updates=True,
        allowed_updates=["message", "callback_query"],
    )


if __name__ == "__main__":
    main()
