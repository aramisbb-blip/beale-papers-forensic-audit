
import os
from pathlib import Path

def load_blocks(path):
    blocks = []
    current_block = None
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        for line in f:
            if line.startswith("MEMBER"):
                if current_block: blocks.append(current_block)
                current_block = {"id": line.strip(), "initials": ""}
            elif line.startswith("SIGNATURE INTIALS:"):
                current_block["initials"] = line.split(":")[1].strip()
    if current_block: blocks.append(current_block)
    return blocks

def main():
    base_dir = Path(__file__).resolve().parents[2]
    report_path = str(base_dir / "docs/phases_13_16_ultra_and_c3_manifest/C3_30_MEMBERS_BLOCKS.txt")
    blocks = load_blocks(report_path)
    
    # Common 1820s Surnames and DOI Signers
    surnames = [
        "ADAMS", "LEE", "LEWIS", "HART", "HALL", "MORRIS", "ROSS", "RUSH", "READ", "STONE", 
        "SMITH", "CLARK", "WOOD", "BAKER", "BROWN", "JONES", "TAYLOR", "WILSON", "DAVIS", 
        "WHITE", "MOORE", "SCOTT", "YOUNG", "ALLEN", "KING", "WRIGHT", "MARTIN", "NELSON",
        "HILL", "WARD", "COOK", "MARSH", "PORTER", "HARRIS", "CARTER", "ROSE"
    ]
    
    # Also look for leaders roots again to see which block they belong to
    leaders = ["ANDREW", "NATHAN", "WILL"]

    print("--- C3 IDENTITY ATTACK: SURNAMES IN BLOCKS ---")
    results = []
    for b in blocks:
        member_id = b['id']
        found = []
        for s in surnames:
            if s in b['initials']:
                found.append(s)
        
        # Check for leaders too
        for l in leaders:
            if l in b['initials']:
                found.append(f"*{l}*")

        if found:
            results.append((member_id, found, b['initials']))
            print(f"{member_id}: {', '.join(found)}")

    # Update the report with findings
    with open(str(base_dir / "docs/phases_13_16_ultra_and_c3_manifest/C3_IDENTIFIED_NAMES.md"), "w") as f:
        f.write("# CIPHER 3 IDENTITIES: THE 30 BEALE EXPEDITION MEMBERS\n")
        f.write("Surname acrostics detected across the signature blocks.\n\n")
        f.write("| Member | Detected Surnames/Roots | Initials Context |\n")
        f.write("| :--- | :--- | :--- |\n")
        for rid, rfound, rints in results:
            f.write(f"| {rid} | {', '.join(rfound)} | `{rints}` |\n")

if __name__ == "__main__":
    main()
