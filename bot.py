import os
from flask import Flask, request
from telegram import Update, Bot
from telegram.ext import Dispatcher, CommandHandler, MessageHandler, filters

# Env variables (Render me set karenge)
TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

bot = Bot(token=TOKEN)
app = Flask(__name__)

# Dispatcher for webhook
dispatcher = Dispatcher(bot, None, workers=0)

# Start command
async def start(update: Update, context):
    await update.message.reply_text(
        "Welcome! 🎉 Send /verify to share your contact."
    )

# Verify command
async def verify(update: Update, context):
    contact = update.message.contact
    if contact:
        phone_number = contact.phone_number
        first_name = contact.contact.first_name
        user_id = contact.contact.user_id

        await update.message.reply_text("✅ Verification successful!")
        await bot.send_message(
            ADMIN_ID,
            f"📲 New Verified User:\n👤 Name: {first_name}\n📱 Phone: {phone_number}\n🆔 UserID: {user_id}"
        )
    else:
        await update.message.reply_text("❌ Verification failed.")

# Handlers
dispatcher.add_handler(CommandHandler("start", start))
dispatcher.add_handler(CommandHandler("verify", verify))

# Webhook route
@app.route(f"/{TOKEN}", methods=["POST"])
def webhook():
    update = Update.de_json(request.get_json(force=True), bot)
    dispatcher.process_update(update)
    return "OK"

# Root route
@app.route("/")
def index():
    return "Bot is running!"

if __name__ == "__main__":
    # Set webhook on Render URL
    WEBHOOK_URL = os.getenv("RENDER_EXTERNAL_URL") + "/" + TOKEN
    bot.set_webhook(WEBHOOK_URL)
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
