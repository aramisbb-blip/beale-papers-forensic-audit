from pathlib import Path
import os

def split_cipher1_blocks(input_path, output_dir):
    if not os.path.exists(input_path):
        print(f"File not found: {input_path}")
        return []
    
    with open(input_path, 'r') as f:
        content = f.read()
    
    numbers = [int(n.strip()) for n in content.split(',') if n.strip()]
    
    blocks = []
    current_markers = []
    current_data = []
    block_start_idx = 0
    
    for i, n in enumerate(numbers):
        if n > 1320:
            # If we have payload (numbers <= 1320) in the current block, we must finish it
            if any(x <= 1320 for x in current_data):
                blocks.append({
                    "markers": current_markers,
                    "data": current_data,
                    "start_idx": block_start_idx
                })
                current_markers = [n]
                current_data = [n]
                block_start_idx = i
            else:
                # Contiguous marker or start of block with markers
                current_markers.append(n)
                current_data.append(n)
                if len(current_data) == 1:
                    block_start_idx = i
        else:
            # Normal number
            if i == 0:
                block_start_idx = 0
            current_data.append(n)
            
    # Add last block
    if current_data:
        blocks.append({
            "markers": current_markers,
            "data": current_data,
            "start_idx": block_start_idx
        })
    
    # Save block files
    saved_files = []
    for idx, block in enumerate(blocks):
        filename = f"beale_cipher1_block_{idx}.txt"
        filepath = os.path.join(output_dir, filename)
        
        content_str = ",".join(map(str, block["data"]))
        with open(filepath, 'w') as f:
            f.write(content_str)
        
        saved_files.append({
            "id": f"B1_BLOCK_{idx}",
            "filename": filename,
            "markers": block["markers"],
            "start_idx": block["start_idx"],
            "element_count": len(block["data"])
        })
        
    return saved_files

base_dir = str(Path(__file__).resolve().parents[2])
curated_dir = os.path.join(base_dir, "data/curated")

block_info = split_cipher1_blocks(os.path.join(curated_dir, "beale_cipher1.txt"), curated_dir)

# Print summary for debugging
for b in block_info:
    print(f"Block {b['id']}: StartIdx={b['start_idx']}, Markers={b['markers']}, Count={b['element_count']}")
