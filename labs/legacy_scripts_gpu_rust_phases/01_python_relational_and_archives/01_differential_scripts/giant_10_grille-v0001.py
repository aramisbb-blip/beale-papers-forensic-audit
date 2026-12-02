import os

def create_grille_10(text_43):
    # 1. Folder configuration
    output_dir = "giant_10_grille"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    output_file = os.path.join(output_dir, "vertical_analysis_10.txt")
    
    # Strip spaces or newlines just in case
    clean_text = "".join(text_43.split())
    columns = 10
    
    with open(output_file, 'w') as f:
        f.write("=== 10 GIANTS GRILLE ANALYSIS ===\n\n")
        f.write(f"Total text length: {len(clean_text)} letters\n")
        f.write(f"Structure: {columns} columns (1 per partner)\n\n")
        
        # 2. Generate Visual Grille
        f.write("VISUAL GRILLE (Horizontal Reading):\n")
        f.write("C1 C2 C3 C4 C5 C6 C7 C8 C9 C10\n")
        f.write("-" * 30 + "\n")
        
        rows = [clean_text[i:i+columns] for i in range(0, len(clean_text), columns)]
        for row in rows:
            f.write(" ".join(list(row)) + "\n")
        
        f.write("\n" + "="*40 + "\n\n")
        
        # 3. Extract Columns (Vertical Reading)
        # This is what James Cole used to hide the names
        f.write("VERTICAL EXTRACTION (Reading by Partner):\n")
        for c in range(columns):
            col_text = "".join([row[c] for row in rows if c < len(row)])
            f.write(f"PARTNER {c+1:02d}: {col_text}\n")
            
    print("[✔] 10-column grille completed.")
    print(f"[📂] Results in folder: {output_dir}")
    print("[📄] Check 'vertical_analysis_10.txt' to look for the names.")

# Text provided from shift 43
input_text = """
VYELYBFWSITFXQGXEKACACMACDWETJOHYXXEFUGPHOIIDATFFIBKBIWGVSCUIJHDGKOXTLUGUBXSIRSINKOBXTDCAWMOLJBTEQIWAPHBPCNOIXSPWDQFCWAKCWXMEHWFYHKPBVBSTZGGINQUDJDNZRLWZSVONPARTZCTVCHZPISWGISOBTWKBFQCASZNLLTBTIIMBSUPLOTDSPDIBSJWUSOFTJHQYLAEMYQQBZRUJMWUTKJXWWXXJEDSKGTEJWGLDCJYUMVWGDMQXFIXDBIPJAJVOBEVDIVIRXIOZOYWJKOCDFNAZCIPBKYFQHEZZGHYZJCULJLRORIAQVJKFYIKQDJWKMRVWIPAEUFJBYPVSUUBHYJSUIBFTBGXTDIEHYETTVWGVCYJIDDQDBOARIROAFNJJWGUELBIMMPQNNQANMFZIRXOIBSAAEXMRJDUMWFYNZYOPMBGBSZLEOENNKVBIMECXIJRWQNGHIRZEEMPCGCXTOVFJVHVPLBKMLYPXAIPYFWLUIEGBUMKTHMYUUJFVQQVUFUAVRDFKRNJOEQKJSBZGEEXGYDUBFSAUGYXWUCIXKWLLIKZSXDKBFOCQDAMIKXPNDYPCYYUAAZGMIRPE
"""

if __name__ == "__main__":
    create_grille_10(input_text)
