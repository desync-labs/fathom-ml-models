from sqlalchemy import Column, Integer, String, Float, DateTime
from .database import Base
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
