import pandas as pd
from sklearn.preprocessing import StandardScaler

from app.database import SessionLocal
from app.models import DataCGCoinsMarketChart1h, DataCGCoinsMarketChart1d

def load_hourly_data_from_db(model_name, pair):
    return load_data_from_db(model_name, pair, DataCGCoinsMarketChart1h)

def load_daily_data_from_db(model_name, pair):
    return load_data_from_db(model_name, pair, DataCGCoinsMarketChart1d)

def load_data_from_db(model_name, pair, db_table):
    session = SessionLocal()
    try:
        data = session.query(db_table)\
            .filter(db_table.pair == pair)\
            .order_by(db_table.time.desc())\
            .all()
        
        print(f"{model_name}: Data loaded.")
        
        df = pd.DataFrame([{
            'Time': record.time,
            'Pair': record.pair,
            'Price': record.price,
            '24h_Volume': record.volume
        } for record in data])
        
        df.set_index('Time', inplace=True)
        df.sort_index(ascending=True, inplace=True)
        print(f"{model_name}: Total records values: {len(df)}")

        # Dropping Pair column
        return df.drop(columns='Pair')
    finally:
        session.close()

def scale(X):
    # Initialize the StandardScaler
    scaler = StandardScaler()

    # Fit the scaler on the data
    X_scaled = scaler.fit_transform(X)

    return scaler, X_scaled

def parse_time(seconds):
    minutes, seconds = divmod(seconds, 60)
    minutes = int(minutes)
    seconds = round(seconds)

    if minutes == 0:
        return f"{seconds}s"
    else:
        return f"{int(minutes)}m {seconds}s"