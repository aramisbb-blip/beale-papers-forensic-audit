from pathlib import Path
import json
import os

config_path = str(Path(__file__).resolve().parents[3] / "03_python_opencl_qwer_v2_v5/config.json")
output_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/semantic_keywords.txt")

if os.path.exists(config_path):
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    keywords = config.get("analyzer_settings", {}).get("keywords", [])
    
    # Sort and remove duplicates if any, preserving general order or just making it clean
    unique_keywords = sorted(list(set(keywords)))
    
    with open(output_path, 'w') as f:
        for word in unique_keywords:
            f.write(f"{word.lower()}\n")
            
    print(f"Extracted {len(unique_keywords)} keywords to {output_path}")
else:
    print(f"Config not found at {config_path}")
