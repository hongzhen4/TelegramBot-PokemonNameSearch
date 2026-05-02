import os
import csv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from rapidfuzz import process

TOKEN = os.getenv("TOKEN")
PORT = int(os.environ.get("PORT", 8080))

# --- LOAD CSV ---
pokemon_dict = {}

with open("japname.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        pokemon_dict[row["English"].lower()] = row["Japanese"]

names = list(pokemon_dict.keys())

# --- HANDLERS ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send a Pokémon name!")

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()

    print("CHAT ID:", update.effective_chat.id)
    print("THREAD ID:", getattr(update.message, "message_thread_id", None))
    print("TEXT:", text)

    if text in pokemon_dict:
        await update.message.reply_text(pokemon_dict[text])
        return

    match = process.extractOne(text, names)

    if match:
        best, score, _ = match
        if score >= 80:
            await update.message.reply_text(
                f"Did you mean: {best.title()}?\n\n{pokemon_dict[best]}"
            )
        else:
            await update.message.reply_text("Not found 😢")

# --- MAIN APP ---
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL, handle))

    # IMPORTANT: webhook instead of polling
    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=TOKEN,
        webhook_url=f"https://telegrambot-pokemonnamesearch-production.up.railway.app/{TOKEN}"
    )

if __name__ == "__main__":
    main()
