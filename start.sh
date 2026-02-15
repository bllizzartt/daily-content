#!/bin/bash
# Daily Content Digest - Startup Script
# One-liner to run or schedule the daily digest

# Set working directory
cd "$(dirname "$0")"

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

# Parse arguments
case "${1:-}" in
    run|now|-r|--run)
        echo "🚀 Running Daily Digest immediately..."
        python3 scheduler.py --run-now
        ;;
    
    schedule|daemon|-d|--daemon)
        echo "📅 Starting Daily Digest Scheduler (8 AM daily)..."
        python3 scheduler.py --daemon
        ;;
    
    test)
        echo "🧪 Testing Telegram connection..."
        python3 telegram_sender.py
        ;;
    
    scrape)
        echo "📥 Scraping Reddit only..."
        python3 -c "
import sys
sys.path.insert(0, '..')
from projects.content_scraper.scraper import RedditScraper, Database
db = Database()
reddit = RedditScraper(db)
count = reddit.scrape()
print(f'✅ Scraped {count} new items')
"
        ;;
    
    help|-h|--help)
        echo "📖 Daily Content Digest - Commands"
        echo ""
        echo "Usage: $0 [command]"
        echo ""
        echo "Commands:"
        echo "  run, now, -r, --run     Run digest immediately"
        echo "  schedule, daemon, -d    Start scheduler (runs daily at 8 AM)"
        echo "  test                    Test Telegram connection"
        echo "  scrape                  Scrape Reddit only"
        echo "  help                    Show this help"
        echo ""
        echo "Examples:"
        echo "  $0 run                  # Run now"
        echo "  $0 schedule             # Start daily scheduler"
        echo "  $0 test                 # Check Telegram setup"
        ;;
    
    *)
        echo "🚀 Running Daily Digest..."
        python3 scheduler.py --run-now
        ;;
esac
