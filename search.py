import os
import csv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from rapidfuzz import process

# --- TOKEN (Railway env var) ---
TOKEN = os.getenv("TOKEN")

# --- LOAD POKEMON DATA ---
pokemon_dict = {}

with open("japname.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        pokemon_dict[row["English"].lower()] = row["Japanese"]

names = list(pokemon_dict.keys())

# --- START COMMAND ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send a Pokémon name in English!")

# --- MAIN HANDLER ---
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # 🔥 LOG EVERYTHING (THIS GOES TO RAILWAY LOGS)
    print("========== NEW MESSAGE ==========")
    print("CHAT ID:", update.effective_chat.id)

    if update.message:
        print("THREAD ID:", update.message.message_thread_id)
        print("TEXT:", update.message.text)

    # ignore empty messages
    if not update.message or not update.message.text:
        return

    text = update.message.text.lower()

    # exact match
    if text in pokemon_dict:
        await update.message.reply_text(pokemon_dict[text])
        return

    # fuzzy match (typo correction)
    match = process.extractOne(text, names)

    if match:
        best_match, score, _ = match

        if score >= 80:
            await update.message.reply_text(
                f"Did you mean: {best_match.title()}?\n\n{pokemon_dict[best_match]}"
            )
        else:
            await update.message.reply_text("Pokémon not found 😢")

# --- MAIN APP ---
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    # IMPORTANT: catch everything (groups + topics)
    app.add_handler(MessageHandler(filters.ALL, handle))

    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
