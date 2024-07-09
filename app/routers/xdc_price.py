from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.utils.predict_price import predict_price

PAIR = "XDC-USD"

router = APIRouter()

@router.get("/get-xdc-price-1m")
async def get_xdc_price_1d(db: Session = Depends(get_db)):
    model_name = "06_xdc_1m_from_xdc_8h_multi"
    lags = 8

    price = predict_price(db, PAIR, model_name, lags)
    
    return {"price": price}

@router.get("/get-xdc-price-2m")
async def get_xdc_price_1w(db: Session = Depends(get_db)):
    model_name = "07_xdc_2m_from_xdc_8h_multi"
    lags = 8

    price = predict_price(db, PAIR, model_name, lags)
    
    return {"price": price}

@router.get("/get-xdc-price-3m")
async def get_xdc_price_2w(db: Session = Depends(get_db)):
    model_name = "08_xdc_3m_from_xdc_8h_multi"
    lags = 8

    price = predict_price(db, PAIR, model_name, lags)
    
    return {"price": price}
