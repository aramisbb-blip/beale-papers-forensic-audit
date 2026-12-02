import os
import sys

def apply_atbash_reflection(text):
    # Mirror function: A->Z, B->Y, etc.
    reflected = ""
    for char in text:
        if char.isalpha():
            # Alphabetic inversion: 90 is 'Z', 65 is 'A'
            new_char = chr(90 - (ord(char) - 65))
            reflected += new_char
        else:
            reflected += char
    return reflected

def process_v4(v3_path):
    script_name = "reflector_beale_v4"
    output_dir = script_name
    output_file = os.path.join(output_dir, f"{script_name}.txt")

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    keywords = ["GOLD", "SILVER", "DEEP", "FEET", "WEST", "COLE", "BEALE", "MILES"]
    
    with open(v3_path, 'r') as f_in, open(output_file, 'w') as f_out:
        f_out.write("--- ALPHABETIC REFLECTION ANALYSIS (V4) ---\n")
        f_out.write(f"Processing results from: {v3_path}\n\n")
        
        for line in f_in:
            if "RESULT:" in line:
                original = line.replace("RESULT:", "").strip()
                mirror = apply_atbash_reflection(original)
                
                f_out.write(f"ORIGINAL: {original}\n")
                f_out.write(f"MIRROR:   {mirror}\n")
                
                # Keyword verification
                found = [kw for kw in keywords if kw in mirror]
                if found:
                    f_out.write(f"[!!!] POSSIBLE MATCH DETECTED: {found}\n")
                
                f_out.write("-" * 20 + "\n")

    print(f"[+] Reflection process completed in {output_file}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python reflector_beale_v4.py <result_v3.txt>")
    else:
        process_v4(sys.argv[1])
