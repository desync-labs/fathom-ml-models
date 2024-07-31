#!/bin/bash

# Function to stop and remove all sessions with a given prefix
stop_and_remove_sessions() {
    local session_prefix=$1
    
    # Get all session IDs that match the prefix
    session_ids=$(screen -ls | grep $session_prefix | cut -d. -f1)
    
    if [ -z "$session_ids" ]; then
        echo "No sessions found with prefix: $session_prefix"
    else
        for id in $session_ids; do
            echo "Stopping session with ID: $id"
            
            # Send Ctrl+C to the session to stop the running process
            screen -S $id -X stuff $'\003'
            
            # Wait a bit to allow the process to stop
            sleep 2
            
            # Quit the session
            screen -S $id -X quit
            
            echo "Session $session_prefix with ID $id stopped and removed."
        done
    fi
}

# List of session prefixes to stop and remove
prefixes=("fast_api" "ml_flow" "1_data" "2_data" "xdc_1m" "xdc_2m" "xdc_3m" "xdc_6m" "cgo_1m" "cgo_2m" "cgo_3m" "cgo_6m")

# Stop and remove sessions for each prefix
for prefix in "${prefixes[@]}"
do
    stop_and_remove_sessions $prefix
done

echo "All specified sessions have been stopped and removed."