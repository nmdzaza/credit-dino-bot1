# Credit Dino (NMD Zaza) Telegram Bot

Complete Telegram bot for credit repair intake and payment collection.

## Features

✓ Service selection (Credit Cleaning $500 / Coaching $300)
✓ Payment screenshot collection (Bitcoin and Algorand only)
✓ Google Form integration for user data collection
✓ Authorization confirmation
✓ User receipts with all submission details
✓ Admin notifications with payment screenshots
✓ Status tracking (pending/in_progress/completed)
✓ Edit info command
✓ Coaching booking link (after receipt for coaching users)
✓ SQLite database for user data persistence
✓ File storage for payment screenshots

## Setup Instructions

### 1. Create Telegram Bot

1. Message @BotFather on Telegram
2. Send `/newbot`
3. Follow prompts to create your bot
4. Copy the bot token

### 2. Get Admin Chat ID

1. Start a chat with @userinfobot
2. Copy your Telegram user ID
3. This will be your ADMIN_CHAT_ID

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file or export these variables:

```bash
export TELEGRAM_BOT_TOKEN="your_bot_token_here"
export ADMIN_CHAT_ID="your_admin_telegram_id_here"
```

Or edit the bot file directly and replace:
- `BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")`
- `ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "YOUR_ADMIN_CHAT_ID")`

### 5. Update Coaching URL (Optional)

When you have your coaching booking link, update this line in `credit_dino_bot.py`:

```python
COACHING_BOOKING_URL = "https://calendly.com/your-link-here"
```

### 6. Run the Bot

```bash
python credit_dino_bot.py
```

The bot will:
- Create `credit_dino.db` SQLite database
- Create `payment_screenshots/` folder for files
- Start listening for messages

## Bot Flow

### User Journey

1. **Start** → User types `/start`
   - Sees service options
   - Gets Credit Dino signup link ($40)

2. **Service Selection** → User clicks button
   - "We clean your credit for you ($500)"
   - "I'll learn and do it myself (Coaching $300)"

3. **Payment** → User sees payment addresses
   - Bitcoin: `1ChsJkWsN7aRwbLvb3hoXJYuy6113EDuf1`
   - Algorand: `STRVSXB57F74LOTTR3DZHC7SWKYAI6UWXHMEQJ2ANPSI5MHUZEBYN3ZRHU`
   - User uploads screenshot

4. **Form** → Bot sends Google Form link
   - User fills out complete intake form
   - User types `DONE` when complete

5. **Authorization** → User types `I AUTHORIZE`
   - Confirms permission to store/use data

6. **Receipt** → Bot sends confirmation
   - Shows all submitted items
   - Admin receives notification + screenshot

7. **Coaching Link** → If coaching selected
   - User gets booking button

### Admin Notifications

Admin receives:
- Text message with user details, service type, timestamp
- Payment screenshot as document
- Link to Google Form (for manual review)

### User Commands

- `/start` - Begin process
- `STATUS` - Check case status
- `EDIT INFO` - Get form link again
- `/cancel` - Cancel current process

## Database Schema

```sql
users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    service_type TEXT,
    payment_screenshot_path TEXT,
    form_completed INTEGER,
    authorized INTEGER,
    status TEXT,
    created_at TEXT,
    updated_at TEXT
)
```

## Status Values

- `pending` - Initial state after submission
- `in_progress` - Admin manually updates
- `completed` - Admin manually updates

To update status, connect to database:

```bash
sqlite3 credit_dino.db
UPDATE users SET status = 'in_progress' WHERE user_id = 123456789;
```

## File Storage

Payment screenshots stored in: `payment_screenshots/`

Format: `{user_id}_{timestamp}.{extension}`

## Configuration Reference

All URLs and addresses are hardcoded as specified:

```python
CREDIT_DINO_SIGNUP_URL = "https://creditdyno.com/signup452ar.asp?GUID=YQFG2PRTWLE9&tGUID=503A797B-FE32-4F06-A48A-E73BCA50A5B1"

ONBOARDING_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSf5ooZnYzD7GJ0V6KrKI4FqVOw0oyBaI3uljDAYxG4dPFpsCw/viewform?pli=1"

BTC_ADDRESS = "1ChsJkWsN7aRwbLvb3hoXJYuy6113EDuf1"
ALGO_ADDRESS = "STRVSXB57F74LOTTR3DZHC7SWKYAI6UWXHMEQJ2ANPSI5MHUZEBYN3ZRHU"
```

## Deployment Options

### Option 1: Local/VPS

```bash
python credit_dino_bot.py
```

Keep running with `screen`, `tmux`, or `systemd`

### Option 2: Systemd Service (Linux)

Create `/etc/systemd/system/credit-dino-bot.service`:

```ini
[Unit]
Description=Credit Dino Telegram Bot
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/bot
Environment="TELEGRAM_BOT_TOKEN=your_token"
Environment="ADMIN_CHAT_ID=your_id"
ExecStart=/usr/bin/python3 credit_dino_bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable credit-dino-bot
sudo systemctl start credit-dino-bot
```

### Option 3: Docker

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY credit_dino_bot.py .
CMD ["python", "credit_dino_bot.py"]
```

Run:
```bash
docker build -t credit-dino-bot .
docker run -d \
  -e TELEGRAM_BOT_TOKEN="your_token" \
  -e ADMIN_CHAT_ID="your_id" \
  -v $(pwd)/credit_dino.db:/app/credit_dino.db \
  -v $(pwd)/payment_screenshots:/app/payment_screenshots \
  credit-dino-bot
```

## Troubleshooting

**Bot doesn't respond:**
- Check token is correct
- Ensure bot is running (`python credit_dino_bot.py`)
- Check logs for errors

**Admin doesn't receive notifications:**
- Verify ADMIN_CHAT_ID is your Telegram user ID
- Start a chat with your bot first
- Check bot has permission to message you

**Payment screenshots not saving:**
- Check `payment_screenshots/` folder exists
- Verify write permissions

**Database errors:**
- Delete `credit_dino.db` and restart (will lose data)
- Check file permissions

## Support

For issues or questions, check the bot logs for detailed error messages.

## License

Proprietary - Credit Dino (NMD Zaza)
