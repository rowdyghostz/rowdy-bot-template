"""
╔══════════════════════════════════════════╗
║     ROWDY GHOST — Bot Template Base      ║
║            Template Config 👻            ║
╚══════════════════════════════════════════╝
"""

import os
import pathlib
from dotenv import load_dotenv

load_dotenv()

# ──────────────────────────────────────────
# Bot Core
# ──────────────────────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
BOT_USERNAME = os.getenv("BOT_USERNAME", "YourBotHere")

# ──────────────────────────────────────────
# Admin IDs (comma-separated in .env)
# ──────────────────────────────────────────
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]

# ──────────────────────────────────────────
# Database
# ──────────────────────────────────────────
DATABASE_PATH = os.getenv("DATABASE_PATH", "bot_data.db")

# ──────────────────────────────────────────
# Rate Limiting
# ──────────────────────────────────────────
RATE_LIMIT_SECONDS = 1.5
FLOOD_LIMIT = 10
FLOOD_WINDOW = 30

# ──────────────────────────────────────────
# Branding — Rowdy Shop 👻
# ──────────────────────────────────────────
BRAND = "ROWDY SHOP"
BRAND_TAG = "👻 Rowdy Shop"
SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "@rowdy_support_bot")
CHANNEL_URL = os.getenv("CHANNEL_URL", "https://t.me/RowdyGhost")

# Banner GIF (sent on home screen)
BANNER_GIF = pathlib.Path(__file__).parent / "assets" / "banner.gif"

# Compact text header for sub-screens
MINI = "<b>👻 ROWDY SHOP</b>"
LINE = "━━━━━━━━━━━━━━━━━━━━"

# ──────────────────────────────────────────
# Message Templates — Edit per project
# ──────────────────────────────────────────

WELCOME_CAPTION = """<b>Welcome, {name}!</b>

<a href="https://t.me/rowdyghost">ɢʜᴏꜱᴛ 👻</a> ┆ <a href="https://rowdyshop.net/">ꜱʜᴏᴘ 🏪</a> ┆ <a href="https://t.me/rowdy_support_bot">ꜱᴜᴘᴘᴏʀᴛ 📲</a>

<i>Tap a button below to get started.</i>

Powered by: Rowdy Shop 👻"""

PROFILE_TEXT = """{mini}

<b>👤  P R O F I L E</b>
{line}

<b>┌ User:</b>  {name}
<b>├ ID:</b>  <code>{user_id}</code>
<b>├ Joined:</b>  {joined}
<b>└ Status:</b>  Active

<i>Manage your account below.</i>

Powered by: Rowdy Shop 👻"""

SETTINGS_TEXT = """{mini}

<b>🔧  S E T T I N G S</b>
{line}

Configure your preferences here.
<i>More options coming soon.</i>

Powered by: Rowdy Shop 👻"""

HELP_TEXT = """{mini}

<b>❓  H E L P</b>
{line}

<b>Getting Started</b>
Tap any button to navigate. Everything
runs through inline buttons — no commands.

<b>Support</b>
Support @rowdy_support_bot
Admin @rowdyghost

Powered by: Rowdy Shop 👻"""

ABOUT_TEXT = """{mini}

<b>ℹ️  A B O U T</b>
{line}

Built with 👻 by <b>Rowdy Shop</b>
Python • python-telegram-bot • aiosqlite

<i>Template v1.0</i>

Powered by: Rowdy Shop 👻"""

ADMIN_TEXT = """{mini}

<b>⚙️  A D M I N</b>
{line}

<b>┌ Users:</b>  {total_users}
<b>├ Active Today:</b>  {active_today}
<b>└ Uptime:</b>  ✅ Online

Select a panel:

Powered by: Rowdy Shop 👻"""

BROADCAST_PROMPT = """{mini}

<b>📢  B R O A D C A S T</b>
{line}

Type your message to send to all users.
HTML formatting is supported.

<i>Send /cancel to abort.</i>

Powered by: Rowdy Shop 👻"""
