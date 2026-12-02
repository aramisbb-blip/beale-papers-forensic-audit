#!/bin/bash

# Check for correct number of arguments
if [ "$#" -ne 5 ]; then
    echo "Usage: ./launcher.sh [Monitor: t/f] [Buffer: t/f] [GPU: t/f] [Num_Analyzers] [config_file]"
    echo "Example: ./launcher.sh t t t 2 config.json"
    exit 1
fi

MONITOR=$1
BUFFER=$2
GPU=$3
NUM_ANALYZERS=$4
CONFIG=$5
VENV_PATH="beale_env/bin/activate"

# Function to execute a command in a new terminal
launch_terminal() {
    local title=$1
    local cmd=$2
    gnome-terminal --title="$title" -- bash -c "source $VENV_PATH; $cmd; exec bash"
}

echo "--- INVESTIGATION SUITE LAUNCHER ---"

# 1. Launch Buffer (Must be first)
if [ "$BUFFER" == "t" ]; then
    echo "[+] Launching Buffer Manager..."
    launch_terminal "MASTER BUFFER" "python3 beale_buffer_fifo_tui.py $CONFIG"
    sleep 2 # Wait for buffer to bind ports
fi

# 2. Launch Monitor (Optional/External script if you have one)
if [ "$MONITOR" == "t" ]; then
    echo "[+] Launching System Monitor..."
    # Assuming you have a monitor script or use clinfo/watch
    #launch_terminal "SYSTEM MONITOR" "watch -n 1 nvidia-smi || watch -n 1 clinfo"
fi

# 3. Launch Analyzers (Based on the count provided)
if [ "$NUM_ANALYZERS" -gt 0 ]; then
    echo "[+] Launching $NUM_ANALYZERS Analyzer instances..."
    for i in $(seq 1 $NUM_ANALYZERS); do
        launch_terminal "ANALYZER INSTANCE #$i" "python3 beale_analyzer_cpu_tui.py $CONFIG"
        sleep 0.5
    done
fi

# 4. Launch GPU Engine
if [ "$GPU" == "t" ]; then
    echo "[+] Launching GPU Cracking Engine..."
    launch_terminal "GPU ENGINE" "python3 beale_vigenere_breaker_gpu_tui.py $CONFIG"
fi

echo "[!] All requested components are running."
