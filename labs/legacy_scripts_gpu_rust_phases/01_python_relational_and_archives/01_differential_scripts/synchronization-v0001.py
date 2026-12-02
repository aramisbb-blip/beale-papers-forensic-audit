import csv
import os


def load_dictionary(dict_path):
    letter_dict = {}
    if os.path.exists(dict_path):
        with open(dict_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                letter_dict[int(row['index'])] = row['init'].upper()
    return letter_dict


def analyze_coherence(text, keywords):
    score = 0
    found = []
    for word in keywords:
        if word in text:
            score += len(word)  # Higher weight for longer words
            found.append(word)
    return score, found


def synchronization_scan(doc_file, dict_file):
    letter_dict = load_dictionary(dict_file)

    with open(doc_file, 'r') as f:
        raw = f.read().replace(',', ' ').replace('\n', ' ')
        original_nums = [int(n) for n in raw.split() if n.strip().isdigit()]

    # Your 10-number Master Key
    key = [1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906]
    clean_nums = [n for n in original_nums if n <= 1320]

    # Extended list of keywords (Beale Dictionary)
    vocabulary = [
        "WILLIAM", "MILLER", "BEALE", "SAMUEL", "JAMES", "COLE",  # Names
        "BEDFORD", "LYNCHBURG", "RICHMOND", "VIRGINIA", "BUFORD",  # Places
        "GOLD", "SILVER", "IRON", "POT", "VAULT", "CAVE", "DIRT", "ROCK",  # Treasure
        "NORTH", "SOUTH", "EAST", "WEST", "FEET", "MILES", "CREEK", "ROAD",  # Directions
        "BURIED", "DEPOSITED", "EXCAVATION", "HUNDRED", "THOUSAND", "WEIGHT",  # Action
    ]

    best_score = -1
    best_text = ""
    best_offset = 0

    print(f"[*] Analyzing {len(clean_nums)} numbers with {len(key)} key variants...")

    # Test all 10 possible starting points of the key
    for offset in range(len(key)):
        result = []
        for i, n in enumerate(clean_nums):
            # Rotate key according to offset
            seed = key[(i + offset) % len(key)]

            value = n - seed
            while value < 1: value += 1320
            while value > 1320: value -= 1320

            result.append(letter_dict.get(value, "?"))

        generated_text = "".join(result)
        points, findings = analyze_coherence(generated_text, vocabulary)

        print(f"Offset {offset}: {points} pts | Findings: {', '.join(findings[:5])}...")

        if points > best_score:
            best_score = points
            best_text = generated_text
            best_offset = offset

    print("\n" + "=" * 40)
    print(f" WINNER: OFFSET {best_offset} (Score: {best_score})")
    print("=" * 40)
    print(best_text)

    with open("best_synchronized_result.txt", "w") as f:
        f.write(best_text)


if __name__ == "__main__":
    synchronization_scan("beale_cipher1.txt", "dictionary_words_v2.csv")
