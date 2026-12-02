
import json

def generate_deciphered_text():
    # Load base data
    try:
        with open('data/beale_cipher1.txt', 'r') as f:
            cipher_vals = [int(n.strip()) for n in f.read().replace(',', ' ').split()]
        
        with open('data/declaration.txt', 'r') as f:
            content = f.read().lower().split()
            declaration = [word[0] for word in content if word]
    except Exception as e:
        print(f"Error loading files: {e}")
        return

    # Define the best key identified in neighborhood search
    # Based on top score and user keyword list
    key = [96, 104, -94, 5]
    
    deciphered = []
    for i, val in enumerate(cipher_vals):
        # Apply 4-position key
        shifted = val + key[i % 4]
        
        if 0 <= shifted < len(declaration):
            deciphered.append(declaration[shifted])
        else:
            deciphered.append('?')

    # Format output
    text = "".join(deciphered)
    
    output_path = 'deciphered_beale_candidate.txt'
    with open(output_path, 'w') as f:
        f.write(f"--- DECIPHERED CANDIDATE (KEY: {key}) ---\n\n")
        f.write(text)
        f.write("\n\n--- FORMATTED TEXT ---\n\n")
        
        # Attempt to group into word-like lines
        for i in range(0, len(text), 60):
            f.write(text[i:i+60] + "\n")

    print(f"Deciphered text saved to: {output_path}")

if __name__ == "__main__":
    generate_deciphered_text()
