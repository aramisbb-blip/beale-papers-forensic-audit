
from pathlib import Path
import os

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
rev_results = os.path.join(base_dir, "results/SEGMENT_REVERSAL_STRIKE.txt")

with open(doi_path, 'r') as f:
    words = set([l.strip().lower() for l in f if len(l.strip()) >= 4])

def analyze_rev():
    with open(rev_results, 'r') as f:
        content = f.read()
    
    for v in ['REV_DYNAMIC_SUM', 'REV_ADJACENT_DOI', 'REV_RUNNING_KEY']:
        print(f"\n--- 🧪 DETAILED HIGHLIGHTING: {v} ---")
        try:
            text = content.split(f'=== {v} ===')[1].split('===')[0].strip().lower()
            highlighted = ""
            i = 0
            while i < len(text):
                found = False
                for length in range(8, 3, -1):
                    sub = text[i:i+length]
                    if sub in words:
                        highlighted += f" [{sub.upper()}] "
                        i += length
                        found = True
                        break
                if not found:
                    highlighted += text[i]
                    i += 1
            print(highlighted[:500] + "...")
        except: pass

if __name__ == "__main__":
    analyze_rev()
