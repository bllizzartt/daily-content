#!/usr/bin/env python3
"""
Script Generator - AI Script Writer for Talking Head Videos
Uses simple templates + story data to generate scripts
Author: Chase + Cortana
"""

import re
from typing import List, Dict
from datetime import datetime

class ScriptGenerator:
    """Generate talking head scripts from story data"""
    
    # Script templates for different tones
    TEMPLATES = {
        "casual": {
            "opening": [
                "Hey everyone! So, here's something interesting happening in tech right now.",
                "What's up, guys! Got some news you might want to hear about.",
                "Alright, let's talk about this. You've probably seen this trending, but here's the deal.",
            ],
            "hook": [
                "Here's the thing nobody's talking about.",
                "This is kind of a big deal, honestly.",
                "And honestly? I think this affects more people than you might think.",
            ],
            "body": [
                "So here's what happened: {title}. Pretty wild, right?",
                "Basically, we're looking at {title}. Let me break this down for you.",
                "The situation is this: {title}. And there are some interesting implications.",
            ],
            "closing": [
                "What do you think about this? Drop a comment below!",
                "Let me know your thoughts in the comments. Catch you in the next one!",
                "That's my take on this one. What are your thoughts? Let me know below!",
            ]
        },
        "critical": {
            "opening": [
                "Okay, so there's something happening in tech that I need to talk about.",
                "We need to have a serious conversation about this.",
                "This is one of those stories that deserves a closer look.",
            ],
            "hook": [
                "And here's why this matters to you.",
                "But there's more to this story than meets the eye.",
                "This is where it gets interesting, and maybe a bit concerning.",
            ],
            "body": [
                "Here's the situation: {title}. Now, let's think about this critically.",
                "{title}. That's the headline, but let's dig deeper into what this actually means.",
                "We have {title}. The question is: should we be concerned?",
            ],
            "closing": [
                "This is exactly the kind of thing we need to stay informed about.",
                "Stay skeptical, stay curious. That's how we navigate this stuff.",
                "What do you think? Is this a problem, or am I overthinking it?",
            ]
        },
        "excited": {
            "opening": [
                "Oh my goodness, you guys! This is HUGE!",
                "I am SO excited to share this with you!",
                "This is literally breaking right now, and I had to tell you about it!",
            ],
            "hook": [
                "This is going to change everything!",
                "And you know what? This is exactly what we've been waiting for.",
                "This is the kind of news that makes me love following tech!",
            ],
            "body": [
                "{title}! This is absolutely mind-blowing stuff!",
                "Get this: {title}. This is genuinely exciting!",
                "So here's the deal with {title}. Let me explain why this matters so much!",
            ],
            "closing": [
                "This is why I love covering tech! Never a dull moment!",
                "What a time to be alive, right? Let me know what you think!",
                "This is incredible! Make sure you subscribe for more updates like this!",
            ]
        }
    }
    
    def __init__(self):
        self.words_per_minute = 150  # Average speaking rate
        self.buffer_factor = 1.2  # Account for pauses and emphasis
    
    def generate_scripts(self, story: dict, num_scripts: int = 3) -> List[str]:
        """Generate scripts for a story"""
        if num_scripts == 1:
            return [self._generate_script(story, "casual")]
        elif num_scripts == 2:
            return [
                self._generate_script(story, "casual"),
                self._generate_script(story, "critical")
            ]
        else:
            return [
                self._generate_script(story, "casual"),
                self._generate_script(story, "critical"),
                self._generate_script(story, "excited")
            ]
    
    def _generate_script(self, story: dict, tone: str) -> str:
        """Generate a single script with specified tone"""
        template = self.TEMPLATES.get(tone, self.TEMPLATES["casual"])
        title = story.get('title', '')
        
        # Clean title
        title = re.sub(r'\[.*?\]', '', title)  # Remove [tags]
        title = re.sub(r'\(.*?\)', '', title)  # Remove (notes)
        title = title.strip()
        
        # Build script from template parts
        parts = []
        
        # Opening (random choice)
        import random
        parts.append(random.choice(template["opening"]))
        
        # Hook
        parts.append(random.choice(template["hook"]))
        
        # Body with title
        body = random.choice(template["body"]).format(title=title)
        parts.append(body)
        
        # Add some context if available
        content = story.get('content', '').strip()
        if content and len(content) > 50:
            # Extract key sentence
            sentences = content.split('.')
            if sentences:
                context = sentences[0].strip()[:200]
                if context:
                    parts.append(f"Just to give you some context: {context}")
        
        # Closing
        parts.append(random.choice(template["closing"]))
        
        # Join parts
        script = ' '.join(parts)
        
        return script
    
    def estimate_video_length(self, script: str) -> int:
        """Estimate video length in seconds based on word count"""
        words = len(script.split())
        
        # Words per minute with natural pauses
        adjusted_wpm = self.words_per_minute / self.buffer_factor
        
        minutes = words / adjusted_wpm
        seconds = int(minutes * 60)
        
        # Round to nearest 5 seconds
        seconds = max(15, seconds)  # Minimum 15 seconds
        seconds = round(seconds / 5) * 5  # Round to nearest 5
        
        return seconds
    
    def generate_script_with_ai(self, story: dict, tone: str = "casual") -> str:
        """
        Generate script using AI API (placeholder for future integration)
        For now, uses templates. Can be extended with:
        - Kimi API
        - Haiku API  
        - OpenAI API
        - Anthropic API
        """
        # Placeholder for AI integration
        # When ready, implement API call here
        
        # For now, use template-based generation
        return self._generate_script(story, tone)
    
    def generate_all_variations(self, story: dict) -> Dict[str, str]:
        """Generate all 3 script variations"""
        return {
            "casual": self._generate_script(story, "casual"),
            "critical": self._generate_script(story, "critical"),
            "excited": self._generate_script(story, "excited")
        }
    
    def format_script_for_telegram(self, story: dict, tone: str) -> str:
        """Format script for Telegram (shorter, emoji-enhanced)"""
        script = self._generate_script(story, tone)
        
        # Shorten for Telegram
        max_length = 500
        if len(script) > max_length:
            script = script[:max_length] + "..."
        
        # Add Telegram formatting
        tone_emoji = {
            "casual": "😊",
            "critical": "🤔",
            "excited": "🤩"
        }
        
        emoji = tone_emoji.get(tone, "🎯")
        formatted = f"{emoji} **{tone.upper()}**\n\n{script}"
        
        return formatted


def main():
    """Test script generator"""
    test_story = {
        "title": "Discord's new privacy policy raises concerns about data sharing with partners",
        "content": "Discord has updated its privacy policy to include more comprehensive data sharing with third-party partners. The changes have sparked debate among users concerned about privacy implications.",
        "url": "https://reddit.com/r/technology/comments/example",
        "score": 43200,
        "comment_count": 1250,
        "platform": "reddit",
        "subreddit": "technology"
    }
    
    generator = ScriptGenerator()
    
    print("Testing Script Generator")
    print("="*50)
    
    scripts = generator.generate_scripts(test_story, num_scripts=3)
    
    tones = ["CASUAL", "CRITICAL", "EXCITED"]
    
    for tone, script in zip(tones, scripts):
        length = generator.estimate_video_length(script)
        print(f"\n{tone} Script ({length}s):")
        print(f"  {script[:150]}...")
    
    print("\n" + "="*50)
    print("Testing complete!")


if __name__ == "__main__":
    main()
