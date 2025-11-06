import os
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)
import sqlite3
import json

# Configuration
BRAND_NAME = "Credit Dino (NMD Zaza)"
CREDIT_DINO_SIGNUP_URL = "https://creditdyno.com/signup452ar.asp?GUID=YQFG2PRTWLE9&tGUID=503A797B-FE32-4F06-A48A-E73BCA50A5B1"
ONBOARDING_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSf5ooZnYzD7GJ0V6KrKI4FqVOw0oyBaI3uljDAYxG4dPFpsCw/viewform?pli=1"
COACHING_BOOKING_URL = "https://app.cal.com/credit-dino/coaching"  # Replace when provided
BTC_ADDRESS = "1ChsJkWsN7aRwbLvb3hoXJYuy6113EDuf1"
ALGO_ADDRESS = "STRVSXB57F74LOTTR3DZHC7SWKYAI6UWXHMEQJ2ANPSI5MHUZEBYN3ZRHU"

# Bot token from environment
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "YOUR_ADMIN_CHAT_ID")  # Admin Telegram ID or channel

# Conversation states
CHOOSING_SERVICE, AWAITING_PAYMENT_SCREENSHOT, AWAITING_FORM_CONFIRMATION, AWAITING_AUTHORIZATION = range(4)

# Database setup
def init_db():
    conn = sqlite3.connect('credit_dino.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            service_type TEXT,
            payment_screenshot_path TEXT,
            form_completed INTEGER DEFAULT 0,
            authorized INTEGER DEFAULT 0,
            status TEXT DEFAULT 'pending',
            created_at TEXT,
            updated_at TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Helper functions
def get_user_data(user_id):
    conn = sqlite3.connect('credit_dino.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return {
            'user_id': row[0],
            'username': row[1],
            'first_name': row[2],
            'service_type': row[3],
            'payment_screenshot_path': row[4],
            'form_completed': row[5],
            'authorized': row[6],
            'status': row[7],
            'created_at': row[8],
            'updated_at': row[9]
        }
    return None

def save_user_data(user_id, username, first_name, service_type=None, payment_screenshot_path=None, 
                   form_completed=None, authorized=None, status=None):
    conn = sqlite3.connect('credit_dino.db')
    c = conn.cursor()
    
    existing = get_user_data(user_id)
    now = datetime.utcnow().isoformat()
    
    if existing:
        updates = []
        params = []
        if service_type is not None:
            updates.append('service_type = ?')
            params.append(service_type)
        if payment_screenshot_path is not None:
            updates.append('payment_screenshot_path = ?')
            params.append(payment_screenshot_path)
        if form_completed is not None:
            updates.append('form_completed = ?')
            params.append(form_completed)
        if authorized is not None:
            updates.append('authorized = ?')
            params.append(authorized)
        if status is not None:
            updates.append('status = ?')
            params.append(status)
        updates.append('updated_at = ?')
        params.append(now)
        params.append(user_id)
        
        c.execute(f'UPDATE users SET {", ".join(updates)} WHERE user_id = ?', params)
    else:
        c.execute('''
            INSERT INTO users (user_id, username, first_name, service_type, payment_screenshot_path, 
                             form_completed, authorized, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, username, first_name, service_type, payment_screenshot_path,
              form_completed or 0, authorized or 0, status or 'pending', now, now))
    
    conn.commit()
    conn.close()

# Command handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    # Save or update user
    save_user_data(user.id, user.username, user.first_name)
    
    keyboard = [
        [InlineKeyboardButton("We clean your credit for you ($500)", callback_data='service_cleaning')],
        [InlineKeyboardButton("I'll learn and do it myself (Coaching $300)", callback_data='service_coaching')],
        [InlineKeyboardButton("Create Credit Dino Account ($40)", url=CREDIT_DINO_SIGNUP_URL)]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"Welcome to {BRAND_NAME}\n\n"
        "Choose your service:\n\n"
        "• We clean your credit for you ($500)\n"
        "• I'll learn and do it myself (Coaching $300)\n\n"
        "Before we start, make sure you have a Credit Dino account ($40).",
        reply_markup=reply_markup
    )
    
    return CHOOSING_SERVICE

async def service_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    service_type = query.data.replace('service_', '')
    
    # Save service selection
    save_user_data(user.id, user.username, user.first_name, service_type=service_type)
    
    price = "$500" if service_type == "cleaning" else "$300"
    
    await query.edit_message_text(
        f"You selected: {'Credit Cleaning Service' if service_type == 'cleaning' else 'Credit Coaching'} ({price})\n\n"
        "Send your payment to one of these addresses:\n\n"
        f"Bitcoin:\n{BTC_ADDRESS}\n\n"
        f"Algorand:\n{ALGO_ADDRESS}\n\n"
        "After sending payment, upload a screenshot here to continue."
    )
    
    return AWAITING_PAYMENT_SCREENSHOT

async def payment_screenshot_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    # Check if photo or document
    file_obj = None
    file_extension = ""
    
    if update.message.photo:
        file_obj = await update.message.photo[-1].get_file()
        file_extension = "jpg"
    elif update.message.document:
        file_obj = await update.message.document.get_file()
        file_extension = update.message.document.file_name.split('.')[-1] if '.' in update.message.document.file_name else "file"
    
    if not file_obj:
        await update.message.reply_text("Please upload a screenshot or PDF of your payment.")
        return AWAITING_PAYMENT_SCREENSHOT
    
    # Save file
    os.makedirs('payment_screenshots', exist_ok=True)
    file_path = f"payment_screenshots/{user.id}_{datetime.utcnow().timestamp()}.{file_extension}"
    await file_obj.download_to_drive(file_path)
    
    # Update database
    save_user_data(user.id, user.username, user.first_name, payment_screenshot_path=file_path)
    
    # Get service type from context
    service_type = context.user_data.get('service_type', 'cleaning')
    
    if service_type == 'cleaning':
        # Credit cleaning users need to fill form
        await update.message.reply_text(
            "Payment screenshot received.\n\n"
            f"Now, please fill out this form completely:\n{ONBOARDING_FORM_URL}\n\n"
            "When you're done, type DONE to continue."
        )
        return AWAITING_FORM_CONFIRMATION
    else:
        # Coaching users skip the form and go directly to authorization
        await update.message.reply_text(
            "Payment screenshot received.\n\n"
            "To authorize us to use and store your information for credit coaching, type:\n\n"
            "I AUTHORIZE"
        )
        # Mark form as completed for coaching users
        save_user_data(user.id, user.username, user.first_name, form_completed=1)
        return AWAITING_AUTHORIZATION

async def form_completed(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_text = update.message.text.strip().upper()
    
    if message_text != "DONE":
        await update.message.reply_text(
            f"Please fill out the form first:\n{ONBOARDING_FORM_URL}\n\n"
            "When you're done, type DONE"
        )
        return AWAITING_FORM_CONFIRMATION
    
    user = update.effective_user
    save_user_data(user.id, user.username, user.first_name, form_completed=1)
    
    await update.message.reply_text(
        "Form completed.\n\n"
        "To authorize us to use and store your information to perform credit repair, type:\n\n"
        "I AUTHORIZE"
    )
    
    return AWAITING_AUTHORIZATION

async def authorization_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_text = update.message.text.strip().upper()
    
    if message_text != "I AUTHORIZE":
        await update.message.reply_text(
            "To continue, type:\n\nI AUTHORIZE"
        )
        return AWAITING_AUTHORIZATION
    
    user = update.effective_user
    save_user_data(user.id, user.username, user.first_name, authorized=1)
    
    # Get user data
    user_data = get_user_data(user.id)
    
    # Send receipt to user
    receipt_message = (
        f"✓ Receipt - {BRAND_NAME}\n\n"
        f"Service: {'Credit Cleaning ($500)' if user_data['service_type'] == 'cleaning' else 'Credit Coaching ($300)'}\n"
        f"Payment Screenshot: Received\n"
        f"Form: Completed\n"
        f"Authorization: Confirmed\n"
        f"Status: Pending\n\n"
        f"Your submission has been received. We'll begin processing your case."
    )
    
    await update.message.reply_text(receipt_message)
    
    # Send to admin
    try:
        admin_message = (
            f"🔔 New Submission - {BRAND_NAME}\n\n"
            f"User: @{user.username or 'N/A'} ({user.first_name})\n"
            f"User ID: {user.id}\n"
            f"Service: {user_data['service_type']}\n"
            f"Payment Screenshot: {user_data['payment_screenshot_path']}\n"
            f"Form: {ONBOARDING_FORM_URL}\n"
            f"Status: {user_data['status']}\n"
            f"Time: {datetime.utcnow().isoformat()}"
        )
        
        # Send text to admin
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=admin_message)
        
        # Forward payment screenshot
        with open(user_data['payment_screenshot_path'], 'rb') as photo_file:
            await context.bot.send_document(
                chat_id=ADMIN_CHAT_ID,
                document=photo_file,
                caption=f"Payment screenshot from User {user.id}"
            )
    except Exception as e:
        logger.error(f"Failed to send admin notification: {e}")
    
    # If coaching, show booking link
    if user_data['service_type'] == 'coaching':
        keyboard = [[InlineKeyboardButton("Book Your Coaching Call", url=COACHING_BOOKING_URL)]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "Book your coaching call:",
            reply_markup=reply_markup
        )
    
    return ConversationHandler.END

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_data = get_user_data(user.id)
    
    if not user_data:
        await update.message.reply_text("You haven't started the process yet. Type /start to begin.")
        return
    
    status_map = {
        'pending': 'Pending',
        'in_progress': 'In Progress',
        'completed': 'Completed'
    }
    
    status_text = status_map.get(user_data['status'], 'Unknown')
    
    await update.message.reply_text(f"Your case status: {status_text}")

async def edit_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"To edit your information, please fill out the form again:\n{ONBOARDING_FORM_URL}"
    )

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Cancelled. Type /start to begin again.")
    return ConversationHandler.END

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_text = update.message.text.strip().upper()
    
    if message_text == "STATUS":
        await status(update, context)
    elif message_text == "EDIT INFO":
        await edit_info(update, context)
    else:
        await update.message.reply_text("Use /start to begin, or type STATUS or EDIT INFO")

def main():
    # Initialize database
    init_db()
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            CHOOSING_SERVICE: [
                CallbackQueryHandler(service_selected, pattern='^service_')
            ],
            AWAITING_PAYMENT_SCREENSHOT: [
                MessageHandler(filters.PHOTO | filters.Document.ALL, payment_screenshot_received)
            ],
            AWAITING_FORM_CONFIRMATION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, form_completed)
            ],
            AWAITING_AUTHORIZATION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, authorization_received)
            ],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
        allow_reentry=True
    )
    
    application.add_handler(conv_handler)
    
    # Status and edit handlers (work outside conversation)
    application.add_handler(MessageHandler(filters.Regex(r'(?i)^(status|edit info)$'), text_handler))
    
    # Start bot
    logger.info(f"Starting {BRAND_NAME} bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
