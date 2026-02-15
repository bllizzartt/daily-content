# 📱 Daily Content Bot

Automated X (Twitter) and Threads content generation. Delivers daily at 7:30 AM.

## 🎯 What You Get Every Morning

- 🔥 **3 viral tech stories** from Reddit
- 🐦 **X posts** — Copy-paste ready (280 chars)
- 📱 **Threads posts** — Conversational style
- 🖼️ **Images** — From Reddit posts
- 🔗 **Source links** — For reference

## ⏰ Schedule

| Time | Action |
|------|--------|
| **7:00 AM** | Scrape Reddit for fresh stories |
| **7:30 AM** | Generate & send content to Telegram |

## 🚀 Usage

**Automatic:** Check Telegram at 7:30 AM daily

**Manual:**
```bash
cd daily-content
python3 send_daily.py
```

## 📱 Telegram Format

```
📰 MORNING CONTENT PACK ☕️

🔥 TODAY'S TOP STORY (2,773🔥)
Asking both ChatGPT and Claude...

🐦 X POST:
Okay this is actually wild
Asking both ChatGPT and Claude...
The implications here are huge
https://reddit.com/r/...

📱 THREADS:
I just read something that stopped me mid-scroll
...

🔗 Source: [link]

---

📌 More stories below 👇
```

## 🛠️ Setup

```bash
# Install
pip3 install requests

# Run once
python3 send_daily.py

# Or set up cron (already done!)
30 7 * * * python3 send_daily.py
```

## 📊 Data Sources

- **Reddit:** 12 tech subreddits
- **Scoring:** Engagement + recency + relevance
- **Images:** Reddit post thumbnails

## 🎨 Tone

- **Human-sounding** — Not robotic
- **Conversational** — Like a friend sharing
- **Engaging** — Questions, hooks, energy

## 📝 Customization

Edit `send_daily.py` to adjust:
- Number of stories (default: 3)
- Tone/style
- Hashtags
- Image handling

## 🎯 Next Steps

1. Monitor engagement for 1 week
2. Adjust tone based on what works
3. Add more subreddits if needed
4. Consider auto-posting (with approval)

## 📈 Stats

- **Daily cost:** ~$0.01 (Haiku model)
- **Time saved:** 1-2 hours/day
- **Content quality:** Human-reviewed, copy-paste ready

---
Wake up to fresh content every morning ⚡
