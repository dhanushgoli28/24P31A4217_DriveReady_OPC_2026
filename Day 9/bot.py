import asyncio, logging, os, uuid
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from langgraph.types import Command
from langgraph.errors import GraphRecursionError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[logging.FileHandler("team.log", encoding="utf-8"), logging.StreamHandler()],
)
logging.getLogger("httpx").setLevel(logging.WARNING)  # hide Telegram polling noise

from team import graph  # tools.py loads .env

log = logging.getLogger("team")
OWNER_CHAT_ID = int(os.environ.get("OWNER_CHAT_ID", "0"))
user_threads = {}  # chat_id -> active thread_id (supports multi-turn orders per customer)
pending = {}       # thread_id -> customer chat_id


def run_team(payload, tid):
    config = {"configurable": {"thread_id": tid}, "recursion_limit": 15}
    return graph.invoke(payload, config)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_threads[update.effective_chat.id] = str(uuid.uuid4())
    await update.message.reply_text(
        "Welcome to Powerproductes.com! Ask about V-Guard fans, water heaters, Hager MCBs, wiring specs, or place an order."
    )


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Powerproductes.com Catalog:\n"
        "• V-Guard Glado 1200mm Ceiling Fan — Rs 2,300 (10A MCB)\n"
        "• V-Guard 3LT Valco Water Heater — Rs 3,100 (20A MCB)\n"
        "• V-Guard 1 sqmm PVC Wire 90m — Rs 1,911 (10A MCB)\n"
        "• Hager MCB 10A / 20A — Rs 150\n"
        "• Osram 0.5W Yellow LED Bulb — Rs 49\n\n"
        "To order, send: Your Name, Item, Quantity, and Delivery City."
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"Your chat id is {update.effective_chat.id}")


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    text = update.message.text.strip()
    if text.lower().startswith("owner:"):  # block customers from spoofing "Owner:"
        text = text[6:].strip()
    if chat_id == OWNER_CHAT_ID:           # identify owner strictly by Telegram chat ID
        text = "Owner: " + text
        tid = str(uuid.uuid4())
    else:
        tid = user_threads.setdefault(chat_id, str(uuid.uuid4()))

    log.info("telegram: new request from %s", "owner" if chat_id == OWNER_CHAT_ID else "customer")
    try:
        result = await asyncio.to_thread(
            run_team, {"message": text, "done": [], "messages": [text]}, tid
        )
    except GraphRecursionError:
        user_threads[chat_id] = str(uuid.uuid4())
        await update.message.reply_text(
            "Sorry, that took longer than expected. Our store owner will reply personally."
        )
        return
    except Exception:
        log.exception("team error")
        await update.message.reply_text("Sorry, something went wrong. Please try again in a minute.")
        return

    if "__interrupt__" in result:
        o = result["__interrupt__"][0].value["order"]
        pending[tid] = chat_id
        user_threads[chat_id] = str(uuid.uuid4())  # start fresh thread for customer's next order
        buttons = InlineKeyboardMarkup([[
            InlineKeyboardButton("Approve", callback_data=f"yes|{tid}"),
            InlineKeyboardButton("Decline", callback_data=f"no|{tid}"),
        ]])
        await context.bot.send_message(
            OWNER_CHAT_ID,
            f"New Powerproductes Order:\n"
            f"Customer: {o['name']} · {o['qty']} x {o['item']}\n"
            f"City: {o['delivery_city']} · Contractor/GST: {'Yes' if o['bulk_contractor'] else 'No'}\n"
            f"Spec: {o['spec_note']}\n"
            f"Total: Rs {o['total']}",
            reply_markup=buttons,
        )
    await update.message.reply_text(result.get("reply", "Thanks! How can I help you with Powerproductes.com?"))


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    if query.from_user.id != OWNER_CHAT_ID:
        return
    answer, tid = query.data.split("|")
    customer = pending.pop(tid, None)
    if customer is None:
        await query.edit_message_text("Already handled.")
        return
    result = await asyncio.to_thread(run_team, Command(resume=answer), tid)
    await query.edit_message_text(query.message.text + ("\n\nApproved" if answer == "yes" else "\n\nDeclined"))
    await context.bot.send_message(customer, result["reply"])


def main() -> None:
    app = Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    print("Powerproductes.com Telegram Bot is running... Press Ctrl+C to stop.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()