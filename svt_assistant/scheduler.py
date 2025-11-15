"""Scheduler for daily news processing."""

import logging
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

from .config import config
from .main import process_daily_news

logger = logging.getLogger(__name__)


def run_scheduler():
    """Run the scheduler to process news daily at configured time."""
    scheduler = BlockingScheduler(timezone=pytz.timezone(config.TIMEZONE))
    
    trigger = CronTrigger(
        hour=config.DAILY_SEND_HOUR,
        minute=config.DAILY_SEND_MINUTE,
        timezone=pytz.timezone(config.TIMEZONE)
    )
    
    scheduler.add_job(
        process_daily_news,
        trigger=trigger,
        id="daily_news",
        name="Process daily SVT news",
        replace_existing=True
    )
    
    logger.info(
        f"Scheduler started. Will run daily at {config.DAILY_SEND_HOUR:02d}:{config.DAILY_SEND_MINUTE:02d} "
        f"({config.TIMEZONE})"
    )
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped")


