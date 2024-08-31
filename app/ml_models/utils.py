import os
import time
import pandas as pd
import numpy as np
import joblib
import mlflow
from mlflow.models import infer_signature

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

# Pre-processing the data
def data_pre_processing(df, model_name, lags, time_ahead_to_predict, n_test):
    # Checking missing values
    print(f"{model_name}: Total missing values - {df.isna().sum().sum()}")

    # Create lagged features for the last 12 hours
    def create_lagged_features(df):
        prediction_price_lag = time_ahead_to_predict - 1

        for lag in range(1, lags + 1):
            df[f'Price_lag_{lag}'] = df['Price'].shift(lag)
            df[f'24h_Volume_lag_{lag}'] = df['24h_Volume'].shift(lag)

        df[f'Price_in_{time_ahead_to_predict}'] = df['Price'].shift(-prediction_price_lag)
        
        # Drop rows with any NaN values created by the lagging process
        df.dropna(inplace=True)
        return df

    df_lagged = create_lagged_features(df)
    df_lagged = df_lagged.drop(columns="24h_Volume")
    df_lagged = df_lagged.drop(columns="Price")

    # Checking total and missing values
    print(f"{model_name}: Total records with lagged values: {len(df_lagged)}")
    print(f"{model_name}: Total missing values - {df_lagged.isna().sum().sum()}")

    # Split the data to training, validation and testing datasets
    df_lagged = df_lagged.sort_index(ascending=True)
    X = df_lagged.drop(columns=f'Price_in_{time_ahead_to_predict}')
    y = df_lagged[f'Price_in_{time_ahead_to_predict}']

    # Split the data into training and testing datasets
    n_train = len(df_lagged) - n_test

    X_train = X[:n_train]
    y_train = y[:n_train]

    X_test = X[n_train:]
    y_test = y[n_train:]

    print(f"{model_name}: Shapes of X_train, y_train, X_test, y_test: {X_train.shape, y_train.shape, X_test.shape, y_test.shape}")

    # Fit and scale on the training data
    scaler, X_train_scaled = scale(X_train)

    # Scale the validation data
    X_test_scaled = scaler.transform(X_test)

    return n_train, X, y, X_train_scaled, y_train, X_test_scaled, y_test
    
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

# Logging to MLFlow
def logging_results(
        params,
        metrics,
        scaler,
        model,
        X_train_scaled, 
        y_pred,
        random_search_all_model_variations_by_score, 
        random_search_all_models_by_time,
        random_search_top_10_models_by_score, 
        optimization_results_df,
    ):
    model_name = params["model_name"]
    best_model_name = params["best_model_name"]

    # Save the scaler to a file
    if not os.path.exists('data'):
        os.makedirs('data')

    if not os.path.exists(f'data/{model_name}'):
        os.makedirs(f'data/{model_name}')

    scaler_path = f"data/{model_name}/scaler.joblib"
    joblib.dump(scaler, scaler_path)

    end_time = time.time()
    total_time = parse_time(end_time - params["start_time_general"])

    # Log the scaler as an additional artifact
    mlflow.log_artifact(scaler_path, artifact_path="scaler")

    # Set tags
    mlflow.set_tag("Model name", model_name)
    mlflow.set_tag("mlflow.note.content", params["model_description"])
    mlflow.set_tag("Model type", best_model_name)
    mlflow.set_tag("Lags", params["lags"])
    mlflow.set_tag("Input description", params["input_description"])
    mlflow.set_tag("Output description", params["output_description"])
    mlflow.set_tag("Train data points", params["n_train"])
    mlflow.set_tag("Test data points", params["n_test"])
    mlflow.set_tag("Source data name", params["source_name"])
    mlflow.set_tag("Source data columns", params["source_columns"])
    mlflow.set_tag("Source data time form", params["data_from"])
    mlflow.set_tag("Source data time to", params["data_to"])

    # Logging time
    mlflow.set_tag("Random Search total time", params["random_search_total_time"])
    mlflow.set_tag("Random Search top10 moels time", params["random_search_top10_total_time"])
    mlflow.set_tag("Bayesian optimization time", params["bayes_opt_total_time"])
    mlflow.set_tag("Total time", total_time)

    # Save intermediate results
    tmp_dict = random_search_all_model_variations_by_score.to_dict(orient="records")
    mlflow.log_dict(tmp_dict, "results/random_search_all_model_variations_by_score.json")

    tmp_dict = random_search_all_models_by_time.to_dict(orient="records")
    mlflow.log_dict(tmp_dict, "results/random_search_all_models_by_time.json")

    tmp_dict = random_search_top_10_models_by_score.to_dict(orient="records")
    mlflow.log_dict(tmp_dict, "results/random_search_top_10_models_by_score.json")

    tmp_dict = optimization_results_df.to_dict(orient="records")
    mlflow.log_dict(tmp_dict, "results/optimization_results_df.json")
    
    # Log parameters
    model_params = model.get_params()
    mlflow.log_params(model_params)
    
    # Log metrics
    mlflow.log_metric("mse", metrics["mse"])
    mlflow.log_metric("mae", metrics["mae"])
    mlflow.log_metric("rmse", metrics["rmse"])
    mlflow.log_metric("mape", metrics["mape"])
    mlflow.log_metric("r2", metrics["r2"])
    
    # Log the model
    signature = infer_signature(X_train_scaled, y_pred)
    model_info = mlflow.sklearn.log_model(
        sk_model=model,
        artifact_path=best_model_name,
        signature=signature,
        input_example=X_train_scaled,
        registered_model_name=model_name,
    )

    # Removing the temp scaler file
    if os.path.exists(scaler_path):
        os.remove(scaler_path)
        
    # Print the run ID
    print(f"Logged data and model in run {mlflow.active_run().info.run_id}")