#!/bin/bash

# Function to create a screen session and run a command
create_session() {
    local session_name=$1
    local python_command=$2

    screen -dmS $session_name bash -c "
        echo 'Starting session for $session_name'
        $python_command
        exec bash
    "
    echo "Screen session '$session_name' created and running."
}

# Function to create ML model sessions with delay
create_ml_session() {
    create_session "$1" "$2"
    echo "Waiting for 4 minutes before starting the next ML model..."
    sleep 480
}

# XDC models with 8-minute intervals
create_ml_session "xdc_1m" "python -m app.ml_models.prod.06_xdc_1m_from_xdc_8h_multi"
create_ml_session "xdc_2m" "python -m app.ml_models.prod.07_xdc_2m_from_xdc_8h_multi"
create_ml_session "xdc_3m" "python -m app.ml_models.prod.08_xdc_3m_from_xdc_8h_multi"
create_ml_session "xdc_6m" "python -m app.ml_models.prod.09_xdc_6m_from_xdc_7d_multi"

echo "All XDC model training sessions have been created and started."

# For the docker container to keep alive, this command will make the process going
tail -f /dev/null