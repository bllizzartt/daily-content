#!/usr/bin/env python3
"""
Scheduler - Daily 8 AM automation
Uses schedule library or cron-like logic
Author: Chase + Cortana
"""

import os
import sys
import time
import signal
import logging
from datetime import datetime, timedelta
from pathlib import Path
from threading import Thread, Event

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/Users/cortana/.openclaw/workspace/projects/daily-content/scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DailyScheduler:
    """Scheduler for daily 8 AM digest generation"""
    
    def __init__(self, hour: int = 8, minute: int = 0):
        """
        Initialize scheduler
        
        Args:
            hour: Hour to run (default: 8 = 8 AM)
            minute: Minute to run (default: 0)
        """
        self.target_hour = hour
        self.target_minute = minute
        self.stop_event = Event()
        self.is_running = False
        
    def _calculate_next_run(self) -> datetime:
        """Calculate next scheduled run time"""
        now = datetime.now()
        
        # Create target time for today
        target = now.replace(
            hour=self.target_hour,
            minute=self.target_minute,
            second=0,
            microsecond=0
        )
        
        # If target has passed today, schedule for tomorrow
        if now >= target:
            target = target + timedelta(days=1)
        
        return target
    
    def _sleep_until_next_run(self):
        """Sleep until next scheduled run"""
        next_run = self._calculate_next_run()
        now = datetime.now()
        wait_seconds = (next_run - now).total_seconds()
        
        if wait_seconds > 0:
            logger.info(f"💤 Sleeping until {next_run.strftime('%Y-%m-%d %H:%M:%S')}")
            time.sleep(min(wait_seconds, 86400))  # Sleep max 24 hours
    
    def run_digest(self):
        """Execute the daily digest"""
        try:
            logger.info("🚀 Starting scheduled daily digest...")
            
            # Import and run digest
            from daily_digest import DailyDigest
            
            digest = DailyDigest()
            results = digest.run(manual=False)
            
            # Log summary
            logger.info(f"✅ Digest completed: {len(results.get('stories', []))} stories")
            
            if results.get('telegram_sent'):
                logger.info("📱 Telegram: Sent successfully")
            else:
                logger.warning("📱 Telegram: Not sent (not configured)")
            
        except Exception as e:
            logger.error(f"❌ Error running digest: {e}")
    
    def start(self):
        """Start the scheduler (blocking)"""
        self.is_running = True
        logger.info(f"📅 Daily Scheduler started (runs at {self.target_hour:02d}:{self.target_minute:02d} daily)")
        
        # Run immediately on start (optional)
        logger.info("💡 Tip: Run with --run-now to execute immediately")
        
        while not self.stop_event.is_set():
            self._sleep_until_next_run()
            
            if not self.stop_event.is_set():
                self.run_digest()
        
        logger.info("🛑 Scheduler stopped")
        self.is_running = False
    
    def stop(self):
        """Stop the scheduler"""
        logger.info("🛑 Stopping scheduler...")
        self.stop_event.set()
    
    def run_once(self):
        """Run digest once immediately"""
        logger.info("🚀 Running digest immediately (manual override)...")
        self.run_digest()


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Daily Content Digest Scheduler')
    parser.add_argument('--run-now', '-r', action='store_true',
                        help='Run digest immediately')
    parser.add_argument('--hour', '-H', type=int, default=8,
                        help='Hour to run (default: 8 = 8 AM)')
    parser.add_argument('--minute', '-M', type=int, default=0,
                        help='Minute to run (default: 0)')
    parser.add_argument('--daemon', '-d', action='store_true',
                        help='Run as daemon (continuous scheduler)')
    
    args = parser.parse_args()
    
    scheduler = DailyScheduler(hour=args.hour, minute=args.minute)
    
    # Handle signals gracefully
    def signal_handler(signum, frame):
        logger.info(f"Received signal {signum}")
        scheduler.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    if args.run_now:
        # Run once and exit
        scheduler.run_once()
    elif args.daemon:
        # Run as daemon
        scheduler.start()
    else:
        # Default: Run once then exit
        scheduler.run_once()


if __name__ == "__main__":
    main()
