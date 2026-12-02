import json
import os
import sys

def load_config(config_path="config.json"):
    # Try finding config relative to current script or cwd
    possible_paths = [
        config_path,
        os.path.join(os.path.dirname(__file__), "..", config_path),
        os.path.join(os.path.dirname(__file__), config_path)
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
    print(f"Error: Config file not found in {possible_paths}")
    sys.exit(1)
