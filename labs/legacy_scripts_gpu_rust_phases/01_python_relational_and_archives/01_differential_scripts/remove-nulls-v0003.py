import os
import sys

def clean_nulls_full(input_text):
    # 1. Get the current script name
    try:
        script_name = os.path.splitext(os.path.basename(sys.argv[0]))[0]
    except:
        script_name = "nulls_experiment"
    
    # 2. Create the folder with the same name as the script
    if not os.path.exists(script_name):
        os.makedirs(script_name)
        print(f"[*] Folder created: {script_name}")
    
    # Clean any accidental newlines or spaces in the input
    input_text = input_text.replace("\n", "").replace(" ", "")
    print(f"[*] Processing string of {len(input_text)} characters...")
    
    variants = {}
    
    # VARIANT 1A and 1B: Every second letter
    variants["VARIANT_1A"] = input_text[0::2]
    variants["VARIANT_1B"] = input_text[1::2]
    
    # VARIANT 2: Two real, one null (XX.XX.XX.)
    v2 = ""
    for i in range(len(input_text)):
        if (i + 1) % 3 != 0:
            v2 += input_text[i]
    variants["VARIANT_2"] = v2
            
    # VARIANT 3: Three real, one null (XXX.XXX.XXX.)
    v3 = ""
    for i in range(len(input_text)):
        if (i + 1) % 4 != 0:
            v3 += input_text[i]
    variants["VARIANT_3"] = v3

    # 3. Save results in the folder
    print("\n--- GENERATING FILES ---")
    for name, content in variants.items():
        file_path = os.path.join(script_name, f"{name}.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[OK] Saved: {file_path}")
        print(f"     Preview: {content[:70]}...")

if __name__ == "__main__":
    # Use triple quotes to avoid SyntaxError
    giant_text = """OWETTSTATSMESTTTTLTDOWENTSMMEITOHOROMOMTDSCNTRGHTLTIAAFTLPTMETHHCOOOHLTTAITDTSIWNTPROWTOSITARTERACADHPTWFHOCSGBTARJOLOATTTHPTOORHCTTAPTARUBTACATTETASRTHOTGOETRMTAOTTMTEAPHGOLHICOTOTBTRTBTLPOOSTATOPAATOOAWSTTSHITTRTDHBEAWWRCOHTTONARAOOHHACFABWHRCTITTASBSTULLNHBEGCFHPLOMAERWTTSHTADHOHTAAALDBASRTTOOORDAAOTTTWPMDWTGTRBPSRBSTSATWOAAPWDTSISFWBACLPCWTEUAEDUEOTCOLRCHMLTTLTRDTAIOGEOTTTTASTAETTEAICWWWGATGWANTTIPTTCDSDEDTNATHNBPTUEWDOJAWTNTIASFTWMFRAATRIACTTARTTWORDDWGEAOABFNEWTTTAOTNAFPCTTASTILTTISTECTDIWTIAAWFSED"""
    
    clean_nulls_full(giant_text)
