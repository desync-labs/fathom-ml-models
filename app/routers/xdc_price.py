from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import DataCGCoinsMarketChart1h
from app.utils.load_file import load_model_mlflow, load_scaler_mlflow
import pandas as pd

router = APIRouter()

@router.get("/get-xdc-price")
async def get_xdc_price(db: Session = Depends(get_db)):
    model_name = "02_xdc_1h_from_xdc_12h_multi"
    # Load the data from db
    records = db.query(DataCGCoinsMarketChart1h)\
                .filter(DataCGCoinsMarketChart1h.pair == "XDC-USD")\
                .order_by(DataCGCoinsMarketChart1h.time.desc())\
                .limit(8)\
                .all()
    
    # Convert records to a DataFrame
    df = pd.DataFrame([{
        'Time': record.time,
        'Price': record.price,
        '24h_Volume': record.volume
    } for record in records])
    
    df = df.set_index('Time').sort_index()

    # create lagged features
    lagged_data = {}
    for i in range(1, len(df) + 1):
        lagged_data[f'Price_lag_{i}'] = df.iloc[-i]['Price']
        lagged_data[f'24h_Volume_lag_{i}'] = df.iloc[-i]['24h_Volume']
    lagged_df = pd.DataFrame([lagged_data])
    
    # Load the scaler
    scaler = load_scaler_mlflow(model_name)
    
    # Scale the data
    df_scaled = scaler.transform(lagged_df)
     
    # Load the model
    model = load_model_mlflow(model_name)

    if not model:
        return {"error": "Something went wrong, cannot load model."}
    
    # Make the prediction
    price = model.predict(df_scaled)
    price = float(price[0])
    
    return {"price": price}
