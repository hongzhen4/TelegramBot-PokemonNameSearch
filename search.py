from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from rapidfuzz import process
import csv

TOKEN = "8759580961:AAEwkd7iNnvYGcT-DLYFOHUdruPrR-3uNpc"

# --- Load CSV ---
pokemon_dict = {}

with open("japname.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        pokemon_dict[row["English"].lower()] = row["Japanese"]

names = list(pokemon_dict.keys())

# --- START ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send a Pokémon name in English!")

async def debug(update, context):
    print(update.effective_chat.id)

# --- MESSAGE HANDLER ---
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    print(update.message)

    # exact match
    if text in pokemon_dict:
        await update.message.reply_text(pokemon_dict[text])
        return

    # fuzzy match (typo correction)
    match, score, _ = process.extractOne(text, names)

    if score >= 80:
        await update.message.reply_text(
            f"Did you mean: {match.title()}?\n\n{pokemon_dict[match]}"
        )
    else:
        await update.message.reply_text("Pokémon not found 😢")

async def handler(update, context):
    print("CHAT ID:", update.effective_chat.id)
    print("THREAD ID:", getattr(update.message, "message_thread_id", None))

# --- APP ---
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

app.run_polling()
