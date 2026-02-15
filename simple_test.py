#!/usr/bin/env python3
"""Simple Daily Content Test — X & Threads Focus"""

import os
import sys
sys.path.insert(0, '/Users/cortana/.openclaw/workspace/projects/content-scraper')

from scraper import RedditScraper, Database, ContentAnalyzer
from telegram import Bot

# Config
BOT_TOKEN = "8572628843:AAFFl71Dpj3DRyAYJrCRJ66sYBGKJV3y9PA"
CHAT_ID = "8148840480"

def generate_x_post(title, score):
    """Generate X/Twitter post"""
    hooks = [
        f"This is wild: {title}",
        f"Just saw this: {title}",
        f"Tech news you missed: {title}",
    ]
    import random
    hook = random.choice(hooks)
    
    if len(hook) > 280:
        hook = hook[:277] + "..."
    
    return f"""🐦 X POST ({score}🔥)

{hook}

#tech #ai #news

💾 Source saved"""

def generate_threads_post(title, score):
    """Generate Threads post"""
    return f"""📱 THREADS POST ({score}🔥)

I just read about this and had to share:

{title}

This is exactly why I follow tech news so closely. The implications here are huge and most people aren't paying attention.

What's your take on this? Drop your thoughts below 👇

#tech #news #discussion"""

def main():
    print("📱 Generating X & Threads content...")
    
    # Get top stories from existing database
    db = Database()
    analyzer = ContentAnalyzer(db)
    top_stories = analyzer.get_top_stories(limit=3)
    
    if not top_stories:
        print("❌ No stories found. Run scraper first.")
        return
    
    # Build message
    message = "📰 *DAILY CONTENT PACK* — X & Threads\n\n"
    
    for i, story in enumerate(top_stories, 1):
        title = story['title'][:100] + "..." if len(story['title']) > 100 else story['title']
        score = story['score']
        
        message += f"*{i}. {title}* ({score}🔥)\n\n"
        message += "🐦 *X POST:*\n"
        message += f"`{generate_x_post(title, score)}`\n\n"
        message += "📱 *THREADS:*\n"
        message += f"`{generate_threads_post(title, score)}`\n\n"
        message += "---\n\n"
    
    # Send to Telegram
    try:
        bot = Bot(token=BOT_TOKEN)
        bot.send_message(
            chat_id=CHAT_ID,
            text=message,
            parse_mode='Markdown'
        )
        print(f"✅ Sent {len(top_stories)} stories to Telegram!")
    except Exception as e:
        print(f"❌ Error: {e}")
        # Print to console instead
        print("\n" + message)

if __name__ == "__main__":
    main()
