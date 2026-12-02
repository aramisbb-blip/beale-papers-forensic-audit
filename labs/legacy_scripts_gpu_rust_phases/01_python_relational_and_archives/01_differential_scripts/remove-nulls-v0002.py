def clean_nulls_full(input_text):
    print("[*] Starting null cleanup on the full message...")
    
    # 1. Variant: Every second letter (Even and odd positions)
    v1_a = input_text[0::2]
    v1_b = input_text[1::2]
    
    # 2. Variant: Two real, one null (Pattern: XX.XX.XX.)
    v2 = ""
    for i in range(len(input_text)):
        if (i + 1) % 3 != 0:
            v2 += input_text[i]
            
    # 3. Variant: Three real, one null (Pattern: XXX.XXX.XXX.)
    v3 = ""
    for i in range(len(input_text)):
        if (i + 1) % 4 != 0:
            v3 += input_text[i]

    # Print all results
    print("\n" + "="*60)
    print("VARIANT 1A (Every second letter - Starting at position 0)")
    print("="*60)
    print(v1_a)

    print("\n" + "="*60)
    print("VARIANT 1B (Every second letter - Starting at position 1)")
    print("="*60)
    print(v1_b)

    print("\n" + "="*60)
    print("VARIANT 2 (Two real letters, one null)")
    print("="*60)
    print(v2)

    print("\n" + "="*60)
    print("VARIANT 3 (Three real letters, one null)")
    print("="*60)
    print(v3)

if __name__ == "__main__":
    # Giant Key output (OIAUHLWTHA)
    giant_text = "OWETTSTATSMESTTTTLTDOWENTSMMEITOHOROMOMTDSCNTRGHTLTIAAFTLPTMETHHCOOOHLTTAITDTSIWNTPROWTOSITARTERACADHPTWFHOCSGBTARJOLOATTTHPTOORHCTTAPTARUBTACATTETASRTHOTGOETRMTAOTTMTEAPHGOLHICOTOTBTRTBTLPOOSTATOPAATOOAWSTTSHITTRTDHBEAWWRCOHTTONARAOOHHACFABWHRCTITTASBSTULLNHBEGCFHPLOMAERWTTSHTADHOHTAAALDBASRTTOOORDAAOTTTWPMDWTGTRBPSRBSTSATWOAAPWDTSISFWBACLPCWTEUAEDUEOTCOLRCHMLTTLTRDTAIOGEOTTTTASTAETTEAICWWWGATGWANTTIPTTCDSDEDTNATHNBPTUEWDOJAWTNTIASFTWMFRAATRIACTTARTTWORDDWGEAOABFNEWTTTAOTNAFPCTTASTILTTISTECTDIWTIAAWFSED"
    
    # Correct function call
