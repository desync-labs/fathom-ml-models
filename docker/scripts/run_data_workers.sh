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
    sleep 2
}

# Data workers sessions
create_session "1_data" "python -m app.data_workers.1_coingecko_historic"
create_session "2_data" "python -m app.data_workers.2_coingecko_historic_1d"

echo "All data workers sessions have been created and started."

# For the docker container to keep alive, this command will make the process going
tail -f /dev/null