from app.models import ModelTrainingQueue
from datetime import datetime, UTC

PATIENCE_INTERVAL_MINUTES = 5

HOURLY_DATA_DEPENDENT_MODELS = [
    {"model": "06_xdc_1m_from_xdc_8h_multi", "priority": 1},
    {"model": "07_xdc_2m_from_xdc_8h_multi", "priority": 3},
    {"model": "08_xdc_3m_from_xdc_8h_multi", "priority": 5},
    {"model": "10_cgo_1m_from_cgo_8h_multi", "priority": 2},
    {"model": "11_cgo_2m_from_cgo_8h_multi", "priority": 4},
]

DAILY_DATA_DEPENDENT_MODELS = [
    {"model": "09_xdc_6m_from_xdc_7d_multi", "priority": 1},
    {"model": "12_cgo_3m_from_cgo_7d_multi", "priority": 2},
    {"model": "13_cgo_6m_from_cgo_7d_multi", "priority": 4},
]

def add_hourly_data_dependent_models(db, data_worker):
    add_dependent_models(db, data_worker, HOURLY_DATA_DEPENDENT_MODELS)

def add_daily_data_dependent_models(db, data_worker):
    add_dependent_models(db, data_worker, DAILY_DATA_DEPENDENT_MODELS)

def add_dependent_models(db, data_worker, dependent_models):
    for model in dependent_models:
        new_entry = ModelTrainingQueue(
            model_name=model["model"],
            priority=model["priority"],
            added_at=datetime.now(UTC),
            data_worker=data_worker
        )
        db.add(new_entry)
    db.commit()