from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime

class DataCGCoinsMarketChart1h(Base):
    __tablename__ = 'data_cg_coins_market_chart_1h'

    id = Column(Integer, primary_key=True, index=True)
    pair = Column(String, nullable=False)
    time = Column(DateTime, nullable=False)
    price = Column(Float, nullable=False)
    mcap = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)

class Logs(Base):
    __tablename__ = 'logs'

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, nullable=False, default=datetime.utcnow)
    type = Column(String, nullable=False)
    emitter = Column(String, nullable=False)
    message = Column(String, nullable=False)

class DataWorkers(Base):
    __tablename__ = 'data_workers'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    active = Column(Boolean, nullable=False)
    last_ran_at = Column(DateTime, nullable=True, default=None)
    interval = Column(String, nullable=True)
    metadata_json = Column(JSON, nullable=True)

class Models(Base):
    __tablename__ = 'models'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    model_type = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    retrain_interval = Column(String, nullable=False)
    metadata_json = Column(JSON, nullable=True)

    # Relationship to ModelTrainings
    trainings = relationship("ModelTrainings", back_populates="model")

class ModelTrainings(Base):
    __tablename__ = 'model_trainings'

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey('models.id'), nullable=False)
    started_at = Column(DateTime, nullable=False)
    finished_at = Column(DateTime, nullable=False)
    hyper_params = Column(JSON, nullable=True)
    data_source = Column(JSON, nullable=False)
    eval_mse = Column(Float, nullable=True)
    eval_mae = Column(Float, nullable=True)
    eval_rmse = Column(Float, nullable=True)
    eval_mape = Column(Float, nullable=True)
    eval_rsq = Column(Float, nullable=True)

    # Relationship back to Models
    model = relationship("Models", back_populates="trainings")