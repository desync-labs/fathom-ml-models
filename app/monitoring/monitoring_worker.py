import sys
import os
import math
from datetime import datetime, UTC

from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.schedulers.blocking import BlockingScheduler

sys.path.append(os.path.abspath(os.path.join('..', '..', '..')))
from app.database import SessionLocal
from app.utils.cache_price import get_all_cached_price_records

# Constants
environment=os.getenv('ENVIRONMENT')
CHECKING_INTERVAL_MINUTES = 10 # Running monitoring check-up every N minutes
CACHE_PRICE_INTERVAL_MINUTES = 10 # If the cache price has not been updated for this many minutes, alert will be raised

MODELS = [
    {"model": "06_xdc_1m_from_xdc_8h_multi", "data_type": "hourly"},
    {"model": "07_xdc_2m_from_xdc_8h_multi", "data_type": "hourly"},
    {"model": "08_xdc_3m_from_xdc_8h_multi", "data_type": "hourly"},
    {"model": "09_xdc_6m_from_xdc_7d_multi", "data_type": "daily"},
    {"model": "10_cgo_1m_from_cgo_8h_multi", "data_type": "hourly"},
    {"model": "11_cgo_2m_from_cgo_8h_multi", "data_type": "hourly"},
    {"model": "12_cgo_3m_from_cgo_7d_multi", "data_type": "daily"},
    {"model": "13_cgo_6m_from_cgo_7d_multi", "data_type": "daily"},
]

def checking_cache() -> None:
    session = SessionLocal()
    
    try:
        # get cached prices from DB
        price_records = get_all_cached_price_records(session)

        # Iterate through the array of models
        for model in MODELS:
            model_name = model['model']
            
            if not price_records[model_name]:
                slack_alert(f"No record in cache_price table for model [{model_name}]")
                continue
            
            price = price_records[model_name]["price"]
            updated_at = price_records[model_name]["updated_at"].replace(tzinfo=UTC)
            
            # Check if the price is not a number (NaN or None)
            if not isinstance(price, (int, float)) or math.isnan(price):
                slack_alert(f"Invalid price for model [{model_name}]. Price is not a valid number.")
                continue

            time_now = datetime.now(UTC)
            time_diff = time_now - updated_at
            time_diff_minutes = time_diff.total_seconds() / 60

            # If the difference between now and the updated_at is larger than CACHE_PRICE_INTERVAL_MINUTES, send a Slack alert
            if time_diff_minutes > CACHE_PRICE_INTERVAL_MINUTES:
                slack_alert(f"Price for model [{model_name}] has not been updated in the last {CACHE_PRICE_INTERVAL_MINUTES} minutes.")
    finally:
        session.close()

def checking_data():
    pass

def checking_model_training():
    pass

def slack_alert(message: str) -> None:
    print("\nSlack alert:")
    print(f"[{environment}]\t{message}")
    pass

def scheduled_task() -> None:
    checking_cache()

if __name__ == "__main__":
    scheduled_task()

    # Create an instance of the APPScheduler scheduler
    scheduler = BlockingScheduler()

    # Schedule the task to run every minute
    scheduler.add_job(scheduled_task, IntervalTrigger(minutes=CHECKING_INTERVAL_MINUTES))

    print("Starting price caching scheduler...")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        pass