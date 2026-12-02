
import json

def generate_deciphered_names():
    try:
        with open('data/beale_cipher3.txt', 'r') as f:
            # More robust parsing to handle dots, commas, etc.
            text_vals = f.read().replace(',', ' ').replace('.', ' ')
            cipher_vals = [int(n) for n in text_vals.split() if n.isdigit()]
        
        with open('data/declaration.txt', 'r') as f:
            content = f.read().lower().split()
            declaration = [word[0] for word in content if word]
    except Exception as e:
        print(f"Error: {e}")
        return

    # Key from best search result (PackedID: 22598664)
    key = [103, 97, -83, -4]
    mode = 1 # With markers
    
    deciphered = []
    k_idx = 0
    for val in cipher_vals:
        if mode == 1 and val > 1320:
            deciphered.append(f" {val} ")
            k_idx = 0
            continue
            
        shifted = val + key[k_idx % 4]
        if 0 <= shifted < len(declaration):
            deciphered.append(declaration[shifted])
        else:
            deciphered.append('?')
        k_idx += 1

    text = "".join(deciphered)
    
    output_path = 'deciphered_beale_3_heirs.txt'
    with open(output_path, 'w') as f:
        f.write(f"--- CIPHER 3 DECIPHERED CANDIDATE (KEY: {key}) ---\n\n")
        f.write(text)
        f.write("\n\n--- SEGMENTED FORM (POTENTIAL NAMES) ---\n\n")
        
        # Attempt to segment by spaces or fixed blocks
        for i in range(0, len(text), 80):
            f.write(text[i:i+80] + "\n")

    print(f"Heirs text saved to: {output_path}")

if __name__ == "__main__":
    generate_deciphered_names()
