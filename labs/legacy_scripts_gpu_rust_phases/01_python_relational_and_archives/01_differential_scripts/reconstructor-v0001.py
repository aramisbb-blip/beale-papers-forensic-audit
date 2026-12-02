import os

def context_reconstructor(directory):
    targets = ["POT", "EAST", "BEA", "LNH", "LHB", "FEET", "SOUTH", "WEST", "NORTH"]
    
    if not os.path.exists(directory):
        print(f"Error: Folder {directory} not found.")
        return

    print("[*] Reconstructing message fragments...")

    for filename in sorted(os.listdir(directory)):
        if filename.endswith(".txt"):
            path = os.path.join(directory, filename)
            with open(path, "r") as f:
                content = f.read().upper()
            
            for target in targets:
                idx = content.find(target)
                while idx != -1:
                    # Extract a 20-character radius around the match
                    start = max(0, idx - 20)
                    end = min(len(content), idx + len(target) + 20)
                    context = content[start:end]
                    
                    print(f"\n[!] MATCH in {filename}: '{target}'")
                    print(f"    Context: ...{context}...")
                    
                    # Search for the next occurrence of the same word
                    idx = content.find(target, idx + 1)

if __name__ == "__main__":
    context_reconstructor("remove-nulls-v0003")
