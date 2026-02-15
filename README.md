# Daily Content Digest System

Automated system that scrapes Reddit and generates X (Twitter) & Threads content for Telegram delivery.

## 📋 Features

- **Automated Scraping**: Fetches top viral stories from Reddit
- **Smart Selection**: Picks top 5 stories by engagement (score + comments)
- **X (Twitter) Content**: Hooks, threads, quote tweets, engagement CTAs
- **Threads Content**: Long-form posts, hot takes, poll questions
- **Image Fetching**: Downloads preview images from Reddit posts
- **Photo Attachments**: Sends images with Telegram messages
- **Telegram Delivery**: Copy-paste ready content for both platforms
- **Daily Automation**: Runs automatically at 8 AM daily

## 🚀 Quick Start

### 1. Configure Telegram

Set environment variables:
```bash
export TELEGRAM_BOT_TOKEN="your_bot_token_here"
export TELEGRAM_CHAT_ID="your_chat_id_here"
```

### 2. Run Now (Manual)

```bash
cd /Users/cortana/.openclaw/workspace/projects/daily-content
./start.sh run
```

### 3. Start Daily Scheduler

```bash
./start.sh schedule
```

## 📖 Commands

```bash
./start.sh run              # Run digest immediately
./start.sh schedule         # Start daily scheduler (8 AM)
./start.sh test             # Test Telegram connection
./start.sh help             # Show all commands
```

## 📁 Files

```
daily-content/
├── daily_digest.py          # Main orchestrator with image fetching
├── social_media_generator.py # X & Threads content generator
├── telegram_sender.py       # Telegram message & photo sender
├── scheduler.py             # Daily 8 AM automation
├── start.sh                 # One-liner startup
├── config.json              # Configuration
├── images/                  # Downloaded images (dated folders)
│   └── 2026-02-15/
├── digests/                 # Saved digest files
│   └── digest_2026-02-15.json
└── README.md                # This file
```

## 🐦 X (Twitter) Content Generated

### Hook Options
- **Shocking**: "😱 Title... This is wild. Thread 🧵"
- **Question**: "🤔 Did you hear about...? Thoughts?"
- **Alert**: "⚠️ Title... You need to read this."
- **Short**: "Breaking: Title"
- **Viral**: "🔥 Title... This is blowing up rn"

### Thread Format (4 tweets)
1. Hook + thread intro
2. Context from story
3. Key insight/analysis
4. CTA + link

### Quote Tweet
Pre-written quote tweet text for engagement

### Engagement CTA
"Drop a 🔥 if you agree, or 💭 with your thoughts!"

## 🧵 Threads Content Generated

### Option 1: Conversational
Personal take + story context + question to followers

### Option 2: Hot Take
Contrarian perspective + provocative statement + discussion prompt

### Option 3: Poll
Question format + multiple choice + engagement CTA

## 📱 Telegram Message Format

```
📰 DAILY CONTENT PACK — 2026-02-15
🐦 X (Twitter) + 🧵 Threads

📱 POST #1 (43K 🔥)
📸 *Image attached*

📌 Discord just cut ties with a Palantir-linked verification firm
🔗 [Read more](reddit.com/r/...)

🐦 X HOOK:
"😱 Discord just cut ties with a Palantir-linked verification firm..."

🧵 THREADS POST:
"I can't believe what I just read about Discord..."

#️⃣ #TechNews #Privacy #Breaking #DigitalRights
🔗 Source: reddit.com/r/...
```

## 📊 Example Output

```
DAILY DIGEST SUMMARY
====================
Status: completed
Stories processed: 5
Images downloaded: 3
Telegram: ✅ Sent (4 messages with photos)
Duration: 45.23s
```

## ⚙️ Configuration

Edit `config.json`:

```json
{
  "reddit": {
    "subreddits": ["technology", "artificial", "MachineLearning", ...],
    "posts_per_subreddit": 25
  },
  "digest": {
    "stories_per_daily": 5,
    "output_dir": "digests"
  },
  "scheduling": {
    "hour": 8,
    "minute": 0
  }
}
```

## 🔒 Environment Variables

| Variable | Description |
|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | Telegram bot API token |
| `TELEGRAM_CHAT_ID` | Telegram chat ID to send to |

## 🔧 How It Works

1. **8 AM Daily** (or manual run)
2. Scrapes Reddit for trending tech stories
3. Fetches preview images for each story
4. Downloads images to `images/{date}/`
5. Ranks by engagement (score + comments)
6. Picks top 5 viral stories
7. Generates X content:
   - 5 hook variations (under 280 chars)
   - 4-tweet thread
   - Quote tweet text
   - Engagement CTA
8. Generates Threads content:
   - Conversational post
   - Hot take alternative
   - Poll question format
9. Sends formatted Telegram message with photo
10. Saves digest to file

## 📝 Manual Override

```bash
python3 scheduler.py --run-now
```

## ✅ Testing

```bash
# Test social media generator
python3 social_media_generator.py

# Test Telegram setup
./start.sh test
```

## 🤝 Author

Built for Chase by Cortana
