# Credit Dino Bot - Quick Start Guide

## 1. Get Your Bot Token

1. Open Telegram and search for @BotFather
2. Send: `/newbot`
3. Choose a name: `Credit Dino NMD Zaza`
4. Choose a username: `creditdino_nmd_bot` (must end in 'bot')
5. Copy the token that looks like: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`

## 2. Get Your Admin ID

1. Search for @userinfobot on Telegram
2. Start a chat - it will send your user ID
3. Copy the number (e.g., `987654321`)

## 3. Install and Run

```bash
# Install dependencies
pip install python-telegram-bot==20.7

# Set environment variables (replace with your values)
export TELEGRAM_BOT_TOKEN="1234567890:ABCdefGHIjklMNOpqrsTUVwxyz"
export ADMIN_CHAT_ID="987654321"

# Run the bot
python credit_dino_bot.py
```

## 4. Test Your Bot

1. Open Telegram
2. Search for your bot username
3. Click "Start"
4. You should see the welcome message with service options

## 5. Update Coaching Link (When Available)

Edit `credit_dino_bot.py` line 16:

```python
COACHING_BOOKING_URL = "your_calendly_or_booking_link_here"
```

## Admin Commands

View all users:
```bash
python admin.py list
```

View user details:
```bash
python admin.py view 123456789
```

Update user status:
```bash
python admin.py update 123456789 in_progress
python admin.py update 123456789 completed
```

## Testing the Full Flow

1. User types `/start`
2. User clicks "We clean your credit for you ($500)"
3. User sees Bitcoin and Algorand addresses
4. User sends a screenshot (any image)
5. User gets Google Form link
6. User types `DONE`
7. User types `I AUTHORIZE`
8. User receives receipt
9. Admin receives notification with screenshot

## Files Created

- `credit_dino.db` - SQLite database
- `payment_screenshots/` - Folder for payment images

## Troubleshooting

**"Unauthorized" error:**
- Check your bot token is correct
- Make sure there are no extra spaces

**Admin not receiving messages:**
- Verify your Admin Chat ID
- Start a chat with your bot first
- Bot must send you at least one message before you can receive notifications

**Bot not responding:**
- Check the terminal for errors
- Make sure the bot is running
- Restart: Ctrl+C then run again

## Production Deployment

### Keep Running 24/7

**Option A - Screen (simple):**
```bash
screen -S creditdino
python credit_dino_bot.py
# Press Ctrl+A then D to detach
# Reconnect: screen -r creditdino
```

**Option B - Systemd (recommended):**
```bash
# Create service file
sudo nano /etc/systemd/system/credit-dino-bot.service

# Paste:
[Unit]
Description=Credit Dino Bot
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

# Enable and start
sudo systemctl enable credit-dino-bot
sudo systemctl start credit-dino-bot
sudo systemctl status credit-dino-bot
```

## Security Notes

- Never share your bot token
- Never commit bot token to git
- Keep payment screenshots backed up
- Backup `credit_dino.db` regularly

## Support

Check logs for errors:
```bash
# If running directly:
# Check terminal output

# If using systemd:
sudo journalctl -u credit-dino-bot -f
```

Common issues are usually:
1. Wrong bot token
2. Wrong admin chat ID  
3. Bot not started
4. Permission issues on folders
