import os
import pickle

def load_scaler(model_name):
    # Load the scaler from the "data" directory
    directory = f"./app/ml_models/prod/data/{model_name}"
    scaler_filename = f"{directory}/scaler.pkl"

    # Check if the directory exists
    if not os.path.exists(directory):
        print(f"Directory '{directory}' does not exist.")
    else:
        # Check if the scaler file exists
        if not os.path.isfile(scaler_filename):
            print(f"Scaler file '{scaler_filename}' does not exist.")
        else:
            # Load the scaler from the "data" directory
            with open(scaler_filename, 'rb') as scaler_file:
                loaded_scaler = pickle.load(scaler_file)

            print("Scaler loaded successfully.")
            return loaded_scaler

def load_model(model_name):
    # Load model from the "data" directory
    directory = f"./app/ml_models/prod/data/{model_name}"
    model_filename = f"{directory}/model.pkl"

    # Check if the directory exists
    if not os.path.exists(directory):
        print(f"Directory '{directory}' does not exist.")
    else:
        # Check if the model file exists
        if not os.path.isfile(model_filename):
            print(f"Model file '{model_filename}' does not exist.")
        else:
            # Load the model from the file
            with open(model_filename, 'rb') as model_file:
                loaded_model = pickle.load(model_file)
            
            print("Model loaded successfully.")
            return loaded_model