"""APScheduler setup for periodic news fetching."""

import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.executors.pool import ThreadPoolExecutor

from config import Config
from news_fetcher import fetch_and_store

logger = logging.getLogger(__name__)

# Global scheduler instance
_scheduler = None


def create_scheduler():
    """Create and configure the APScheduler instance."""
    global _scheduler
    
    if _scheduler is not None:
        return _scheduler
    
    # Configure scheduler with thread pool executor
    executors = {
        'default': ThreadPoolExecutor(max_workers=2)
    }
    
    job_defaults = {
        'coalesce': True,  # Combine multiple pending executions into one
        'max_instances': 1,  # Only one instance of each job at a time
        'misfire_grace_time': 300  # 5 minutes grace time for missed jobs
    }
    
    _scheduler = BackgroundScheduler(
        executors=executors,
        job_defaults=job_defaults,
        timezone='UTC'
    )
    
    logger.info("Created APScheduler instance")
    return _scheduler


def add_news_fetch_job():
    """Add the periodic news fetching job to the scheduler."""
    scheduler = create_scheduler()
    
    # Remove existing job if it exists
    try:
        scheduler.remove_job('fetch_news')
    except:
        pass  # Job doesn't exist yet
    
    # Add the job with interval from config
    interval_minutes = Config.FETCH_INTERVAL_MINUTES
    
    scheduler.add_job(
        func=scheduled_fetch_news,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id='fetch_news',
        name='Fetch and store news articles',
        replace_existing=True
    )
    
    logger.info(f"Added news fetch job with {interval_minutes} minute interval")


def scheduled_fetch_news():
    """Wrapper function for scheduled news fetching with error handling."""
    try:
        logger.info("Starting scheduled news fetch")
        result = fetch_and_store()
        logger.info(f"Scheduled fetch completed: {result}")
        
    except Exception as e:
        logger.error(f"Error in scheduled news fetch: {e}")


def start_scheduler():
    """Start the scheduler if it's not already running."""
    scheduler = create_scheduler()
    
    if not scheduler.running:
        try:
            scheduler.start()
            logger.info("Started APScheduler")
        except Exception as e:
            logger.error(f"Failed to start scheduler: {e}")
            raise
    else:
        logger.info("Scheduler is already running")


def stop_scheduler():
    """Stop the scheduler gracefully."""
    global _scheduler
    
    if _scheduler and _scheduler.running:
        try:
            _scheduler.shutdown(wait=True)
            logger.info("Stopped APScheduler")
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}")
    
    _scheduler = None


def get_scheduler_status():
    """Get the current status of the scheduler and its jobs."""
    if _scheduler is None:
        return {
            'running': False,
            'jobs': []
        }
    
    jobs = []
    for job in _scheduler.get_jobs():
        jobs.append({
            'id': job.id,
            'name': job.name,
            'next_run': job.next_run_time.isoformat() if job.next_run_time else None,
            'trigger': str(job.trigger)
        })
    
    return {
        'running': _scheduler.running,
        'jobs': jobs
    }


def trigger_immediate_fetch():
    """Trigger an immediate news fetch (outside of scheduled interval)."""
    try:
        logger.info("Triggering immediate news fetch")
        result = fetch_and_store()
        logger.info(f"Immediate fetch completed: {result}")
        return result
    except Exception as e:
        logger.error(f"Error in immediate fetch: {e}")
        raise


def initialize_scheduler():
    """Initialize the scheduler with the news fetch job."""
    try:
        # Create scheduler and add jobs
        add_news_fetch_job()
        
        # Start the scheduler
        start_scheduler()
        
        logger.info("Scheduler initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize scheduler: {e}")
        raise


if __name__ == "__main__":
    # Test the scheduler
    logging.basicConfig(level=logging.INFO)
    
    try:
        initialize_scheduler()
        
        # Print scheduler status
        status = get_scheduler_status()
        print(f"Scheduler status: {status}")
        
        # Keep the script running for testing
        import time
        print("Scheduler running... Press Ctrl+C to stop")
        
        try:
            while True:
                time.sleep(10)
        except KeyboardInterrupt:
            print("\nStopping scheduler...")
            stop_scheduler()
            
    except Exception as e:
        print(f"Error: {e}")