def validate_numeric_density(text_f8):
    numbers = ["TWO", "THREE", "FOUR", "SIX"]
    print("[*] Validating letter density to determine actual depth...")
    
    for num in numbers:
        count = 0
        for letter in num:
            count += text_f8.count(letter)
        print(f" -> Density of '{num}': {count} occurrences.")

if __name__ == "__main__":
    text_f8 = "YIMBCWSIPOZUTEMQGKPYYHHWCOBWXHFSMQOORJPFJDAMBQGGHXYUPBOVSRDZFQTIYPZIPEMEKIVCSKSXBMZBMDRIOEQJPWVDVKOT"
    validate_numeric_density(text_f8)
