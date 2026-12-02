import os

def search_metrics(directory):
    # Common units of measure and numbers in 1820
    targets = [
        "TEN", "TWENTY", "THIRTY", "FORTY", "FIFTY", "HUNDRED", 
        "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE",
        "FEET", "PACED", "POLES", "RODS", "MILES", "STEPS", "YARDS"
    ]
    
    if not os.path.exists(directory):
        print(f"Error: Folder {directory} not found.")
        return

    print("[*] Scanning distance and measurement instructions...")

    for filename in sorted(os.listdir(directory)):
        if filename.endswith(".txt"):
            path = os.path.join(directory, filename)
            with open(path, "r") as f:
                content = f.read().upper()
            
            found = []
            for target in targets:
                idx = content.find(target)
                while idx != -1:
                    start = max(0, idx - 15)
                    end = min(len(content), idx + len(target) + 15)
                    snippet = content[start:end]
                    found.append(f"'{target}' in context: ...{snippet}...")
                    idx = content.find(target, idx + 1)
            
            if found:
                print(f"\n--- Matches in {filename} ---")
                for item in found:
                    print(f" [!] {item}")

if __name__ == "__main__":
    # Experiment v0003 folder
    search_metrics("remove-nulls-v0003")
