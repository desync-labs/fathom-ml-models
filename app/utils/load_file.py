import os
import mlflow.sklearn
import joblib

mlflow.set_tracking_uri(uri=os.getenv('MLFLOW_URL'))
        
def load_model_mlflow(model_name):
    # Load model from the moelflow
    model_uri = f"models:/{model_name}/latest"

    # Load the model
    model = mlflow.sklearn.load_model(model_uri)

    if not model:
        print(f"Model '{model_name}' does not exist.")
        return None

    print("Model loaded successfully")
    
    return model

def load_scaler_mlflow(model_name):
    # loading the scaler
    client = mlflow.tracking.MlflowClient()

    # Get latest model version and associated run ID
    model_version_details = client.get_latest_versions(model_name, stages=["None"])[0]
    run_id = model_version_details.run_id

    # Path to scaler in artifacts
    artifact_path = "scaler/scaler.joblib"

    # Download scaler artifact
    scaler_uri = client.download_artifacts(run_id, artifact_path)

    # Load the scaler
    scaler_loaded = joblib.load(scaler_uri)

    print("Scaler loaded successfully.")
    
    return scaler_loaded