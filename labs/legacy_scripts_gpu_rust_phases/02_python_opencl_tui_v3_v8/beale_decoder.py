import pandas as pd
import sys

def run_beale_algorithm(dict_file, idx_col, word_col, char_pos, seq_file, output_file):
    try:
        # 1. Load the Dictionary (Declaration of Independence)
        df_dict = pd.read_csv(dict_file)
        # Create a fast lookup map {index: letter}
        # Subtract 1 from char_pos because Python uses 0-based indexing (e.g., position 1 is index 0)
        word_map = {row[idx_col]: str(row[word_col])[char_pos-1].upper() 
                    for _, row in df_dict.iterrows() if pd.notnull(row[word_col])}

        # 2. Load the Cipher Sequence (491 numbers)
        with open(seq_file, 'r') as f:
            raw_data = f.read().replace(',', ' ').split()
            sequence = [int(n) for n in raw_data]

        results = []
        skip_mode = False # For Pairwise Sliding Mode (N[i] - N[i-2])
        
        for i in range(len(sequence)):
            curr_n = sequence[i]

            # --- Control Marker Logic (> 1320) ---
            if curr_n > 1320:
                # If the previous value was also > 1320, enable pairwise mode
                if i > 0 and sequence[i-1] > 1320:
                    skip_mode = True
                else:
                    skip_mode = False # Normal reset
                results.append(f"[M:{curr_n}]") # Marker in log
                continue

            # --- Calculation Logic ---
            try:
                if i == 0 or (i > 0 and sequence[i-1] > 1320):
                    # First number after a reset or at start
                    final_val = curr_n
                elif skip_mode and i >= 2:
                    # Pairwise Sliding Mode: N[i] - N[i-2]
                    final_val = curr_n - sequence[i-2]
                else:
                    # Progressive Subtraction Mode: N[i] - N[i-1]
                    final_val = curr_n - sequence[i-1]

                # --- Negative Substitution Rule ---
                if final_val < 0:
                    # Take the original value of the next number in the sequence
                    if i + 1 < len(sequence):
                        final_val = sequence[i+1]
                    else:
                        final_val = abs(final_val) # Final fallback

                # --- Zero Adjustment ('W' Rule) ---
                if final_val == 0:
                    final_val = 1

                # 3. Look up letter in dictionary
                letter = word_map.get(final_val, "?")
                results.append(letter)

            except Exception as e:
                results.append("?")

        # 4. Save results
        output_text = "".join(results)
        with open(output_file, 'w') as f:
            f.write(output_text)
            
        print(f"Decipherment completed. Results in: {output_file}")
        print(f"Preview: {output_text[:100]}...")

    except Exception as e:
        print(f"Execution error: {e}")

if __name__ == "__main__":
    # Usage example (adjust parameters according to your files)
    # run_beale_algorithm('dict.csv', 'id', 'word', 1, 'sequence.txt', 'result.txt')
    if len(sys.argv) < 7:
        print("Usage: python script.py <dict_file> <idx_col> <word_col> <char_pos> <seq_file> <out_file>")
    else:
        run_beale_algorithm(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], sys.argv[6])
