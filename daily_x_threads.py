#!/usr/bin/env python3
"""Simple Daily Content Test — Fixed"""

import os
import sys
sys.path.insert(0, '/Users/cortana/.openclaw/workspace/projects/content-scraper')

from scraper import Database, ContentAnalyzer

# Get stories
db = Database()
analyzer = ContentAnalyzer(db)
top_stories = analyzer.get_top_stories(limit=3)

print("📰 DAILY CONTENT PACK — X & Threads\n")

for i, story in enumerate(top_stories, 1):
    title = story['title'][:100] + "..." if len(story['title']) > 100 else story['title']
    score = story['score']
    
    print(f"{i}. {title} ({score}🔥)\n")
    
    # X Post (short)
    x_post = f"This is wild: {title} #tech #ai"
    if len(x_post) > 280:
        x_post = x_post[:277] + "..."
    
    print(f"🐦 X: {x_post}\n")
    
    # Threads (longer)
    threads = f"Just read about: {title}\n\nThis is why I follow tech. Huge implications. What's your take? 👇 #tech #news"
    print(f"📱 Threads: {threads}\n")
    print("---\n")

print("✅ Copy-paste these to X and Threads!")
