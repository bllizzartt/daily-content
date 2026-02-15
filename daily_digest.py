#!/usr/bin/env python3
"""
Daily Content Digest - Main Orchestrator
Scrapes Reddit, generates scripts, sends to Telegram with images
Author: Chase + Cortana
"""

import os
import sys
import json
import logging
import requests
from datetime import datetime
from pathlib import Path
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import scraper module directly
import importlib.util
scraper_spec = importlib.util.spec_from_file_location(
    "scraper", 
    str(Path(__file__).parent.parent / "content-scraper" / "scraper.py")
)
scraper_module = importlib.util.module_from_spec(scraper_spec)
scraper_spec.loader.exec_module(scraper_module)

RedditScraper = scraper_module.RedditScraper
Database = scraper_module.Database
ContentAnalyzer = scraper_module.ContentAnalyzer

# Import our modules
from social_media_generator import SocialMediaGenerator
from telegram_sender import TelegramSender

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ImageFetcher:
    """Fetch and store images from Reddit posts"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def fetch_thumbnail(self, story: dict) -> Optional[str]:
        """
        Fetch thumbnail from Reddit post
        
        Returns: local file path or None
        """
        try:
            # Try to get thumbnail from story data
            thumbnail = story.get('thumbnail', '')
            
            # Check for preview images
            preview = story.get('preview', {})
            if preview:
                images = preview.get('images', [])
                if images:
                    image_url = images[0].get('source', {}).get('url', '')
                    if image_url:
                        return self._download_image(image_url, story.get('id', 'unknown'))
            
            # Check thumbnail field (reddit URLs like 'nsfw', 'image', etc.)
            if thumbnail and thumbnail.startswith('http'):
                return self._download_image(thumbnail, story.get('id', 'unknown'))
            
            # Check for media metadata
            media = story.get('media', {})
            if media:
                oembed = media.get('oembed', {})
                if oembed:
                    image_url = oembed.get('thumbnail_url', '')
                    if image_url:
                        return self._download_image(image_url, story.get('id', 'unknown'))
            
            return None
            
        except Exception as e:
            logger.warning(f"Error fetching image for {story.get('id', 'unknown')}: {e}")
            return None
    
    def _download_image(self, url: str, story_id: str) -> Optional[str]:
        """Download image to local storage"""
        try:
            # Skip non-image URLs
            image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
            if not any(url.lower().endswith(ext) for ext in image_extensions):
                # Try to get actual image from preview
                if 'preview.reddit.com' in url:
                    url = url.replace('&amp;', '&')
            
            # Generate filename
            safe_id = story_id.replace('reddit_', '')[:10]
            filename = f"{safe_id}_{datetime.now().strftime('%H%M%S')}.jpg"
            filepath = self.output_dir / filename
            
            # Download
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            logger.info(f"📸 Downloaded image: {filename}")
            return str(filepath)
            
        except Exception as e:
            logger.warning(f"Failed to download image: {e}")
            return None

class DailyDigest:
    """Main orchestrator for daily content digest"""
    
    def __init__(self, config_file: str = None):
        self.config = self._load_config(config_file)
        self.db = Database()
        self.social_gen = SocialMediaGenerator()
        self.telegram = TelegramSender()
        
        # Image storage directory
        date_str = datetime.now().strftime("%Y-%m-%d")
        self.image_dir = Path(__file__).parent / "images" / date_str
        self.image_fetcher = ImageFetcher(self.image_dir)
        
    def _load_config(self, config_file: str = None) -> dict:
        """Load configuration"""
        if config_file is None:
            config_file = Path(__file__).parent / "config.json"
        
        default_config = {
            "reddit": {
                "subreddits": [
                    'technology', 'artificial', 'MachineLearning',
                    'singularity', 'futurology', 'startups'
                ],
                "posts_per_subreddit": 25
            },
            "telegram": {
                "bot_token": os.environ.get("TELEGRAM_BOT_TOKEN", ""),
                "chat_id": os.environ.get("TELEGRAM_CHAT_ID", "")
            },
            "digest": {
                "stories_per_daily": 5,
                "scripts_per_story": 3,
                "output_dir": Path(__file__).parent / "digests"
            }
        }
        
        if config_file and Path(config_file).exists():
            with open(config_file) as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def run(self, manual: bool = False) -> dict:
        """Execute the full daily digest pipeline"""
        start_time = datetime.now()
        results = {
            "status": "started",
            "started_at": start_time.isoformat(),
            "stories": [],
            "errors": []
        }
        
        try:
            logger.info("🚀 Starting Daily Content Digest...")
            
            # Step 1: Scrape Reddit
            logger.info("📥 Step 1: Scraping Reddit...")
            reddit = RedditScraper(self.db)
            new_items = reddit.scrape()
            logger.info(f"   Scraped {new_items} new items from Reddit")
            
            # Step 2: Get top stories
            logger.info("🏆 Step 2: Selecting top stories...")
            analyzer = ContentAnalyzer(self.db)
            top_stories = analyzer.get_top_stories(limit=self.config["digest"]["stories_per_daily"])
            logger.info(f"   Selected top {len(top_stories)} stories")
            
            # Step 3: Generate social content for each story
            logger.info("📱 Step 3: Generating X & Threads content...")
            for i, story in enumerate(top_stories, 1):
                try:
                    logger.info(f"   Processing story {i}: {story['title'][:50]}...")
                    
                    # Fetch image
                    image_path = self.image_fetcher.fetch_thumbnail(story)
                    
                    # Generate social content (X + Threads)
                    social_content = self.social_gen.generate_all(story, image_path)
                    
                    # Get hashtags
                    hashtags = self._extract_hashtags(story)
                    
                    story_data = {
                        "number": i,
                        "title": story['title'],
                        "url": story['url'],
                        "score": story['score'],
                        "comment_count": story['comment_count'],
                        "subreddit": story.get('subreddit', ''),
                        "x_hooks": social_content["x_hooks"],
                        "x_thread": social_content["x_thread"],
                        "threads_post": social_content["threads_post"],
                        "threads_alt": social_content["threads_alt"],
                        "threads_poll": social_content["threads_poll"],
                        "hashtags": hashtags,
                        "image_path": image_path,
                        "has_image": image_path is not None
                    }
                    
                    results["stories"].append(story_data)
                    
                    # Mark as processed
                    self.db.mark_processed(story['id'])
                    
                except Exception as e:
                    error_msg = f"Error processing story {i}: {str(e)}"
                    logger.error(error_msg)
                    results["errors"].append(error_msg)
            
            # Step 5: Save to file
            logger.info("💾 Step 5: Saving digest to file...")
            digest_file = self._save_digest(results)
            results["digest_file"] = str(digest_file)
            
            # Step 6: Send to Telegram
            if self.config["telegram"]["bot_token"] and self.config["telegram"]["chat_id"]:
                logger.info("📱 Step 6: Sending to Telegram...")
                message = self._format_telegram_message(results)
                send_result = self.telegram.send_digest(message, results["stories"])
                results["telegram_sent"] = send_result.get("success", False)
                results["telegram_message_id"] = send_result.get("message_id")
            else:
                logger.warning("   Telegram credentials not configured, skipping")
                results["telegram_sent"] = False
            
            # Complete
            end_time = datetime.now()
            results["status"] = "completed"
            results["completed_at"] = end_time.isoformat()
            results["duration_seconds"] = (end_time - start_time).total_seconds()
            
            logger.info(f"✅ Daily Digest complete! Duration: {results['duration_seconds']:.2f}s")
            
            return results
            
        except Exception as e:
            results["status"] = "failed"
            results["error"] = str(e)
            logger.error(f"❌ Daily Digest failed: {e}")
            return results
    
    def _extract_hashtags(self, story: dict) -> list:
        """Extract relevant hashtags from story"""
        hashtags = []
        
        title = story.get('title', '').lower()
        content = story.get('content', '').lower()
        
        # Tech keywords mapping to hashtags
        keyword_map = {
            'ai': ['#ai', '#artificialintelligence'],
            'gpt': ['#gpt', '#openai', '#llm'],
            'claude': ['#claude', '#anthropic'],
            'gemini': ['#gemini', '#google'],
            'machine learning': ['#machinelearning', '#ml'],
            'startup': ['#startup', '#entrepreneur'],
            'saas': ['#saas', '#software'],
            'crypto': ['#crypto', '#web3'],
            'automation': ['#automation', '#aitools'],
            'privacy': ['#privacy', '#datasecurity'],
            'discord': ['#discord', '#tech'],
            'palantir': ['#palantir', '#corporate']
        }
        
        for keyword, tags in keyword_map.items():
            if keyword in title or keyword in content:
                hashtags.extend(tags)
        
        # Add platform hashtag
        platform = story.get('platform', '').lower()
        if platform == 'reddit':
            hashtags.append('#reddit')
        
        # Remove duplicates
        hashtags = list(dict.fromkeys(hashtags))[:8]
        
        return hashtags
    
    def _format_telegram_message(self, results: dict) -> str:
        """Format results as Telegram-ready message with X & Threads content"""
        date = datetime.now().strftime("%Y-%m-%d")
        
        message = f"📰 **DAILY CONTENT PACK — {date}**\n\n"
        message += "🐦 **X (Twitter)** + 🧵 **Threads**\n\n"
        
        for story in results["stories"]:
            # Story header with engagement
            message += f"📱 **POST #{story['number']}** ({story['score']:,} 🔥)\n"
            
            # Image indicator
            if story.get('has_image'):
                message += "📸 *Image attached*\n"
            else:
                message += "📷 *No image available*\n"
            
            message += f"📌 **{story['title']}**\n"
            message += f"🔗 [Read more]({story['url']})\n\n"
            
            # X Content
            message += "🐦 **X (TWITTER)**\n"
            message += f"Hook: \"{story['x_hooks']['shocking'][:100]}...\"\n"
            message += f"Thread: 4 tweets ready\n"
            message += f"CTA: Drop a 🔥 if you agree!\n\n"
            
            # Threads Content
            message += "🧵 **THREADS**\n"
            message += f"\"{story['threads_post'][:150]}...\"\n\n"
            
            # Hashtags
            message += f"️⃣ **#{' #'.join(story['hashtags'][:6])}**\n"
            
            # Source
            message += f"🔗 Source: {story['url']}\n"
            
            # Separator between stories
            if story['number'] < len(results["stories"]):
                message += "\n---\n\n"
        
        return message
    
    def _save_digest(self, results: dict) -> Path:
        """Save digest to file"""
        output_dir = Path(self.config["digest"]["output_dir"])
        output_dir.mkdir(parents=True, exist_ok=True)
        
        date = datetime.now().strftime("%Y-%m-%d")
        digest_file = output_dir / f"digest_{date}.json"
        
        with open(digest_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        logger.info(f"   Saved to {digest_file}")
        return digest_file


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Daily Content Digest System')
    parser.add_argument('--manual', '-m', action='store_true',
                        help='Run manually instead of scheduled')
    parser.add_argument('--config', '-c', type=str,
                        help='Path to config file')
    
    args = parser.parse_args()
    
    digest = DailyDigest(config_file=args.config)
    results = digest.run(manual=args.manual)
    
    # Print summary
    print("\n" + "="*50)
    print("DAILY DIGEST SUMMARY")
    print("="*50)
    print(f"Status: {results['status']}")
    print(f"Stories processed: {len(results['stories'])}")
    print(f"Duration: {results.get('duration_seconds', 'N/A'):.2f}s")
    
    if results.get('telegram_sent'):
        print(f"Telegram: ✅ Sent (ID: {results.get('telegram_message_id')})")
    else:
        print("Telegram: ⏭️ Skipped")
    
    if results.get('digest_file'):
        print(f"Saved: {results['digest_file']}")
    
    if results.get('errors'):
        print(f"Errors: {len(results['errors'])}")
        for error in results['errors']:
            print(f"  - {error}")
    
    return results


if __name__ == "__main__":
    main()
