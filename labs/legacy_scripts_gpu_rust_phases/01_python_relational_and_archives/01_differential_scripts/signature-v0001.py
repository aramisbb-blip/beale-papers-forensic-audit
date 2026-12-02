def extract_phase8_identity(text):
    # James is in the first 15 characters of Phase 8
    critical_segment = text[:15]

    # Extract specific positions (0, 2, 13, 6...)
    # Y-I-M-B-C-W-S
    print(f"[*] Identity Segment: {critical_segment}")

    # Look for 'J' (as Y), 'M', 'S', and 'E'
    identity = {
        "JAMES (Encoded)": [critical_segment[0], critical_segment[2], critical_segment[13], critical_segment[6]],
        "PARTNER INITIALS": [critical_segment[3], critical_segment[4], critical_segment[5]],
    }

    print("\n--- IDENTITY BREAKDOWN ---")
    print(f"JAMES letters: {''.join(identity['JAMES (Encoded)'])} (Note: Y=J in this cipher)")
    print(f"Partner Initials (B-C-W): {'-'.join(identity['PARTNER INITIALS'])}")


if __name__ == "__main__":
    text_p8 = "YIMBCWSIPOZUTEMQGKPYYHHWCOBWXHFSMQOORJPFJDAMBQGGHXYUPBOVSRDZFQTIYPZIPEMEKIVCSKSXBMZBMDRIOEQJPWVDVKOT"
    extract_phase8_identity(text_p8)
