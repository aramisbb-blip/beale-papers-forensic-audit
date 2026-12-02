cd "$(dirname "$0")"
source beale_env/bin/activate
python3 beale_analyzer_cpu_tui.py config.json
