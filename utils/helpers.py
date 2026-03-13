"""
Utilities — Rowdy Shop Template
Rate limiting, decorators, edit-in-place, banner tools
"""

import time
import logging
from functools import wraps
from collections import defaultdict
from telegram import Update, CallbackQuery, InputFile

from config import ADMIN_IDS, RATE_LIMIT_SECONDS, FLOOD_LIMIT, FLOOD_WINDOW, BANNER_GIF

logger = logging.getLogger(__name__)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Rate Limiter
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class RateLimiter:
    def __init__(self):
        self._last: dict[int, float] = {}
        self._counts: dict[int, list] = defaultdict(list)

    def check(self, user_id: int) -> bool:
        now = time.time()
        if now - self._last.get(user_id, 0) < RATE_LIMIT_SECONDS:
            return False
        actions = [t for t in self._counts[user_id] if now - t < FLOOD_WINDOW]
        self._counts[user_id] = actions
        if len(actions) >= FLOOD_LIMIT:
            return False
        self._last[user_id] = now
        self._counts[user_id].append(now)
        return True


rate_limiter = RateLimiter()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Decorators
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def admin_only(func):
    @wraps(func)
    async def wrapper(update: Update, context):
        user_id = update.effective_user.id
        if user_id not in ADMIN_IDS:
            q = update.callback_query
            if q:
                await q.answer("⛔ Admin access required.", show_alert=True)
            return
        return await func(update, context)
    return wrapper


def rate_limited(func):
    @wraps(func)
    async def wrapper(update: Update, context):
        user_id = update.effective_user.id
        if user_id in ADMIN_IDS:
            return await func(update, context)
        if not rate_limiter.check(user_id):
            q = update.callback_query
            if q:
                await q.answer("⏱ Slow down!", show_alert=True)
            return
        return await func(update, context)
    return wrapper


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Banner — Send GIF with caption & buttons
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def send_banner(chat_id, context, caption: str, markup=None):
    """
    Send the banner GIF as a new message with caption.
    Caches the file_id after first send for speed.
    """
    file_id = context.bot_data.get("_banner_file_id")

    try:
        if file_id:
            msg = await context.bot.send_animation(
                chat_id=chat_id,
                animation=file_id,
                caption=caption,
                reply_markup=markup,
                parse_mode="HTML",
            )
        else:
            with open(BANNER_GIF, "rb") as f:
                msg = await context.bot.send_animation(
                    chat_id=chat_id,
                    animation=InputFile(f, filename="banner.gif"),
                    caption=caption,
                    reply_markup=markup,
                    parse_mode="HTML",
                )
            # Cache the file_id so subsequent sends are instant
            if msg.animation:
                context.bot_data["_banner_file_id"] = msg.animation.file_id

        return msg
    except Exception as e:
        logger.error(f"Banner send failed: {e}")
        # Fallback: send as plain text
        return await context.bot.send_message(
            chat_id=chat_id,
            text=caption,
            reply_markup=markup,
            parse_mode="HTML",
        )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Edit-in-Place  (for text-only sub-screens)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def edit_or_send(query: CallbackQuery, text: str, markup=None, parse_mode="HTML"):
    """
    Edit the current message text or caption in place.
    Falls back to delete + send if editing fails.
    """
    # Determine if message is media (animation, photo, video)
    if query.message.animation or query.message.photo or query.message.video:
        # Edit caption of media message
        try:
            await query.edit_message_caption(
                caption=text,
                reply_markup=markup,
                parse_mode=parse_mode,
            )
            return
        except Exception:
            # Fallback: delete media and send text
            try:
                await query.message.delete()
            except Exception:
                pass
            try:
                await query.message.chat.send_message(
                    text=text,
                    reply_markup=markup,
                    parse_mode=parse_mode,
                    disable_web_page_preview=True,
                )
            except Exception as e:
                logger.error(f"edit_or_send fallback failed: {e}")
            return
    else:
        # Message is text, edit text
        try:
            await query.edit_message_text(
                text=text,
                reply_markup=markup,
                parse_mode=parse_mode,
                disable_web_page_preview=True,
            )
        except Exception:
            # Fallback: delete and send new text
            try:
                await query.message.delete()
            except Exception:
                pass
            try:
                await query.message.chat.send_message(
                    text=text,
                    reply_markup=markup,
                    parse_mode=parse_mode,
                    disable_web_page_preview=True,
                )
            except Exception as e:
                logger.error(f"edit_or_send fallback failed: {e}")


async def switch_to_banner(query, context, caption: str, markup=None):
    """
    If current message is media, edit its caption back to home caption.
    If current message is text, delete it and send banner (fallback).
    """
    if query.message.animation or query.message.photo or query.message.video:
        # Edit caption of existing media message back to home
        try:
            await query.edit_message_caption(
                caption=caption,
                reply_markup=markup,
                parse_mode="HTML",
            )
        except Exception:
            # Fallback: delete and send fresh banner
            try:
                await query.message.delete()
            except Exception:
                pass
            await send_banner(query.message.chat_id, context, caption, markup)
    else:
        # Current message is text, delete and send banner
        try:
            await query.message.delete()
        except Exception:
            pass
        await send_banner(query.message.chat_id, context, caption, markup)


async def switch_to_text(query, text: str, markup=None):
    """
    If current message is a GIF/media, edit its caption.
    If current message is already text, edit in place.
    """
    if query.message.animation or query.message.photo or query.message.video:
        # Edit caption of existing media message
        try:
            await query.edit_message_caption(
                caption=text,
                reply_markup=markup,
                parse_mode="HTML",
            )
        except Exception:
            # Fallback: delete and send new text message
            try:
                await query.message.delete()
            except Exception:
                pass
            await query.message.chat.send_message(
                text=text,
                reply_markup=markup,
                parse_mode="HTML",
                disable_web_page_preview=True,
            )
    else:
        # Already a text message, edit normally
        await edit_or_send(query, text, markup)
