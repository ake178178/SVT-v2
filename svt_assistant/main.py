"""Main entry point and orchestration logic."""

import logging
import sys
from datetime import datetime
from pathlib import Path

from .config import config
from .svt_client import SVTClient
from .subtitles_parser import SubtitleParser
from .summarizer import Summarizer
from .wechat_client import WeChatClient
from .state_store import StateStore

# Configure logging
config.ensure_directories()  # Ensure data directories exist before logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(config.DATA_ROOT / "app.log")
    ]
)

logger = logging.getLogger(__name__)


def process_daily_news() -> bool:
    """
    Main function to process daily news.
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Ensure directories exist
        config.ensure_directories()
        
        # Check if already processed today
        today = datetime.now().strftime("%Y-%m-%d")
        state_store = StateStore()
        
        if state_store.is_processed(today):
            logger.info(f"Already processed news for {today}, skipping")
            return True
        
        logger.info(f"Starting daily news processing for {today}")
        
        # Step 1: Get latest episode and download subtitles
        svt_client = SVTClient()
        result = svt_client.get_latest_episode_subtitles()
        
        if not result:
            logger.warning("Could not get subtitles, skipping today")
            # Optionally send a fallback message
            wechat_client = WeChatClient()
            wechat_client._send_message(f"【瑞典语新闻学习 – {today}】\n\n今天无法获取新闻字幕，请稍后重试。")
            return False
        
        episode_url, subtitle_path = result
        logger.info(f"Downloaded subtitles from: {episode_url}")
        
        # Step 2: Parse subtitles
        parser = SubtitleParser()
        subtitle_data = parser.parse(subtitle_path)
        swedish_text = subtitle_data.get("text", "")
        
        if not swedish_text:
            logger.error("No text extracted from subtitles")
            return False
        
        logger.info(f"Extracted {len(swedish_text)} characters from subtitles")
        
        # Step 3: Summarize with OpenAI
        summarizer = Summarizer()
        summary = summarizer.summarize(swedish_text, episode_url, today)
        
        # Save summary
        summary_path = summarizer.save_summary(summary)
        logger.info(f"Summary saved to: {summary_path}")
        
        # Step 4: Send to WeChat
        wechat_client = WeChatClient()
        success = wechat_client.send_summary(summary)
        
        if success:
            # Mark as processed
            state_store.mark_processed(today)
            logger.info("Daily news processing completed successfully")
            return True
        else:
            logger.error("Failed to send to WeChat, but summary was saved")
            return False
            
    except Exception as e:
        logger.error(f"Error processing daily news: {e}", exc_info=True)
        return False


def main():
    """CLI entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="SVT Swedish News Study Assistant")
    parser.add_argument(
        "command",
        choices=["run-once", "scheduler"],
        help="Command to run: 'run-once' for single execution, 'scheduler' for continuous scheduling"
    )
    
    args = parser.parse_args()
    
    # Validate configuration
    try:
        config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    
    if args.command == "run-once":
        logger.info("Running once...")
        success = process_daily_news()
        sys.exit(0 if success else 1)
    elif args.command == "scheduler":
        from .scheduler import run_scheduler
        run_scheduler()


if __name__ == "__main__":
    main()

