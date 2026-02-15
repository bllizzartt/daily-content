#!/usr/bin/env python3
"""
Telegram Sender - Send formatted messages to Telegram
Author: Chase + Cortana
"""

import os
import json
import logging
from typing import Dict, Optional
from datetime import datetime

import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TelegramSender:
    """Send formatted messages to Telegram"""
    
    def __init__(self, bot_token: str = None, chat_id: str = None):
        """
        Initialize Telegram sender
        
        Args:
            bot_token: Telegram bot token (or TELEGRAM_BOT_TOKEN env var)
            chat_id: Telegram chat ID (or TELEGRAM_CHAT_ID env var)
        """
        self.bot_token = bot_token or os.environ.get("TELEGRAM_BOT_TOKEN", "")
        self.chat_id = chat_id or os.environ.get("TELEGRAM_CHAT_ID", "")
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
    
    def send_message(self, text: str, parse_mode: str = "Markdown") -> Dict:
        """
        Send a text message to Telegram
        
        Args:
            text: Message text (supports markdown)
            parse_mode: "Markdown" or "HTML"
        
        Returns:
            Dict with success status and message details
        """
        if not self.bot_token or not self.chat_id:
            logger.error("Telegram credentials not configured")
            return {"success": False, "error": "Missing credentials"}
        
        url = f"{self.base_url}/sendMessage"
        
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": False
        }
        
        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get("ok"):
                logger.info(f"✅ Message sent successfully")
                return {
                    "success": True,
                    "message_id": result["result"]["message_id"],
                    "chat_id": self.chat_id
                }
            else:
                logger.error(f"❌ Telegram API error: {result}")
                return {"success": False, "error": result.get("description", "Unknown error")}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Network error: {e}")
            return {"success": False, "error": str(e)}
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON error: {e}")
            return {"success": False, "error": str(e)}
    
    def send_photo(self, photo_url: str, caption: str = None, parse_mode: str = "Markdown") -> Dict:
        """Send a photo with optional caption"""
        if not self.bot_token or not self.chat_id:
            return {"success": False, "error": "Missing credentials"}
        
        url = f"{self.base_url}/sendPhoto"
        
        payload = {
            "chat_id": self.chat_id,
            "photo": photo_url,
            "caption": caption,
            "parse_mode": parse_mode
        }
        
        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            return {"success": True, "message_id": result["result"]["message_id"]}
            
        except Exception as e:
            logger.error(f"❌ Error sending photo: {e}")
            return {"success": False, "error": str(e)}
    
    def send_digest(self, digest_message: str, stories: list = None) -> Dict:
        """
        Send the daily digest message with optional images
        
        Args:
            digest_message: Pre-formatted digest message
            stories: List of story dicts with image_path
        
        Returns:
            Dict with success status and message details
        """
        # If we have stories with images, send them separately
        if stories:
            # Send each story with its image
            results = []
            for story in stories:
                if story.get('has_image') and story.get('image_path'):
                    # Send photo with caption
                    result = self._send_story_with_photo(story)
                    results.append(result)
                else:
                    # Just send the story text
                    story_text = self._format_story_message(story)
                    result = self.send_message(story_text)
                    results.append(result)
            
            success = any(r.get("success") for r in results)
            return {
                "success": success,
                "stories_sent": len(results),
                "message_ids": [r.get("message_id") for r in results if r.get("message_id")]
            }
        
        # No images, send as single message
        return self.send_message(digest_message)
    
    def _send_story_with_photo(self, story: dict) -> Dict:
        """Send a single story with its image attached"""
        try:
            image_path = story.get('image_path')
            if not image_path or not os.path.exists(image_path):
                return {"success": False, "error": "Image file not found"}
            
            # Format caption for the photo
            caption = self._format_story_caption(story)
            
            url = f"{self.base_url}/sendPhoto"
            
            payload = {
                "chat_id": self.chat_id,
                "photo": open(image_path, 'rb'),
                "caption": caption,
                "parse_mode": "Markdown"
            }
            
            response = requests.post(url, files={"photo": payload.pop("photo")}, 
                                   data=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get("ok"):
                return {
                    "success": True,
                    "message_id": result["result"]["message_id"]
                }
            else:
                return {"success": False, "error": result.get("description")}
                
        except Exception as e:
            logger.error(f"Error sending photo: {e}")
            return {"success": False, "error": str(e)}
    
    def _format_story_caption(self, story: dict) -> str:
        """Format caption for a story photo with X & Threads content"""
        caption = f"""📱 **POST #{story['number']}** ({story['score']:,} 🔥)

📌 **{story['title']}**
🔗 [Read full story]({story['url']})

🐦 **X Hook:** {story['x_hooks']['shocking'][:100]}...

🧵 **Threads:** {story['threads_post'][:100]}...

#️⃣ **#{' #'.join(story['hashtags'][:4])}**"""
        
        return caption
    
    def _format_story_message(self, story: dict) -> str:
        """Format text message for a story without image"""
        message = f"""📱 **POST #{story['number']}** ({story['score']:,} 🔥)
📷 *No image available*

📌 **{story['title']}**
🔗 [Read more]({story['url']})

🐦 **X HOOK:**
{story['x_hooks']['shocking']}

🧵 **THREADS POST:**
{story['threads_post'][:200]}...

#️⃣ **#{' #'.join(story['hashtags'][:4])}**"""
        
        return message
    
    def _split_message(self, text: str, max_length: int = 4000) -> list:
        """Split message into chunks for Telegram"""
        chunks = []
        
        while len(text) > max_length:
            # Find last newline before max_length
            split_idx = text.rfind('\n', 0, max_length)
            if split_idx == -1:
                split_idx = text.rfind(' ', 0, max_length)
            
            if split_idx == -1:
                split_idx = max_length
            
            chunks.append(text[:split_idx])
            text = text[split_idx:].strip()
        
        if text:
            chunks.append(text)
        
        return chunks
    
    def send_daily_summary(self, stats: dict) -> Dict:
        """Send a simple summary of today's digest"""
        date = datetime.now().strftime("%Y-%m-%d")
        
        message = f"""📊 **Daily Digest Summary — {date}**

✅ Status: {stats.get('status', 'Unknown')}
📰 Stories: {len(stats.get('stories', []))}
⏱️ Duration: {stats.get('duration_seconds', 'N/A')}s

🏆 Top Story:
{stats['stories'][0]['title'] if stats.get('stories') else 'None'}

🔗 View full digest in channel"""
        
        return self.send_message(message)
    
    def test_connection(self) -> Dict:
        """Test bot connection"""
        url = f"{self.base_url}/getMe"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get("ok"):
                bot_info = result["result"]
                logger.info(f"✅ Bot connected: @{bot_info['username']}")
                return {
                    "success": True,
                    "bot_username": bot_info['username'],
                    "bot_name": bot_info['first_name']
                }
            else:
                return {"success": False, "error": result.get("description")}
                
        except Exception as e:
            logger.error(f"❌ Connection test failed: {e}")
            return {"success": False, "error": str(e)}


def main():
    """Test Telegram sender"""
    sender = TelegramSender()
    
    print("Testing Telegram Sender")
    print("="*50)
    
    # Test connection
    print("\n1. Testing connection...")
    test = sender.test_connection()
    print(f"   Result: {test}")
    
    if test.get("success"):
        # Send test message
        print("\n2. Sending test message...")
        test_msg = "🧪 **Test Message**\n\nThis is a test from Daily Content Digest System.\n\n✅ If you see this, Telegram is working!"
        result = sender.send_message(test_msg)
        print(f"   Result: {result}")
    else:
        print("   Skipping message test (not connected)")
    
    print("\n" + "="*50)
    print("Test complete!")


if __name__ == "__main__":
    main()
