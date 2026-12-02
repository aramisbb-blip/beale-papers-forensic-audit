def clean_nulls(giant_text):
    print("[*] Starting null cleanup on the key output...")
    
    results = {}
    
    # Test different "null" patterns
    # Pattern 2: One real letter, one null (1 of every 2)
    results["Every 2"] = giant_text[0::2]
    
    # Pattern 3: Two real letters, one null (Removes positions 2, 5, 8...)
    every_3 = ""
    for i in range(len(giant_text)):
        if (i + 1) % 3 != 0:
            every_3 += giant_text[i]
    results["Every 3"] = every_3

    # Pattern 4: Three real letters, one null
    every_4 = ""
    for i in range(len(giant_text)):
        if (i + 1) % 4 != 0:
            every_4 += giant_text[i]
    results["Every 4"] = every_4

    return results

if __name__ == "__main__":
    input_text = "OWETTSTATSMESTTTTLTDOWENTSMMEITOHOROMOMTDSCNTRGHTLTIAAFTLPTMETHHCOOOHLTTAITDTSIWNTPROWTOSITARTERACADHPTWFHOCSGBTARJOLOATTTHPTOORHCTTAPTARUBTACATTETASRTHOTGOETRMTAOTTMTEAPHGOLHICOTOTBTRTBTLPOOSTATOPAATOOAWSTTSHITTRTDHBEAWWRCOHTTONARAOOHHACFABWHRCTITTASBSTULLNHBEGCFHPLOMAERWTTSHTADHOHTAAALDBASRTTOOORDAAOTTTWPMDWTGTRBPSRBSTSATWOAAPWDTSISFWBACLPCWTEUAEDUEOTCOLRCHMLTTLTRDTAIOGEOTTTTASTAETTEAICWWWGATGWANTTIPTTCDSDEDTNATHNBPTUEWDOJAWTNTIASFTWMFRAATRIACTTARTTWORDDWGEAOABFNEWTTTAOTNAFPCTTASTILTTISTECTDIWTIAAWFSED"
    
    variants = clean_nulls(input_text)
    
    for name, text in variants.items():
        print(f"\n--- VARIANT: {name} ---")
        print(text[:150] + "...") # Display the beginning of each variant
