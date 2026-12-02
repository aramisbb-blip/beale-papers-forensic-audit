import re

def flexible_name_searcher(text):
    # Names from saved records
    names = ["SAMUEL", "JAMES", "WILLIAM", "COLE", "MILLER", "BEALE"]
    
    print("[*] Searching for traces of the partners in Phase 8...")
    
    for name in names:
        # Build a pattern allowing arbitrary letters between each letter of the name
        # Example: C.O.L.E
        pattern = ".*".join(list(name))
        if re.search(pattern, text):
            print(f"[!!!] TRACE DETECTED: The name {name} is encoded in this sequence.")

if __name__ == "__main__":
    text_f8 = "YIMBCWSIPOZUTEMQGKPYYHHWCOBWXHFSMQOORJPFJDAMBQGGHXYUPBOVSRDZFQTIYPZIPEMEKIVCSKSXBMZBMDRIOEQJPWVDVKOT"
    flexible_name_searcher(text_f8)
