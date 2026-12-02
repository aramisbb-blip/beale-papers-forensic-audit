#!/bin/bash
# Beale Investigative Suite - Launcher V5.2.1 (QWER Protocol - Antileak)
 
BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# --- LEAK PREVENTION SYSTEM ---
cleanup() {
    echo ""
    echo "🛑 INTERRUPT DETECTED. Cleaning up all engine processes..."
    # Kill all processes started by this script using their process group
    pkill -P $$
    # Extra safety: kill specific modules to ensure no orphan threads remain
    pkill -f "modules/buffer_server"
    pkill -f "modules/cpu_analyzer"
    pkill -f "modules/gpu_decipher"
    pkill -f "modules/web_server"
    echo "✅ System cleaned. Resources released."
    exit
}

# Trap Ctrl+C (SIGINT) and exit (SIGTERM)
trap cleanup SIGINT SIGTERM
# --- END OF LEAK PREVENTION ---

# 1. Automatic Environment Activation
if [ -f "$BASE_DIR/beale_env/bin/activate" ]; then
    source "$BASE_DIR/beale_env/bin/activate"
    PYTHON_CMD="python"
    echo "✅ Environment 'beale_env' activated."
else
    if [ -f "$BASE_DIR/beale_env/bin/python" ]; then
        PYTHON_CMD="$BASE_DIR/beale_env/bin/python"
    else
        PYTHON_CMD="python3"
    fi
    echo "⚠️ Warning: beale_env/bin/activate not found. Using direct python: $PYTHON_CMD"
fi
 
# 2. Final Sanity Check
if ! $PYTHON_CMD -c "import numpy" &> /dev/null; then
    echo "❌ Error: numpy not found using '$PYTHON_CMD'."
    exit 1
fi
 
# Fix for PyOpenCL Cache bug
export PYOPENCL_NO_CACHE=1
export PYOPENCL_COMPILER_OUTPUT=0 # Silencing compiler noise for cleaner shutdown detection

echo "Cleaning old leftovers..."
pkill -f "modules/buffer_server"
pkill -f "modules/cpu_analyzer"
pkill -f "modules/gpu_decipher"
pkill -f "modules/web_server"
sleep 1
 
echo "🚀 Starting Beale System V5.2.1 (QWER Protocol - Triple Validation)..."
 
# 1. Sync Engine
$PYTHON_CMD "$BASE_DIR/modules/buffer_server_v5.py" &
sleep 2
 
# 2. Scorers (Analyzers)
for i in {1..16}; do
    $PYTHON_CMD "$BASE_DIR/modules/cpu_analyzer_v5.py" &
done
sleep 1
 
# 3. Web UI
$PYTHON_CMD "$BASE_DIR/modules/web_server_v2.py" &
sleep 1
 
# 4. Generator (GPU)
$PYTHON_CMD "$BASE_DIR/modules/gpu_decipher_v5.py" &
 
echo "----------------------------------------------------"
echo "System ONLINE. Dashboard: http://localhost:8080"
echo "PRESS CTRL+C TO STOP ALL PROCESSES CLEANLY"
echo "----------------------------------------------------"
 
# Wait for background processes
wait
