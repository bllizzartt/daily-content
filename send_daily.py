#!/usr/bin/env python3
"""Daily X & Threads Content — Human Style with Links & Images"""

import os
import sys
sys.path.insert(0, '/Users/cortana/.openclaw/workspace/projects/content-scraper')

from scraper import Database, ContentAnalyzer
import requests

# Telegram config
TOKEN = "8572628843:AAFFl71Dpj3DRyAYJrCRJ66sYBGKJV3y9PA"
CHAT_ID = "8148840480"

def send_telegram_message(text, image_url=None):
    """Send message via Telegram HTTP API"""
    if image_url:
        # Send photo with caption
        url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"
        payload = {
            "chat_id": CHAT_ID,
            "photo": image_url,
            "caption": text[:1024],  # Telegram caption limit
            "parse_mode": "Markdown"
        }
    else:
        # Send text only
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        payload = {
            "chat_id": CHAT_ID,
            "text": text,
            "parse_mode": "Markdown"
        }
    
    try:
        r = requests.post(url, json=payload, timeout=10)
        return r.json().get('ok', False)
    except Exception as e:
        print(f"❌ Telegram error: {e}")
        return False

def generate_x_post(title, url, score):
    """Generate human-sounding X post"""
    
    # Human hooks (varied, conversational)
    hooks = [
        f"Okay this is actually wild 👀\n\n{title}",
        f"Just saw this and had to share:\n\n{title}",
        f"Tech Twitter is going to lose it over this:\n\n{title}",
        f"Can't believe I'm reading this rn:\n\n{title}",
        f"Hot take: this matters more than people think\n\n{title}",
    ]
    
    import random
    hook = random.choice(hooks)
    
    # Add engagement/question
    closers = [
        "Thoughts?",
        "What's your take?",
        "This changes everything imo",
        "Wild times we live in",
        "The implications here are huge",
    ]
    closer = random.choice(closers)
    
    # Build full post
    post = f"{hook}\n\n{closer}\n\n{url}"
    
    # Keep under 280 chars
    if len(post) > 280:
        post = f"{hook[:200]}...\n\n{url}"
    
    return post

def generate_threads_post(title, url, score):
    """Generate conversational Threads post"""
    
    openings = [
        "I just read something that actually stopped me mid-scroll",
        "This tech story has me thinking",
        "Okay I need to talk about this",
        "Saw this and immediately had to process it",
    ]
    
    reactions = [
        "Like... the implications here are actually huge and I don't think enough people are paying attention",
        "We're watching the future unfold in real time and most people don't even realize it",
        "This is one of those moments where you can see the trajectory of everything shifting",
        "The more I think about this, the more it changes how I see the whole landscape",
    ]
    
    questions = [
        "What do you all think? Am I overreacting or is this as big as it feels?",
        "How are you processing this? I feel like we need to be talking about it more",
        "Is everyone else seeing what I'm seeing here or am I reading too much into it?",
        "Genuinely curious how this lands for everyone else",
    ]
    
    import random
    
    post = f"""{random.choice(openings)}

{title}

{random.choice(reactions)}

{random.choice(questions)}

🔗 {url}

#tech #ai #news #future"""
    
    return post

def get_story_image(story):
    """Try to get image URL from story"""
    # Reddit posts often have thumbnail previews
    url = story.get('url', '')
    
    # If it's a Reddit post, we can try to construct preview URL
    if 'reddit.com' in url:
        # Reddit posts don't have easy image URLs without scraping
        return None
    
    return None  # For now, no image extraction

def main():
    # Get stories
    db = Database()
    analyzer = ContentAnalyzer(db)
    top_stories = analyzer.get_top_stories(limit=3)
    
    if not top_stories:
        print("❌ No stories found")
        return
    
    # Build message for main story (with image if available)
    main_story = top_stories[0]
    main_title = main_story['title'][:120] + "..." if len(main_story['title']) > 120 else main_story['title']
    main_url = main_story.get('url', 'https://reddit.com')
    main_score = main_story['score']
    
    # Check for thumbnail/image
    image_url = get_story_image(main_story)
    
    message = f"""📰 *DAILY CONTENT PACK* — {os.popen('date +%B %d').read().strip()}

🔥 *MAIN STORY* ({main_score:,}🔥)
*{main_title}*

🐦 *X POST:*
```
{generate_x_post(main_title, main_url, main_score)}
```

📱 *THREADS:*
```
{generate_threads_post(main_title, main_url, main_score)}
```

🔗 *Link:* {main_url}

---

📌 *More stories below 👇*"""
    
    # Send main story (with image if we have one)
    if image_url:
        send_telegram_message(message, image_url)
    else:
        send_telegram_message(message)
    
    # Send additional stories (text only, compact)
    for i, story in enumerate(top_stories[1:], 2):
        title = story['title'][:100] + "..." if len(story['title']) > 100 else story['title']
        url = story.get('url', 'https://reddit.com')
        score = story['score']
        
        x_post = generate_x_post(title, url, score)
        
        follow_up = f"""*{i}. {title}* ({score:,}🔥)

🐦 *Quick X Post:*
```
{x_post}
```

🔗 {url}"""
        
        send_telegram_message(follow_up)
    
    print(f"✅ Delivered {len(top_stories)} stories to Telegram!")

if __name__ == "__main__":
    main()
