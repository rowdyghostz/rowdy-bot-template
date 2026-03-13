"""
Keyboard Builders — Rowdy Shop Template
All inline. Extend with your own keyboards per project.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from typing import List, Tuple
from config import CHANNEL_URL, SUPPORT_USERNAME


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Grid Helper
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def grid(buttons: list, cols: int = 2) -> list:
    """Chunk a flat list of buttons into rows."""
    return [buttons[i:i + cols] for i in range(0, len(buttons), cols)]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Back Button (universal — reuse everywhere)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def back_row(target: str = "home") -> List[List[InlineKeyboardButton]]:
    """Returns a single-row list with a back button."""
    return [[InlineKeyboardButton("🔙  Back", callback_data=f"nav:{target}")]]


def back_markup(target: str = "home") -> InlineKeyboardMarkup:
    """Quick markup with just a back button."""
    return InlineKeyboardMarkup(back_row(target))


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Main Menu (Home Screen)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def main_menu(is_admin: bool = False) -> InlineKeyboardMarkup:
    """
    Home screen buttons. Edit these per project.
    This is the menu shown under the banner GIF.
    """
    rows = [
        [
            InlineKeyboardButton("👤  Profile", callback_data="nav:profile"),
            InlineKeyboardButton("🔧  Settings", callback_data="nav:settings"),
        ],
        [
            InlineKeyboardButton("❓  Help", callback_data="nav:help"),
            InlineKeyboardButton("ℹ️  About", callback_data="nav:about"),
        ],
        # ┌────────────────────────────────────────┐
        # │  ADD YOUR OWN MENU BUTTONS ABOVE HERE   │
        # │  e.g. Shop, Tools, Dashboard, etc.      │
        # └────────────────────────────────────────┘
    ]
    if is_admin:
        rows.append([
            InlineKeyboardButton("⚙️  Admin Panel", callback_data="nav:admin"),
        ])
    return InlineKeyboardMarkup(rows)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Profile
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def profile_actions() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔧  Settings", callback_data="nav:settings"),
        ],
        *back_row(),
    ])


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Settings
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def settings_menu() -> InlineKeyboardMarkup:
    """Add your own settings toggles here."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔔  Notifications", callback_data="setting:notifs"),
            InlineKeyboardButton("🌐  Language", callback_data="setting:lang"),
        ],
        *back_row(),
    ])


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Help / About / Support
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def help_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💬  Contact Support", url=f"https://t.me/{SUPPORT_USERNAME.lstrip('@')}"),
        ],
        *back_row(),
    ])


def about_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        *back_row(),
    ])


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Admin Panel
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def admin_panel() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📊  Stats", callback_data="admin:stats"),
            InlineKeyboardButton("👥  Users", callback_data="admin:users"),
        ],
        [
            InlineKeyboardButton("📢  Broadcast", callback_data="admin:broadcast"),
        ],
        # ┌────────────────────────────────────────┐
        # │  ADD YOUR ADMIN BUTTONS ABOVE HERE      │
        # └────────────────────────────────────────┘
        *back_row(),
    ])


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Pagination Helper (reusable for any list)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def paginated(
    items: List[Tuple[str, str]],
    page: int = 0,
    per_page: int = 5,
    nav_prefix: str = "page",
    back_target: str = "home",
) -> InlineKeyboardMarkup:
    """
    Generic paginated keyboard.
    items: list of (button_text, callback_data) tuples
    """
    total_pages = max(1, (len(items) + per_page - 1) // per_page)
    start = page * per_page
    page_items = items[start:start + per_page]

    rows = [[InlineKeyboardButton(text, callback_data=cb)] for text, cb in page_items]

    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton("◀️", callback_data=f"{nav_prefix}:{page - 1}"))
    nav.append(InlineKeyboardButton(f"  {page + 1}/{total_pages}  ", callback_data="noop"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton("▶️", callback_data=f"{nav_prefix}:{page + 1}"))
    if nav:
        rows.append(nav)

    rows += back_row(back_target)
    return InlineKeyboardMarkup(rows)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Confirm / Cancel (reusable)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def confirm_cancel(
    confirm_data: str = "confirm",
    cancel_data: str = "nav:home",
    confirm_text: str = "✅  Confirm",
    cancel_text: str = "❌  Cancel",
) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(confirm_text, callback_data=confirm_data),
            InlineKeyboardButton(cancel_text, callback_data=cancel_data),
        ]
    ])
