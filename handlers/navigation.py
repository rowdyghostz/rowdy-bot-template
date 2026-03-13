"""
Navigation & Callback Router — Rowdy Shop Template
GIF banner on home. Edit-in-place sub-screens. Zero clutter.
Extend with your own screens and callbacks.
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters,
)

from config import (
    MINI, LINE, ADMIN_IDS, SUPPORT_USERNAME,
    WELCOME_CAPTION, PROFILE_TEXT, SETTINGS_TEXT,
    HELP_TEXT, ABOUT_TEXT, ADMIN_TEXT, BROADCAST_PROMPT,
)
from utils.helpers import (
    admin_only, rate_limited,
    send_banner, switch_to_banner, switch_to_text, edit_or_send,
)
from utils import keyboards as kb
from database.db import Database

logger = logging.getLogger(__name__)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# /start — the ONLY slash command
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def cmd_start(update: Update, context):
    """Entry point — sends GIF banner with main menu."""
    user = update.effective_user
    db: Database = context.bot_data["db"]
    await db.upsert_user(user.id, user.username, user.first_name)

    is_admin = user.id in ADMIN_IDS
    display_name = user.username if user.username else user.first_name or "Ghost"
    caption = WELCOME_CAPTION.format(name=display_name)

    await send_banner(
        chat_id=update.effective_chat.id,
        context=context,
        caption=caption,
        markup=kb.main_menu(is_admin=is_admin),
    )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Callback Router — all button presses
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@rate_limited
async def callback_router(update: Update, context):
    query = update.callback_query
    await query.answer()

    data = query.data
    db: Database = context.bot_data["db"]
    user = update.effective_user
    await db.upsert_user(user.id, user.username, user.first_name)

    # ── No-op (pagination info buttons, etc) ──
    if data == "noop":
        return

    # ── Home (GIF banner) ─────────────────────
    if data == "nav:home":
        is_admin = user.id in ADMIN_IDS
        display_name = user.username if user.username else user.first_name or "Ghost"
        caption = WELCOME_CAPTION.format(name=display_name)
        await switch_to_banner(query, context, caption, kb.main_menu(is_admin=is_admin))
        return

    # ── Profile ───────────────────────────────
    if data == "nav:profile":
        u = await db.get_user(user.id) or {}
        text = PROFILE_TEXT.format(
            mini=MINI, line=LINE,
            name=user.first_name or "Ghost",
            user_id=user.id,
            joined=str(u.get("created_at", "—"))[:10],
        )
        await switch_to_text(query, text, kb.profile_actions())
        return

    # ── Settings ──────────────────────────────
    if data == "nav:settings":
        text = SETTINGS_TEXT.format(mini=MINI, line=LINE)
        await switch_to_text(query, text, kb.settings_menu())
        return

    # ── Help ──────────────────────────────────
    if data == "nav:help":
        text = HELP_TEXT.format(mini=MINI, line=LINE)
        await switch_to_text(query, text, kb.help_keyboard())
        return

    # ── About ─────────────────────────────────
    if data == "nav:about":
        text = ABOUT_TEXT.format(mini=MINI, line=LINE)
        await switch_to_text(query, text, kb.about_keyboard())
        return

    # ── Settings sub-actions (placeholder) ────
    if data.startswith("setting:"):
        action = data.split(":")[1]
        text = (
            f"{MINI}\n\n"
            f"<b>🔧 {action.title()}</b>\n{LINE}\n\n"
            f"<i>This setting is not configured yet.</i>\n"
            f"<i>Wire it up in handlers/navigation.py</i>"
        )
        await switch_to_text(query, text, kb.back_markup("settings"))
        return

    # ── Admin Panel ───────────────────────────
    if data == "nav:admin":
        if user.id not in ADMIN_IDS:
            return
        total_users = await db.get_user_count()
        active = await db.get_active_today()
        text = ADMIN_TEXT.format(
            mini=MINI, line=LINE,
            total_users=total_users,
            active_today=active,
        )
        await switch_to_text(query, text, kb.admin_panel())
        return

    if data.startswith("admin:"):
        if user.id not in ADMIN_IDS:
            return
        action = data.split(":")[1]
        await handle_admin(query, context, db, user, action)
        return

    # ┌────────────────────────────────────────┐
    # │  ADD YOUR OWN CALLBACK ROUTES HERE      │
    # │                                         │
    # │  if data == "nav:yourscreen":            │
    # │      await switch_to_text(...)          │
    # │      return                              │
    # │                                         │
    # │  if data.startswith("yourprefix:"):      │
    # │      ...                                 │
    # │      return                              │
    # └────────────────────────────────────────┘

    logger.warning(f"Unhandled callback: {data}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Admin Handlers
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def handle_admin(query, context, db: Database, user, action: str):
    if action == "stats":
        total_users = await db.get_user_count()
        active = await db.get_active_today()
        text = ADMIN_TEXT.format(
            mini=MINI, line=LINE,
            total_users=total_users,
            active_today=active,
        )
        await edit_or_send(query, text, kb.admin_panel())
        return

    if action == "users":
        count = await db.get_user_count()
        active = await db.get_active_today()
        text = (
            f"{MINI}\n\n"
            f"<b>👥  U S E R S</b>\n{LINE}\n\n"
            f"<b>┌ Total:</b>  {count}\n"
            f"<b>└ Active Today:</b>  {active}"
        )
        await edit_or_send(query, text, kb.back_markup("admin"))
        return

    if action == "broadcast":
        text = BROADCAST_PROMPT.format(mini=MINI, line=LINE)
        await edit_or_send(query, text)
        context.user_data["awaiting"] = "broadcast"
        return


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Text Input Handler (broadcast, etc.)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def text_input_handler(update: Update, context):
    awaiting = context.user_data.get("awaiting")
    if not awaiting:
        return

    db: Database = context.bot_data["db"]
    user = update.effective_user
    text = update.message.text.strip()

    if text.lower() == "/cancel":
        context.user_data.pop("awaiting", None)
        await update.message.reply_text(
            "❌ Cancelled.",
            reply_markup=kb.back_markup("home"),
            parse_mode="HTML",
        )
        return

    # ── Broadcast ────────────────────
    if awaiting == "broadcast" and user.id in ADMIN_IDS:
        context.user_data.pop("awaiting", None)
        user_ids = await db.get_all_user_ids()
        sent, failed = 0, 0

        msg = f"{MINI}\n\n📢 <b>Announcement</b>\n{LINE}\n\n{text}"

        for uid in user_ids:
            try:
                await context.bot.send_message(uid, msg, parse_mode="HTML")
                sent += 1
            except Exception:
                failed += 1

        await update.message.reply_text(
            f"✅ Broadcast complete.\n<b>Sent:</b> {sent}  •  <b>Failed:</b> {failed}",
            reply_markup=kb.back_markup("admin"),
            parse_mode="HTML",
        )
        return

    # ┌────────────────────────────────────────┐
    # │  ADD YOUR OWN TEXT INPUT FLOWS HERE      │
    # │                                         │
    # │  if awaiting == "your_flow":             │
    # │      context.user_data.pop("awaiting")  │
    # │      # process text...                   │
    # │      return                              │
    # └────────────────────────────────────────┘


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Error Handler
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def error_handler(update: Update, context):
    logger.error(f"Update {update} caused error: {context.error}", exc_info=context.error)
    if update and update.callback_query:
        try:
            await update.callback_query.answer("⚠️ Something went wrong.", show_alert=True)
        except Exception:
            pass


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Register All Handlers
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def register_handlers(app: Application):
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CallbackQueryHandler(callback_router))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_input_handler))
    app.add_error_handler(error_handler)
