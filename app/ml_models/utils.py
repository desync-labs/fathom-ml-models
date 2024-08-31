import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error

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

def retraining_whole_model(fresh_model, X, y):
    # Scale data
    scaler, X_scaled = scale(X)

    # Train model on the whole scaled dataset
    model = fresh_model.fit(X_scaled, y)

    return scaler, model

def parse_time(seconds):
    minutes, seconds = divmod(seconds, 60)
    minutes = int(minutes)
    seconds = round(seconds)

    if minutes == 0:
        return f"{seconds}s"
    else:
        return f"{int(minutes)}m {seconds}s"
    
# Predicting and Evaluating the model
def model_eval(model_name, model, X_test_scaled, y_test):
    # Predicting
    y_pred = model.predict(X_test_scaled)

    # Calculating performance metrics
    mse = mean_squared_error(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    mape = np.mean(np.abs((y_test - y_pred) / y_test)) * 100  # MAPE as a percentage
    r2 = model.score(X_test_scaled, y_test)

    # Print results
    print(f"{model_name}: MSE - {mse:.8f}; MAE - {mae:.8f}; RMSE - {rmse:.8f}; MAPE - {mape:.2f}%; R2 - {r2 * 100:.2f}%")

    return mse, mae, rmse, mape, r2, y_pred