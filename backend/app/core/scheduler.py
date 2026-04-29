"""Scheduler for daily crawling using APScheduler."""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import logging
from app.config import get_settings

logger = logging.getLogger(__name__)


class CrawlScheduler:
    def __init__(self):
        self.settings = get_settings()
        self.scheduler = AsyncIOScheduler()
        self._is_configured = False

    def configure(self):
        if self._is_configured:
            return
        self.scheduler.add_job(
            self._run_daily_crawl,
            CronTrigger(hour=self.settings.crawl_schedule_hour, minute=0),
            id="daily_aot_crawl",
            name="Daily AOT Website Crawl",
            replace_existing=True
        )
        self._is_configured = True
        logger.info(f"Scheduled daily crawl at hour {self.settings.crawl_schedule_hour}")

    async def _run_daily_crawl(self):
        logger.info("Starting scheduled AOT crawl...")
        try:
            from app.services.crawler_service import get_crawler
            crawler = get_crawler()
            results = await crawler.crawl_website()
            logger.info(f"Crawl completed: {results['pages_crawled']} pages")
        except Exception as e:
            logger.error(f"Error during scheduled crawl: {e}")

    def start(self):
        self.configure()
        self.scheduler.start()
        logger.info("Scheduler started")

    def stop(self):
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")

    def get_next_run_time(self):
        job = self.scheduler.get_job("daily_aot_crawl")
        if job:
            return job.next_run_time
        return None


_scheduler: CrawlScheduler = None


def get_scheduler() -> CrawlScheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = CrawlScheduler()
    return _scheduler
