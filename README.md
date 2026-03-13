# 👻 ROWDY GHOST — Telegram Bot Template

A clean, modern base template for building Telegram bots.
GIF banner, edit-in-place UI, all inline buttons, zero clutter.

**Built by Rowdy Ghost.**

---

## ⚡ What You Get

- **GIF Banner** — Animated banner on the home screen (cached after first send)
- **Edit-in-Place** — Sub-screens replace the current message, no chat spam
- **All Inline Buttons** — No slash commands except `/start`
- **Admin Panel** — Stats, user list, broadcast to all users
- **User Tracking** — Auto-registers every user, tracks activity
- **Rate Limiting** — Per-user cooldown + flood protection
- **Key-Value Store** — Built-in kv table for settings/state
- **Modular Structure** — Add screens, handlers, and tables easily
- **Rowdy Ghost Branding** — Mini banner headers on every screen

---

## 🚀 Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env → set BOT_TOKEN and ADMIN_IDS
python main.py
```

---

## 📁 Structure

```
rowdy-bot/
├── main.py                 # Entry point
├── config.py               # Branding, messages, settings
├── requirements.txt
├── .env.example
├── assets/
│   └── banner.gif          # Your GIF banner
├── handlers/
│   ├── __init__.py
│   └── navigation.py       # Callback router & screens
├── utils/
│   ├── __init__.py
│   ├── keyboards.py        # Inline keyboard builders
│   └── helpers.py          # Rate limiter, banner sender, edit tools
└── database/
    ├── __init__.py
    └── db.py               # Async SQLite (users + kv store)
```

---

## 🔧 How to Extend

### Add a new screen

1. **config.py** — Add your message template
2. **keyboards.py** — Add the keyboard for that screen
3. **navigation.py** — Add the callback route + renderer

```python
# In navigation.py callback_router:
if data == "nav:myscreen":
    text = "Your screen content here"
    await switch_to_text(query, text, kb.my_keyboard())
    return
```

### Add a main menu button

```python
# In keyboards.py main_menu():
rows = [
    [...existing buttons...],
    [InlineKeyboardButton("🆕  My Feature", callback_data="nav:myscreen")],
    ...
]
```

### Add a database table

```python
# In database/db.py init():
CREATE TABLE IF NOT EXISTS my_table (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ...
);
```

### Add a text input flow

```python
# 1. Set the awaiting flag from a callback:
context.user_data["awaiting"] = "my_flow"

# 2. Handle it in text_input_handler in navigation.py:
if awaiting == "my_flow":
    context.user_data.pop("awaiting")
    # process the text input...
    return
```

---

## 🎨 UI Flow

```
/start → GIF Banner + Main Menu
    ├── 👤 Profile → User info + settings link
    ├── 🔧 Settings → Notification / language toggles
    ├── ❓ Help → How to use + support link
    ├── ℹ️ About → Credits
    ├── 📢 Channel → External link
    └── ⚙️ Admin (admin only)
        ├── 📊 Stats → User count, active today
        ├── 👥 Users → User management
        └── 📢 Broadcast → Send message to all users
```

Home = GIF banner (animation message)
Sub-screens = Text messages (edited in place)
Back to Home = Delete text, resend GIF

---

## 🖼 Banner

Drop your GIF in `assets/banner.gif`. The bot caches the `file_id` after the first send so subsequent loads are instant from Telegram's servers.

---

**👻 Rowdy Ghost** — *dev different.*
