#!/usr/bin/env python3
"""Daily X & Threads Content — With Image Sourcing (Fixed)"""

import os
import sys
sys.path.insert(0, '/Users/cortana/.openclaw/workspace/projects/content-scraper')

from scraper import Database, ContentAnalyzer
import requests
import html

# Telegram config
TOKEN = "8572628843:AAFFl71Dpj3DRyAYJrCRJ66sYBGKJV3y9PA"
CHAT_ID = "8148840480"

def clean_text(text):
    """Clean text for Telegram Markdown"""
    # Escape special Markdown characters
    text = text.replace('_', '\\_').replace('*', '\\*').replace('[', '\\[').replace(']', '\\]')
    return text

def get_reddit_thumbnail(story):
    """Fetch thumbnail image from Reddit post"""
    try:
        url = story.get('url', '')
        if 'reddit.com/r/' in url and '/comments/' in url:
            parts = url.split('/')
            if len(parts) >= 7:
                post_id = parts[6]
                json_url = f"https://www.reddit.com/comments/{post_id}.json"
                headers = {'User-Agent': 'Mozilla/5.0 (ContentBot/1.0)'}
                r = requests.get(json_url, headers=headers, timeout=5)
                if r.status_code == 200:
                    data = r.json()
                    if data and len(data) > 0 and 'data' in data[0]:
                        children = data[0]['data'].get('children', [])
                        if children:
                            post_data = children[0]['data']
                            thumbnail = post_data.get('thumbnail')
                            if thumbnail and thumbnail not in ['self', 'default', 'nsfw', '']:
                                # Decode HTML entities
                                return html.unescape(thumbnail)
                            preview = post_data.get('preview', {})
                            if preview and 'images' in preview:
                                images = preview['images']
                                if images:
                                    source = images[0].get('source', {})
                                    if source and 'url' in source:
                                        return html.unescape(source['url'])
        return None
    except Exception as e:
        print(f"Could not fetch image: {e}")
        return None

def send_telegram_photo(image_url, caption):
    """Send photo with caption"""
    url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"
    payload = {
        "chat_id": CHAT_ID,
        "photo": image_url,
        "caption": caption[:1024],
        "parse_mode": "Markdown"
    }
    try:
        r = requests.post(url, json=payload, timeout=10)
        return r.json().get('ok', False)
    except Exception as e:
        print(f"Photo error: {e}")
        return False

def send_telegram_message(text):
    """Send text message"""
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
        print(f"Message error: {e}")
        return False

def generate_x_post(title, url, score):
    """Generate human-sounding X post"""
    import random
    
    hooks = [
        f"Okay this is actually wild",
        f"Just saw this and had to share",
        f"Tech Twitter is going to lose it over this",
        f"Can't believe I'm reading this rn",
        f"Hot take: this matters more than people think",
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
    
    post = f"{hook}\n\n{title}\n\n{closer}\n\n{url}"
    
    if len(post) > 280:
        post = f"{hook}\n\n{title[:200]}...\n\n{url}"
    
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
    
    post = f"{random.choice(openings)}\n\n{title}\n\n{random.choice(reactions)}\n\n{random.choice(questions)}\n\n{url}\n\n#tech #ai #news #future"
    
    return post

def main():
    # Get stories
    db = Database()
    analyzer = ContentAnalyzer(db)
    top_stories = analyzer.get_top_stories(limit=3)
    
    if not top_stories:
        print("❌ No stories found")
        return
    
    # Get main story
    main_story = top_stories[0]
    main_title = main_story['title'][:100] + "..." if len(main_story['title']) > 100 else main_story['title']
    main_url = main_story.get('url', 'https://reddit.com')
    main_score = main_story['score']
    
    print(f"📸 Fetching image...")
    image_url = get_reddit_thumbnail(main_story)
    
    if image_url:
        print(f"✅ Found image!")
    else:
        print("⚠️ No image found")
    
    # Build messages (without Markdown code blocks to avoid parsing issues)
    header = f"📰 MORNING CONTENT PACK ☕️\n\n🔥 TODAY'S TOP STORY ({main_score:,}🔥)\n{main_title}"
    
    x_section = f"\n\n🐦 X POST:\n{generate_x_post(main_title, main_url, main_score)}"
    
    threads_section = f"\n\n📱 THREADS:\n{generate_threads_post(main_title, main_url, main_score)}"
    
    footer = f"\n\n🔗 Source: {main_url}\n\n---\n\n📌 More stories coming 👇"
    
    # Try sending with image first
    if image_url:
        caption = header + x_section + "\n\n(See Threads version below)" + footer
        if send_telegram_photo(image_url, caption):
            print("✅ Main story with image sent!")
        else:
            # Fallback to text
            send_telegram_message(header + x_section + threads_section + footer)
    else:
        send_telegram_message(header + x_section + threads_section + footer)
    
    # Send additional stories
    for i, story in enumerate(top_stories[1:], 2):
        title = story['title'][:90] + "..." if len(story['title']) > 90 else story['title']
        url = story.get('url', 'https://reddit.com')
        score = story['score']
        
        follow_up = f"{i}. {title} ({score:,}🔥)\n\n🐦 X Post:\n{generate_x_post(title, url, score)}\n\n🔗 {url}"
        send_telegram_message(follow_up)
    
    print(f"✅ Done! {len(top_stories)} stories delivered")

if __name__ == "__main__":
    main()
