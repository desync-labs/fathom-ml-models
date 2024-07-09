from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.utils.predict_price import predict_price

PAIR = "CGO-USD"

router = APIRouter()

@router.get("/get-cgo-price-1m")
async def get_xdc_price_1d(db: Session = Depends(get_db)):
    model_name = "10_cgo_1m_from_cgo_8h_multi"
    lags = 8

    price = predict_price(db, PAIR, model_name, lags)
    
    return {"price": price}

@router.get("/get-cgo-price-2m")
async def get_xdc_price_1w(db: Session = Depends(get_db)):
    model_name = "11_cgo_2m_from_cgo_8h_multi"
    lags = 8

    price = predict_price(db, PAIR, model_name, lags)
    
    return {"price": price}
