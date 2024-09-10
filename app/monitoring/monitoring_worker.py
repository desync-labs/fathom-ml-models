import sys
import os
from datetime import datetime, UTC

from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.schedulers.blocking import BlockingScheduler

sys.path.append(os.path.abspath(os.path.join('..', '..', '..')))
from app.database import SessionLocal
from app.utils.cache_price import get_all_cached_price_records
from app.utils.data import get_latest_hourly_records_for_pairs, get_latest_daily_records_for_pairs
from app.utils.misc import is_valid_number

# Constants
environment=os.getenv('ENVIRONMENT')
CHECKING_INTERVAL_MINUTES = 10 # Running monitoring check-up every N minutes
CACHE_PRICE_INTERVAL_MINUTES = 10 # If the cache price has not been updated for this many minutes, raise slack alert
HOURLY_DATA_INTERVAL_HOURS = 2 # If latest hourly data is older than this many hours, raise slack alert
DAILY_DATA_INTERVAL_HOURS = 26 # If latest daily data is older than this many hours, raise slack alert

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

DATA_ASSET_PAIRS = [
    "XDC-USD",
    "BTC-USD",
    "ETH-USD",
    "SOL-USD",
    "CGO-USD",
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
            if not is_valid_number(price):
                slack_alert(f"Invalid price for model [{model_name}].")
                continue

            time_now = datetime.now(UTC)
            time_diff = time_now - updated_at
            time_diff_minutes = time_diff.total_seconds() / 60

            # If the difference between now and the updated_at is larger than CACHE_PRICE_INTERVAL_MINUTES, send a Slack alert
            if time_diff_minutes > CACHE_PRICE_INTERVAL_MINUTES:
                slack_alert(f"Price for model [{model_name}] has not been updated in the last {CACHE_PRICE_INTERVAL_MINUTES} minutes.")
    finally:
        session.close()

    print("Done checking cache.")

def checking_data():
    session = SessionLocal()
    
    try:
        # Checking records for hourly data
        latest_records = get_latest_hourly_records_for_pairs(session, DATA_ASSET_PAIRS)
        checking_data_impl(latest_records, "DataCGCoinsMarketChart1h", HOURLY_DATA_INTERVAL_HOURS)
        
        # Checking records for daily data
        latest_records = get_latest_daily_records_for_pairs(session, DATA_ASSET_PAIRS)
        checking_data_impl(latest_records, "DataCGCoinsMarketChart1d", DAILY_DATA_INTERVAL_HOURS)
    finally:
        session.close()
    
    print("Done checking data workers.")

def checking_data_impl(latest_records, data_table, time_interval_hours) -> None:
    for pair in DATA_ASSET_PAIRS:
        if not latest_records[pair]:
            slack_alert(f"No record in [{data_table}] table for pair [{pair}]")
            continue
        
        price = latest_records[pair]["price"]
        mcap = latest_records[pair]["mcap"]
        volume = latest_records[pair]["volume"]
        time = latest_records[pair]["time"].replace(tzinfo=UTC)

        # Check if the price is a valid number
        if not is_valid_number(price):
            slack_alert(f"Invalid price for pair [{pair}] in [{data_table}].")
            continue

        # Check if the mcap is a valid number
        if not is_valid_number(mcap):
            slack_alert(f"Invalid mcap for pair [{pair}] in [{data_table}].")
            continue

        # Check if the volume is a valid number
        if not is_valid_number(volume):
            slack_alert(f"Invalid volume for pair [{pair}] in [{data_table}].")
            continue

        time_now = datetime.now(UTC)
        time_diff = time_now - time
        time_diff_hours = time_diff.total_seconds() / 3600

        # If the difference between now and the updated_at is larger than CACHE_PRICE_INTERVAL_MINUTES, send a Slack alert
        if time_diff_hours > time_interval_hours:
            slack_alert(f"Market data for pair [{pair}] has not been updated in the last {time_interval_hours} hours in [{data_table}].")

def checking_model_training():
    pass

def slack_alert(message: str) -> None:
    print("\nSlack alert:")
    print(f"[{environment}]\t{message}")
    
    if environment != "DEV":
        pass # Slack alert

def scheduled_task() -> None:
    checking_cache()
    checking_data()

if __name__ == "__main__":
    scheduled_task()

    # Create an instance of the APPScheduler scheduler
    scheduler = BlockingScheduler()

    # Schedule the task to run every minute
    scheduler.add_job(scheduled_task, IntervalTrigger(minutes=CHECKING_INTERVAL_MINUTES))

    print("Starting monitoring scheduler...")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        pass