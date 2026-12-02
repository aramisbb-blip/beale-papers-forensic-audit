from pathlib import Path
import os
import csv

def load_file_lines(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def load_cipher_numbers(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace(',', ' ').replace('\n', ' ')
        return [int(x) for x in content.split() if x.strip().isdigit()]

def get_word_safe(dictionary, index):
    if 1 <= index <= len(dictionary):
        return dictionary[index-1]
    return f"[MISSING:{index}]"

def apply_ultra_protocol(number):
    s_num = str(number)
    markers = [1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906]
    
    if number in markers or number > 1322:
        if '0' in s_num:
            linguistic_idx = int(s_num.replace('0', ''))
            topo_val = float(s_num.replace('0', '.'))
            return linguistic_idx, f"[MARKER: 0-OP -> Idx {linguistic_idx} / {topo_val}]"
        else:
            return number, "[MARKER: RAW]"
    return number, "[TEXT]"

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    output_path_csv = os.path.join(base_dir, "docs/phases_13_16_ultra_and_c3_manifest/ULTRA_PROTOCOL_TRACE_TABLE.csv")
    
    c1_numbers = load_cipher_numbers(cipher_path)
    doi_words = load_file_lines(doi_path)
    
    with open(output_path_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Index", "C1 (Raw)", "DOI_N_A (Standard)", "ULTRA (Result)", "Note"])
        
        for i, num in enumerate(c1_numbers, 1):
            standard_word = get_word_safe(doi_words, num)
            ultra_idx_or_val, ultra_note = apply_ultra_protocol(num)
            
            note = ""
            if "[MARKER" in ultra_note:
                if "0-OP" in ultra_note:
                    ultra_word = get_word_safe(doi_words, ultra_idx_or_val)
                    ultra_output = ultra_word.upper()
                    note = ultra_note
                else:
                    ultra_output = "[RAW MARKER]"
                    note = "Unresolved Marker"
            else:
                ultra_word = get_word_safe(doi_words, ultra_idx_or_val)
                ultra_output = ultra_word
                note = "Normal Text"
                
            writer.writerow([i, num, standard_word, ultra_output, note])
            
    print(f"CSV Table generated at: {output_path_csv}")

if __name__ == "__main__":
    main()
