#!/usr/bin/env python3
"""
Social Media Generator - X (Twitter) & Threads Content
Creates platform-optimized posts for X and Threads
Author: Chase + Cortana
"""

import re
from typing import List, Dict
from datetime import datetime

class XGenerator:
    """Generate X (Twitter) content"""
    
    MAX_CHARS = 280
    
    def __init__(self):
        pass
    
    def generate_hooks(self, story: dict) -> Dict[str, str]:
        """Generate X-optimized hooks and tweets"""
        title = story.get('title', '')
        url = story.get('url', '')
        
        # Clean title
        title = re.sub(r'\[.*?\]', '', title)
        title = re.sub(r'\(.*?\)', '', title)
        title = title.strip()
        
        # Hook variations (under 280 chars)
        hooks = {
            "shocking": f"😱 {title}\n\nThis is wild. Thread 🧵",
            "question": f"🤔 Did you hear about {title}?\n\nThoughts?",
            "alert": f"⚠️ {title}\n\nYou need to read this.",
            "short": f"Breaking: {title}",
            "viral": f"🔥 {title}\n\nThis is blowing up rn"
        }
        
        return hooks
    
    def generate_thread(self, story: dict, num_tweets: int = 4) -> List[str]:
        """Generate a Twitter thread"""
        title = story.get('title', '')
        content = story.get('content', '')[:500]
        url = story.get('url', '')
        
        # Clean title
        title = re.sub(r'\[.*?\]', '', title)
        title = re.sub(r'\(.*?\)', '', title)
        title = title.strip()
        
        thread = []
        
        # Tweet 1: Hook
        thread.append(f"1/ {title}\n\nA thread 🧵👇")
        
        # Tweet 2: Context
        if content:
            snippet = content[:200].split('.')[0] if '.' in content else content[:200]
            thread.append(f"2/ Here's what happened:\n\n{snippet}...")
        
        # Tweet 3: Key detail
        thread.append(f"3/ Why this matters:\n\nPrivacy concerns are real. Your data is being traded.")
        
        # Tweet 4: CTA
        thread.append(f"4/ Full story →\n{url}\n\nRetweet if you learned something! 🔄")
        
        return thread
    
    def generate_quote_tweet(self, story: dict) -> str:
        """Generate quote tweet text"""
        title = story.get('title', '')[:200]
        return f'"{title}"\n\nMy take: This is exactly why we need stronger privacy laws.'
    
    def generate_engagement_question(self, story: dict) -> str:
        """Generate engagement question"""
        return "Drop a 🔥 if you agree, or 💭 with your thoughts!"
    
    def format_for_telegram(self, story: dict, image_path: str = None) -> str:
        """Format X content for Telegram"""
        hooks = self.generate_hooks(story)
        thread = self.generate_thread(story)
        quote = self.generate_quote_tweet(story)
        
        x_content = f"""🐦 **X (TWITTER) CONTENT**

📸 *Image attached* {f'({image_path})' if image_path else ''}

**HOOK OPTIONS:**

😱 Shocking:
"{hooks['shocking']}"

❓ Question:
"{hooks['question']}"

⚠️ Alert:
"{hooks['alert']}"

---

🧵 **THREAD** (4 tweets):
1. "{thread[0][:80]}..."
2. "{thread[1][:80]}..."
3. "{thread[2][:80]}..."
4. "{thread[3][:80]}..."

---

💬 **QUOTE TWEET:**
"{quote}"

---

❓ **ENGAGEMENT:**
"{self.generate_engagement_question(story)}"

📝 **HASHTAGS:** #TechNews #Privacy #Breaking"""
        
        return x_content


class ThreadsGenerator:
    """Generate Threads content"""
    
    MAX_CHARS = 500
    
    def __init__(self):
        pass
    
    def generate_post(self, story: dict) -> str:
        """Generate a Threads-optimized post"""
        title = story.get('title', '')
        content = story.get('content', '')[:300]
        url = story.get('url', '')
        
        # Clean title
        title = re.sub(r'\[.*?\]', '', title)
        title = re.sub(r'\(.*?\)', '', title)
        title = title.strip()
        
        # Conversational Threads post
        post = f"""I can't believe what I just read about {title}...

This is the kind of story that makes you think twice about Big Tech.

{content}

The reality is, our privacy is constantly being negotiated behind closed doors.

What's your take on this?

👇 Drop your thoughts below!

#TechNews #Privacy #DigitalRights #BigTech #BreakingNews

🔗 Read the full story: {url}"""
        
        return post
    
    def generate_alternative(self, story: dict) -> str:
        """Generate alternative Threads post"""
        title = story.get('title', '')
        
        post = f"""Hot take on {title}:

Everyone's focused on the headlines, but nobody's talking about the real implications.

Here's the thing...

When companies make decisions like this, it affects millions of users who have no idea what's happening with their data.

We deserve transparency. We deserve choice.

Agree or disagree? Let's discuss 👇

#TechPerspective #PrivacyMatters #UserRights"""
        
        return post
    
    def generate_question_post(self, story: dict) -> str:
        """Generate question-style Threads post"""
        title = story.get('title', '')
        
        post = f"""Quick poll: {title}

Did you know about this?

I've been following this story and honestly? It's concerning.

The more I learn about how tech companies handle our data, the more I realize we need to be paying attention.

Are you concerned about privacy in apps you use daily?

💭 Yes, very concerned
👍 Somewhat
🤷 I don't think about it

Answer below! 👇

#Privacy #Tech #SocialMedia #DigitalPrivacy"""
        
        return post
    
    def format_for_telegram(self, story: dict, image_path: str = None) -> str:
        """Format Threads content for Telegram"""
        main_post = self.generate_post(story)
        alt_post = self.generate_alternative(story)
        
        threads_content = f"""🧵 **THREADS CONTENT**

📸 *Image attached* {f'({image_path})' if image_path else ''}

**OPTION 1 - CONVERSATIONAL:**
{main_post[:300]}...

**OPTION 2 - HOT TAKE:**
{alt_post[:300]}...

**OPTION 3 - POLL:**
{self.generate_question_post(story)[:300]}...

📝 **HASHTAGS:** #TechNews #Privacy #Threads #Breaking"""
        
        return threads_content


class SocialMediaGenerator:
    """Combined generator for X and Threads"""
    
    def __init__(self):
        self.x_gen = XGenerator()
        self.threads_gen = ThreadsGenerator()
    
    def generate_all(self, story: dict, image_path: str = None) -> Dict:
        """Generate all social content for a story"""
        return {
            "x": self.x_gen.format_for_telegram(story, image_path),
            "threads": self.threads_gen.format_for_telegram(story, image_path),
            "x_hooks": self.x_gen.generate_hooks(story),
            "x_thread": self.x_gen.generate_thread(story),
            "threads_post": self.threads_gen.generate_post(story),
            "threads_alt": self.threads_gen.generate_alternative(story),
            "threads_poll": self.threads_gen.generate_question_post(story)
        }
    
    def format_for_telegram_digest(self, story: dict, image_path: str = None, 
                                   story_num: int = 1, score: int = 0) -> str:
        """Format complete social content for Telegram digest"""
        
        hooks = self.x_gen.generate_hooks(story)
        thread = self.x_gen.generate_thread(story)
        threads_post = self.threads_gen.generate_post(story)
        
        content = f"""📱 **POST #{story_num}** ({score:,} 🔥)
📸 *Image attached*

---

🐦 **X (TWITTER)**

**Hook:**
"{hooks['shocking']}"

**Thread:**
1️⃣ {thread[0][:60]}...
2️⃣ {thread[1][:60]}...
3️⃣ {thread[2][:60]}...
4️⃣ {thread[3][:60]}...

**Quote Tweet:**
"{self.x_gen.generate_quote_tweet(story)[:100]}..."

**CTA:** Drop a 🔥 if you agree!

---

🧵 **THREADS**

**Post:**
"{threads_post[:200]}..."

**#Hashtags:** #TechNews #Privacy #Breaking #DigitalRights

🔗 **Source:** {story.get('url', 'N/A')}

---"""
        
        return content


def main():
    """Test the generators"""
    test_story = {
        "title": "Discord just cut ties with a Palantir-linked verification firm",
        "content": "Discord has announced they're ending their partnership with a verification company that had ties to Palantir, the controversial data analytics firm. This comes after user backlash about privacy concerns.",
        "url": "https://reddit.com/r/technology/comments/example",
        "score": 43200,
        "comment_count": 1250,
        "platform": "reddit"
    }
    
    print("Testing Social Media Generator")
    print("="*50)
    
    gen = SocialMediaGenerator()
    
    # Test X generation
    print("\n🐦 X CONTENT:")
    print("-"*40)
    x_content = gen.x_gen.format_for_telegram(test_story)
    print(x_content[:500] + "...")
    
    # Test Threads generation
    print("\n🧵 THREADS CONTENT:")
    print("-"*40)
    threads_content = gen.threads_gen.format_for_telegram(test_story)
    print(threads_content[:500] + "...")
    
    # Test combined format
    print("\n📱 COMBINED FORMAT:")
    print("-"*40)
    combined = gen.format_for_telegram_digest(test_story, "test_image.jpg", 1, 43200)
    print(combined[:800] + "...")
    
    print("\n" + "="*50)
    print("✅ Test complete!")


if __name__ == "__main__":
    main()
