"""SteppersWorld vetting bot.

Flow:
  1. A client opens @steppersworldbot and sends /start.
  2. The bot asks for their full name and how they found the store.
  3. The request is forwarded to you (the admin) with the client's Telegram ID.
  4. You reply in the bot: /approve <client_id>  or  /deny <client_id>.
  5. On approval the bot sends the client the current invite code
     and the link to the store.

Setup (local test):
  pip install "python-telegram-bot==21.*"
  export BOT_TOKEN="123456:ABC..."          # from @BotFather
  export ADMIN_CHAT_ID="123456789"          # your Telegram numeric ID: send /id to the bot
  python telegram_bot.py
"""

import logging
import os

from telegram import Update
from telegram.ext import (Application, CommandHandler, MessageHandler,
                          filters, ContextTypes)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_CHAT_ID = int(os.environ["ADMIN_CHAT_ID"])
STORE_URL = os.environ.get("STORE_URL", "")
INVITE_CODE = os.environ.get("INVITE_CODE", "")

pending = {}      # client_id -> {"name": ..., "ref": ...}
approved = set()  # client ids
states = {}       # client_id -> "name" | "ref"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_chat.id
    states[uid] = "name"
    await update.message.reply_text(
        "Welcome to SteppersWorld! \U0001F45F\n"
        "This is a private, vetted-members-only store.\n\n"
        "To request access, tell me:\n"
        "1. Your full name\n"
        "2. How you found us (who referred you?)"
    )


async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Your chat ID: {update.effective_chat.id}")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_chat.id
    text = update.message.text or ""
    state = states.get(uid)
    if uid == ADMIN_CHAT_ID:
        await update.message.reply_text(
            "Admin commands:\n/approve <client_id>\n/deny <client_id>\n"
            "/pending - list waiting requests"
        )
        return
    if state == "name":
        pending.setdefault(uid, {})["name"] = text
        states[uid] = "ref"
        await update.message.reply_text("Thanks! And how did you find us?")
    elif state == "ref":
        pending[uid]["ref"] = text
        states.pop(uid, None)
        await update.message.reply_text(
            "Request received \u2705 Our team will review it shortly. "
            "You'll get your invite code here once approved."
        )
        await context.bot.send_message(
            ADMIN_CHAT_ID,
            "\U0001F514 New access request:\n"
            f"Name: {pending[uid].get('name')}\n"
            f"Referral: {pending[uid].get('ref')}\n"
            f"Telegram ID: {uid}\n"
            f"Username: @{update.effective_user.username or 'none'}\n\n"
            f"Reply with: /approve {uid}  or  /deny {uid}"
        )
    else:
        await update.message.reply_text(
            "Send /start to request access to SteppersWorld."
        )


async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != ADMIN_CHAT_ID:
        return
    if not context.args:
        await update.message.reply_text("Usage: /approve <client_id>")
        return
    uid = int(context.args[0])
    approved.add(uid)
    link = f"\n\nStore: {STORE_URL}" if STORE_URL else ""
    await context.bot.send_message(
        uid,
        "\U0001F389 You're in! Welcome to SteppersWorld.\n"
        f"Invite code: {INVITE_CODE}{link}\n\n"
        "Keep the code private - it opens the store."
    )
    await update.message.reply_text(f"Approved {uid} and sent the invite code.")


async def deny(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != ADMIN_CHAT_ID:
        return
    uid = int(context.args[0]) if context.args else 0
    pending.pop(uid, None)
    await context.bot.send_message(uid, "Your access request was not approved at this time.")
    await update.message.reply_text(f"Denied {uid}.")


async def pending_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != ADMIN_CHAT_ID:
        return
    if not pending:
        await update.message.reply_text("No pending requests.")
        return
    lines = [f"{uid}: {d.get('name')} (ref: {d.get('ref')})" for uid, d in pending.items()]
    await update.message.reply_text("\n".join(lines))


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("approve", approve))
    app.add_handler(CommandHandler("deny", deny))
    app.add_handler(CommandHandler("pending", pending_list))
    app.add_handler(CommandHandler("id", my_id))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()


if __name__ == "__main__":
    main()
