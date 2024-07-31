#!/bin/bash

# Path to your conda environment
CONDA_ENV_PATH="./env"

# Function to create a screen session and run a command
create_session() {
    local session_name=$1
    local python_command=$2

    screen -dmS $session_name bash -c "
        echo 'Starting session for $session_name'
        source $(conda info --base)/etc/profile.d/conda.sh
        conda activate $CONDA_ENV_PATH
        $python_command
        exec bash
    "
    echo "Screen session '$session_name' created and running."
    sleep 2
}

# Function to create ML model sessions with delay
create_ml_session() {
    create_session "$1" "$2"
    echo "Waiting for 4 minutes before starting the next ML model..."
    sleep 240
}

# Non-ML sessions
create_session "fast_api" "uvicorn app.main:app --host 0.0.0.0 --port 8001"
create_session "ml_flow" "mlflow server --host 0.0.0.0 --port 5555"
create_session "1_data" "python -m app.data_workers.1_coingecko_historic"
create_session "2_data" "python -m app.data_workers.2_coingecko_historic_1d"

# XDC models with 4-minute intervals
create_ml_session "xdc_1m" "python -m app.ml_models.prod.06_xdc_1m_from_xdc_8h_multi"
create_ml_session "xdc_2m" "python -m app.ml_models.prod.07_xdc_2m_from_xdc_8h_multi"
create_ml_session "xdc_3m" "python -m app.ml_models.prod.08_xdc_3m_from_xdc_8h_multi"
create_ml_session "xdc_6m" "python -m app.ml_models.prod.09_xdc_6m_from_xdc_7d_multi"

# CGO models with 4-minute intervals
create_ml_session "cgo_1m" "python -m app.ml_models.prod.10_cgo_1m_from_cgo_8h_multi"
create_ml_session "cgo_2m" "python -m app.ml_models.prod.11_cgo_2m_from_cgo_8h_multi"
create_ml_session "cgo_3m" "python -m app.ml_models.prod.12_cgo_3m_from_cgo_7d_multi"
create_ml_session "cgo_6m" "python -m app.ml_models.prod.13_cgo_6m_from_cgo_7d_multi"

echo "All sessions have been created and started."