# Daily Content Digest - Quick Reference

## ⚡ One-Liner Commands

```bash
cd /Users/cortana/.openclaw/workspace/projects/daily-content

# Run immediately
./start.sh run

# Start daily scheduler (8 AM)
./start.sh schedule

# Test Telegram setup
./start.sh test

# Help
./start.sh help
```

## 🔧 Setup Checklist

- [ ] Set Telegram credentials
- [ ] Test Telegram connection
- [ ] Run manual digest
- [ ] Schedule daily run

## 🔐 Telegram Setup

1. Get bot token from @BotFather on Telegram
2. Get chat ID from @userinfobot or group
3. Set environment variables:
```bash
export TELEGRAM_BOT_TOKEN="123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
export TELEGRAM_CHAT_ID="-1001234567890"
```

Or add to `config.json`:
```json
{
  "telegram": {
    "bot_token": "your_token",
    "chat_id": "your_chat_id"
  }
}
```

## 📊 Daily Workflow

```
8:00 AM → Scheduler wakes up
     ↓
Scrapes Reddit (7 target subreddits)
     ↓
Ranks by engagement (score + comments)
     ↓
Selects top 5 viral stories
     ↓
Generates 3 script variations each
     ↓
Sends formatted Telegram message
     ↓
Saves digest to digests/{date}.json
```

## 🎯 Story Selection Criteria

- Reddit score: 0-40 points
- Comment count: 0-20 points
- Recency: 0-20 points
- Tech relevance: 0-20 points

Total viral score: 0-100

## 📝 Script Tones

1. **CASUAL** - Friendly, conversational, relatable
2. **CRITICAL** - Analytical, questioning, skeptical
3. **EXCITED** - Enthusiastic, hype, positive

## 📁 Output Files

```
digests/
├── digest_2026-02-15.json
├── digest_2026-02-16.json
└── ...
```

Each JSON contains:
- Stories with scripts
- Timestamps
- Telegram message IDs
- Error logs

## 🚨 Troubleshooting

**Bot not sending messages?**
```bash
./start.sh test
```

**No stories found?**
```bash
./start.sh scrape
```

**Scheduler not running?**
Check logs:
```bash
cat scheduler.log
```

**Python import errors?**
Ensure you're in the correct directory:
```bash
cd /Users/cortana/.openclaw/workspace/projects/daily-content
```

## 📈 Example Output

```
DAILY DIGEST SUMMARY
====================
Status: completed
Stories processed: 5
Duration: 45.23s
Telegram: ✅ Sent
Errors: 0
```

## 🔄 Manual Override

Run digest anytime:
```bash
python3 scheduler.py --run-now
```

Change time:
```bash
python3 scheduler.py --run-now --hour=9 --minute=30
```

## 📞 Files Summary

| File | Purpose |
|------|---------|
| `daily_digest.py` | Main orchestrator |
| `script_generator.py` | Generates talking head scripts |
| `telegram_sender.py` | Sends to Telegram |
| `scheduler.py` | 8 AM automation |
| `start.sh` | CLI commands |
| `config.json` | Settings |

## ✅ Quick Test

```bash
cd /Users/cortana/.openclaw/workspace/projects/daily-content
python3 script_generator.py  # Test script gen
./start.sh test              # Test Telegram
```

## 🎉 Ready!

System is fully installed and ready to use.
