import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = "8245867527:AAG01VRpoRiWbBNuuPlWcK7BLo4qGNdsRio"
DATA_FILE = "tasks.json"


def load_tasks():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return []


def save_tasks(tasks):
    with open(DATA_FILE, "w") as f:
        json.dump(tasks, f)


tasks = load_tasks()


def menu():
    keyboard = [
        [InlineKeyboardButton("➕ إضافة مهمة", callback_data="add")],
        [InlineKeyboardButton("📋 عرض المهام", callback_data="list")],
        [InlineKeyboardButton("⏰ ضبط التذكير", callback_data="reminder")],
    ]
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 أهلا بك في بوت تنظيم المهام", reply_markup=menu())


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "add":
        context.user_data["adding"] = True
        await query.message.reply_text("✏️ أرسل المهمة الآن")

    elif query.data == "list":
        if not tasks:
            await query.message.reply_text("لا توجد مهام")
            return

        text = "📋 مهامك:\n"
        for i, t in enumerate(tasks):
            text += f"{i+1}- {t}\n"

        await query.message.reply_text(text)

    elif query.data == "reminder":
        context.user_data["set_time"] = True
        await query.message.reply_text("⏰ أرسل وقت التذكير (مثال 18:30)")


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if context.user_data.get("adding"):
        tasks.append(text)
        save_tasks(tasks)
        context.user_data["adding"] = False
        await update.message.reply_text("✅ تمت إضافة المهمة", reply_markup=menu())
        return

    if context.user_data.get("set_time"):
        context.user_data["set_time"] = False

        hour, minute = map(int, text.split(":"))

        chat_id = update.effective_chat.id

        async def reminder(context: ContextTypes.DEFAULT_TYPE):
            if tasks:
                msg = "⏰ تذكير بالمهام:\n"
                for t in tasks:
                    msg += f"- {t}\n"
                await context.bot.send_message(chat_id=chat_id, text=msg)

        context.job_queue.run_daily(
            reminder,
            time=datetime.time(hour=hour, minute=minute),
        )

        await update.message.reply_text("✅ تم ضبط التذكير اليومي", reply_markup=menu())


import datetime

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buttons))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

app.run_polling()