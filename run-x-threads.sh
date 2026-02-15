#!/bin/bash
# Daily Content Digest - X & Threads Focus
# Run this to get daily content pack

cd /Users/cortana/.openclaw/workspace/projects/daily-content

# Create venv if needed
if [ ! -d venv ]; then
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q requests beautifulsoup4 python-telegram-bot 2>/dev/null

# Set Telegram config
export TELEGRAM_BOT_TOKEN="8572628843:AAFFl71Dpj3DRyAYJrCRJ66sYBGKJV3y9PA"
export TELEGRAM_CHAT_ID="8148840480"

# Run digest
echo "📱 Generating X & Threads content pack..."
python3 daily_digest.py

echo "✅ Done! Check your Telegram."
