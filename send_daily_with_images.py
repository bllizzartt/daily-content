#!/usr/bin/env python3
"""Daily X & Threads Content — With Image Sourcing"""

import os
import sys
sys.path.insert(0, '/Users/cortana/.openclaw/workspace/projects/content-scraper')

from scraper import Database, ContentAnalyzer
import requests
import json

# Telegram config
TOKEN = "8572628843:AAFFl71Dpj3DRyAYJrCRJ66sYBGKJV3y9PA"
CHAT_ID = "8148840480"

def get_reddit_thumbnail(story):
    """Fetch thumbnail image from Reddit post"""
    try:
        # Extract post ID from URL if possible
        url = story.get('url', '')
        if 'reddit.com/r/' in url and '/comments/' in url:
            # Extract post ID from URL
            parts = url.split('/')
            if len(parts) >= 7:
                post_id = parts[6]
                # Fetch Reddit JSON
                json_url = f"https://www.reddit.com/comments/{post_id}.json"
                headers = {'User-Agent': 'Mozilla/5.0 (ContentBot/1.0)'}
                r = requests.get(json_url, headers=headers, timeout=5)
                if r.status_code == 200:
                    data = r.json()
                    if data and len(data) > 0 and 'data' in data[0]:
                        children = data[0]['data'].get('children', [])
                        if children:
                            post_data = children[0]['data']
                            # Try to get thumbnail
                            thumbnail = post_data.get('thumbnail')
                            if thumbnail and thumbnail not in ['self', 'default', 'nsfw', '']:
                                return thumbnail
                            # Try preview images
                            preview = post_data.get('preview', {})
                            if preview and 'images' in preview:
                                images = preview['images']
                                if images:
                                    source = images[0].get('source', {})
                                    if source and 'url' in source:
                                        return source['url']
        # Fallback: try to construct thumbnail from subreddit
        subreddit = story.get('subreddit', 'technology')
        return f"https://www.redditstatic.com/icon.png"  # Default Reddit icon
    except Exception as e:
        print(f"Could not fetch image: {e}")
        return None

def send_telegram_message(text, image_url=None):
    """Send message via Telegram HTTP API"""
    if image_url:
        # Send photo with caption
        url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"
        payload = {
            "chat_id": CHAT_ID,
            "photo": image_url,
            "caption": text[:1024],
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
        result = r.json()
        if not result.get('ok'):
            print(f"Telegram error: {result}")
            return False
        return True
    except Exception as e:
        print(f"❌ Telegram error: {e}")
        return False

def generate_x_post(title, url, score):
    """Generate human-sounding X post"""
    import random
    
    hooks = [
        f"Okay this is actually wild 👀\n\n{title}",
        f"Just saw this and had to share:\n\n{title}",
        f"Tech Twitter is going to lose it over this:\n\n{title}",
        f"Can't believe I'm reading this rn:\n\n{title}",
        f"Hot take: this matters more than people think\n\n{title}",
    ]
    
    closers = [
        "Thoughts?",
        "What's your take?",
        "This changes everything imo",
        "Wild times we live in",
        "The implications here are huge",
    ]
    
    hook = random.choice(hooks)
    closer = random.choice(closers)
    
    post = f"{hook}\n\n{closer}\n\n{url}"
    
    if len(post) > 280:
        post = f"{hook[:200]}...\n\n{url}"
    
    return post

def generate_threads_post(title, url, score):
    """Generate conversational Threads post"""
    import random
    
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
    
    post = f"""{random.choice(openings)}

{title}

{random.choice(reactions)}

{random.choice(questions)}

🔗 {url}

#tech #ai #news #future"""
    
    return post

def main():
    # Get stories
    db = Database()
    analyzer = ContentAnalyzer(db)
    top_stories = analyzer.get_top_stories(limit=3)
    
    if not top_stories:
        print("❌ No stories found")
        return
    
    # Get main story with image
    main_story = top_stories[0]
    main_title = main_story['title'][:120] + "..." if len(main_story['title']) > 120 else main_story['title']
    main_url = main_story.get('url', 'https://reddit.com')
    main_score = main_story['score']
    
    print(f"📸 Fetching image for: {main_title[:50]}...")
    image_url = get_reddit_thumbnail(main_story)
    
    if image_url:
        print(f"✅ Found image: {image_url[:80]}...")
    else:
        print("⚠️ No image found, sending text only")
    
    # Build message
    message = f"""📰 *MORNING CONTENT PACK* ☕️

🔥 *TODAY'S TOP STORY* ({main_score:,}🔥)
*{main_title}*

🐦 *X POST:*
```
{generate_x_post(main_title, main_url, main_score)}
```

📱 *THREADS:*
```
{generate_threads_post(main_title, main_url, main_score)}
```

🔗 *Source:* {main_url}

---

📌 *More stories in next message* 👇"""
    
    # Send with image
    if image_url:
        success = send_telegram_message(message, image_url)
        if not success:
            print("Image failed, sending text only...")
            send_telegram_message(message)
    else:
        send_telegram_message(message)
    
    # Send additional stories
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
    
    print(f"✅ Delivered {len(top_stories)} stories" + (" with image!" if image_url else "!"))

if __name__ == "__main__":
    main()
