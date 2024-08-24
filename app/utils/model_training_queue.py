from app.models import ModelTrainingQueue, ModelTrainingStatus
from datetime import datetime, UTC
from sqlalchemy import delete, asc, update
from app.database import SessionLocal

PATIENCE_INTERVAL_MINUTES = 5

HOURLY_DATA_DEPENDENT_MODELS = [
    "06_xdc_1m_from_xdc_8h_multi",
    "07_xdc_2m_from_xdc_8h_multi",
    "08_xdc_3m_from_xdc_8h_multi",
    "10_cgo_1m_from_cgo_8h_multi",
    "11_cgo_2m_from_cgo_8h_multi",
]

DAILY_DATA_DEPENDENT_MODELS = [
    "09_xdc_6m_from_xdc_7d_multi",
    "12_cgo_3m_from_cgo_7d_multi",
    "13_cgo_6m_from_cgo_7d_multi",
]

XDC_DEPENDENT_MODELS = [
    "06_xdc_1m_from_xdc_8h_multi",
    "07_xdc_2m_from_xdc_8h_multi",
    "08_xdc_3m_from_xdc_8h_multi",
    "09_xdc_6m_from_xdc_7d_multi",
]

CGO_DEPENDENT_MODELS = [
    "10_cgo_1m_from_cgo_8h_multi",
    "11_cgo_2m_from_cgo_8h_multi",
    "12_cgo_3m_from_cgo_7d_multi",
    "13_cgo_6m_from_cgo_7d_multi",
]

def add_hourly_data_dependent_models(db, data_worker):
    add_dependent_models(db, data_worker, HOURLY_DATA_DEPENDENT_MODELS)

def add_daily_data_dependent_models(db, data_worker):
    add_dependent_models(db, data_worker, DAILY_DATA_DEPENDENT_MODELS)

# Adding models to the training queue unless there are already there and are PENDING
def add_dependent_models(db, data_worker, dependent_models):
    # Get the list of models from the database that are currently pending (querying just the model names)
    pending_models = db.query(ModelTrainingQueue.model_name).filter_by(status=ModelTrainingStatus.PENDING).all()
    pending_model_names = [model.model_name for model in pending_models]  # Extract model names from the result
    
    # Iterate over the dependent models
    for model_name in dependent_models:
        if model_name not in pending_model_names:
            curr_datetime = datetime.now(UTC)
            # If the model is not in the list of pending models, add it to the database
            new_model_entry = ModelTrainingQueue(
                model_name=model_name,
                data_worker=data_worker,
                status=ModelTrainingStatus.PENDING,
                updated_at=curr_datetime,
                added_at=curr_datetime
            )
            db.add(new_model_entry)

    # Commit the transaction to save the changes
    db.commit()

def reset_training_status_to_pending(asset: str):
    # Determine the dependent models based on the asset
    dependent_models = XDC_DEPENDENT_MODELS if asset == "XDC" else CGO_DEPENDENT_MODELS
    
    session = SessionLocal()

    # Iterate through dependent_models and update the status from TRAINING to PENDING if it matches
    for model_name in dependent_models:
        session.execute(
            update(ModelTrainingQueue)
            .where(ModelTrainingQueue.model_name == model_name)
            .where(ModelTrainingQueue.status == ModelTrainingStatus.TRAINING)
            .values(
                status=ModelTrainingStatus.PENDING,
                updated_at=datetime.now(UTC)
            )
        )
    
    # Commit the transaction to apply changes
    session.commit()