import os


def advanced_searcher(experiment_dir):
    # Extended list based on Beale history and your records
    categories = {
        "NAMES": ["SAMUEL", "JAMES", "WILLIAM", "MILLER", "COLE", "BEALE"],
        "PLACES": ["LYNCHBURG", "RICHMOND", "STLOUIS", "BUFORD", "BEDFORD", "VIRGINIA"],
        "TREASURE": ["GOLD", "SILVER", "IRON", "POT", "VAULT", "CASK", "COINS", "JEWELS"],
        "TOPOGRAPHY": ["CREEK", "MOUNTAIN", "GAP", "ROAD", "TREE", "ROCK", "RIVER", "CAVE"],
        "DIRECTIONS": ["NORTH", "SOUTH", "EAST", "WEST", "FEET", "MILES", "PACED", "DEEP"],
    }

    # Combine all for full-text search
    all_words = [word for word_list in categories.values() for word in word_list]

    if not os.path.exists(experiment_dir):
        print(f"Error: Folder {experiment_dir} not found")
        return

    print(f"[*] Scanning variants with extended vocabulary...")

    for filename in sorted(os.listdir(experiment_dir)):
        if filename.endswith(".txt"):
            path = os.path.join(experiment_dir, filename)
            with open(path, "r") as f:
                content = f.read().upper()

            print(f"\n" + "=" * 40)
            print(f" ANALYZING: {filename}")
            print("=" * 40)

            findings = []
            for cat, words in categories.items():
                for w in words:
                    if w in content:
                        findings.append(f"{cat}: {w}")

            if findings:
                for item in findings:
                    print(f"[!] MATCH -> {item}")
            else:
                # Fragment search (syllable match) for Lynchburg and Beale
                if "LNH" in content or "LHB" in content:
                    print("[?] Possible fragment of LYNCHBURG (LNH/LHB)")
                if "BEA" in content:
                    print("[?] Possible fragment of BEALE (BEA)")
                if "WLL" in content:
                    print("[?] Possible fragment of WILLIAM (WLL)")


if __name__ == "__main__":
    # Make sure the folder name matches your previous script
    advanced_searcher("remove-nulls-v0003")
