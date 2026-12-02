import os


def final_proximity_searcher(directory):
    # Terms that tested "positive" in your runs
    terms = ["TWO", "EAST", "POT", "BEA", "LNH", "LHB"]

    print(f"[*] Analyzing proximity of key terms across variants...")

    for filename in sorted(os.listdir(directory)):
        if filename.endswith(".txt"):
            path = os.path.join(directory, filename)
            with open(path, "r") as f:
                content = f.read().upper()

            # Build a position map to check if they are close together
            positions = {}
            for t in terms:
                pos = content.find(t)
                if pos != -1:
                    positions[t] = pos

            if len(positions) > 1:
                print(f"\n--- Multiple matches in {filename} ---")
                for t, p in positions.items():
                    print(f" -> '{t}' found at position {p}")

                # Compute distance between first and last finding
                distance = max(positions.values()) - min(positions.values())
                print(f" [!] Message dispersion: {distance} characters.")


if __name__ == "__main__":
    final_proximity_searcher("remove-nulls-v0003")
