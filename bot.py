import json
import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes
)

# ============ CONFIG ============
BOT_TOKEN = "8265586529:AAFeGzmQGYudRQB-UV7cr7KxT9tazyxb6DA"  # Replace with your bot token
DATA_FILE = "data.json"

# List of allowed Telegram user IDs (admins)
ADMIN_IDS = [7791961671, 7494119239]  # replace with your Telegram user IDs
# ================================


# ---------- Helper functions ----------
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def is_admin(user_id):
    return user_id in ADMIN_IDS

async def reject_non_admin(update):
    await update.message.reply_text("🚫 You are not authorized to use this bot.")
# --------------------------------------


# ---------- Core Commands ----------
async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reject_non_admin(update)
        return

    args = context.args
    if len(args) < 3:
        await update.message.reply_text("Usage: /add <site> <username> <password> <link>")
        return

    site = args[0].lower()
    username = args[1]
    password = args[2]
    link = args[3] if len(args) > 3 else ""

    data = load_data()
    data[site] = {"username": username, "password": password, "link": link}
    save_data(data)

    await update.message.reply_text(f"✅ Added entry for *{site}*", parse_mode="Markdown")


async def update_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reject_non_admin(update)
        return

    args = context.args
    if len(args) < 3:
        await update.message.reply_text("Usage: /update <site> <field> <new_value>")
        return

    site = args[0].lower()
    field = args[1].lower()
    new_value = " ".join(args[2:])

    data = load_data()
    if site not in data:
        await update.message.reply_text(f"❌ No entry found for {site}")
        return

    if field not in ["username", "password", "link"]:
        await update.message.reply_text("⚠️ You can only update: username, password, or link")
        return

    data[site][field] = new_value
    save_data(data)
    await update.message.reply_text(f"✅ Updated *{field}* for *{site}*", parse_mode="Markdown")


async def delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reject_non_admin(update)
        return

    args = context.args
    if len(args) < 1:
        await update.message.reply_text("Usage: /delete <site>")
        return

    site = args[0].lower()
    data = load_data()

    if site not in data:
        await update.message.reply_text(f"❌ No entry found for {site}")
        return

    del data[site]
    save_data(data)
    await update.message.reply_text(f"🗑️ Deleted entry for *{site}*", parse_mode="Markdown")


async def list_entries(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reject_non_admin(update)
        return

    data = load_data()
    if not data:
        await update.message.reply_text("📂 No entries yet.")
        return

    msg = "🔐 *Saved Entries:*\n\n"
    for site, details in data.items():
        msg += f"• *{site}*\n"
        msg += f"  👤 {details['username']}\n"
        msg += f"  🔑 {details['password']}\n"
        if details.get("link"):
            msg += f"  🌐 {details['link']}\n"
        msg += "\n"

    await update.message.reply_text(msg, parse_mode="Markdown")


async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reject_non_admin(update)
        return

    args = context.args
    if len(args) == 1 and args[0].lower() == "confirm":
        save_data({})
        await update.message.reply_text("⚠️ All entries have been permanently deleted.")
    else:
        await update.message.reply_text(
            "⚠️ This will delete *all* stored data!\n\n"
            "If you're sure, type:\n`/clear confirm`",
            parse_mode="Markdown"
        )


# ---------- The /mark command ----------
async def mark(update: Update, context: ContextTypes.DEFAULT_TYPE):
    fancy_line = "✦ ─────────────── ✦ ─────────────── ✦"
    await update.message.reply_text(fancy_line)
# --------------------------------------


# ---------- UPDATED: /show command ----------
async def show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Usage: /show <site>
    Shows username, password, and link for the given site (admin-only).
    """
    if not is_admin(update.effective_user.id):
        await reject_non_admin(update)
        return

    args = context.args
    if len(args) < 1:
        await update.message.reply_text("Usage: /show <site>")
        return

    site = args[0].lower()
    data = load_data()

    if site not in data:
        await update.message.reply_text(f"❌ No entry found for *{site}*", parse_mode="Markdown")
        return

    details = data[site]
    msg = f"🔐 *{site}*\n\n"
    msg += f"👤 Username: `{details['username']}`\n"
    msg += f"🔑 Password: `{details['password']}`\n"
    if details.get("link"):
        msg += f"🌐 Link: {details['link']}\n"

    await update.message.reply_text(msg, parse_mode="Markdown")
# --------------------------------------


# ---------- Main Function ----------
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("update", update_entry))
    app.add_handler(CommandHandler("delete", delete))
    app.add_handler(CommandHandler("list", list_entries))
    app.add_handler(CommandHandler("clear", clear))
    app.add_handler(CommandHandler("mark", mark))
    app.add_handler(CommandHandler("show", show))  # <-- register show command

    print("🤖 Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
