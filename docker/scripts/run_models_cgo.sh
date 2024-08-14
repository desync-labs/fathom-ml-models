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

# waiting for 4 minutes before starting
sleep 240

# CGO models with 8-minute intervals
create_ml_session "cgo_1m" "python -m app.ml_models.prod.10_cgo_1m_from_cgo_8h_multi"
create_ml_session "cgo_2m" "python -m app.ml_models.prod.11_cgo_2m_from_cgo_8h_multi"
create_ml_session "cgo_3m" "python -m app.ml_models.prod.12_cgo_3m_from_cgo_7d_multi"
create_ml_session "cgo_6m" "python -m app.ml_models.prod.13_cgo_6m_from_cgo_7d_multi"

echo "All CGO model training sessions have been created and started."

# For the docker container to keep alive, this command will make the process going
tail -f /dev/null