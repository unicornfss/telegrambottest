import os
import qrcode
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Load the secrets from the .env file
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")
BOT_USERNAME = os.getenv("BOT_USERNAME")

# 1. Define the /start command response
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args and context.args[0] == "register":
        await update.message.reply_text("You are now registered to receive updates!")
    else:
        await update.message.reply_text("Hello! I am your trial bot. Send me any message, and I will echo it back!")

# 2. Define the /name command response
async def name_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    first_name = user.first_name
    username = user.username
    user_id = user.id
    
    if username:
        reply_text = f"👤 **Display Name:** {first_name}\n🏷️ **Username:** @{username}\n🆔 **User ID:** `{user_id}`"
    else:
        reply_text = f"👤 **Display Name:** {first_name}\n🏷️ **Username:** _None set_\n🆔 **User ID:** `{user_id}`"
    await update.message.reply_text(reply_text, parse_mode="Markdown")

# 3. Define the /help command response
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "🤖 **Trial Bot Help Menu**\n\n"
        "Here are the commands you can use:\n"
        "🚀 /start - Wake up the bot\n"
        "👤 /name - View your profile info\n"
        "🗺️ /directions [address] - Get a navigation link for an address\n"
        "❓ /help - Show this guide"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")

# NEW: 4. Define the /directions command response
async def directions_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # context.args captures everything after the command as a list of words
    # e.g., ["34", "maton", "drive", "telford"]
    if not context.args:
        await update.message.reply_text(
            "❌ Please provide an address!\n"
            "Example: `/directions 34 maton drive telford`",
            parse_mode="Markdown"
        )
        return

    # Join the list of words back into a single address string with spaces
    address = " ".join(context.args)
    
    # Create a safe Google Maps URL by replacing spaces with '+'
    maps_address = address.replace(" ", "+")
    google_maps_url = f"https://www.google.com/maps/search/?api=1&query={maps_address}"
    
    # Send the response back with a clickable link
    reply_text = (
        "🗺️ **Directions Requested**\n\n"
        f"Target Address: *{address}*\n\n"
        f"🔗 [Click here to open in Google Maps]({google_maps_url})"
    )
    
    await update.message.reply_text(reply_text, parse_mode="Markdown", disable_web_page_preview=False)

# 5. Define how the bot handles regular text messages
async def echo_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text_received = update.message.text
    await update.message.reply_text(f"You said: {text_received}")

# 6. Function to automatically generate your bot's QR code
def generate_bot_qr(bot_username):
    registration_url = f"https://t.me/{bot_username}?start=register"
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(registration_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save("bot_registration_qr.png")
    print(f"🎉 Success! Generated 'bot_registration_qr.png' for {bot_username}")

# 7. Main function to run everything
def main():
    generate_bot_qr(BOT_USERNAME)
    app = Application.builder().token(TOKEN).build()

    # Handlers: Added the new CommandHandler for "directions"
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("name", name_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("directions", directions_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo_message))

    print("Bot is starting up... Press Ctrl+C to stop.")
    app.run_polling()

if __name__ == '__main__':
    main()