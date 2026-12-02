"""
Cryptanalysis Engine: Block Segmentation, Transposition, and Heuristic Optimization.
Implements the hypotheses:
1. Segmentation by threshold numbers (markers / delimiters).
2. Sorting segments by length (ascending / descending).
3. Sorting by marker value.
4. Simulated Annealing search for optimal permutations.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import random
import math
from data_beale import CIPHER_1, get_declaration_words
from nlp_scorer import evaluate_plaintext

def decode_numbers(numbers: list[int], words: list[str], modulo=False) -> str:
    """Decode a list of numbers using the first letters of the key-book words."""
    decoded = []
    num_words = len(words)
    
    for n in numbers:
        if n <= 0:
            continue
        idx = n - 1 # 1-based indexing
        if idx < num_words:
            word = words[idx]
            decoded.append(word[0].upper())
        elif modulo:
            # If the number exceeds the text length, try modular arithmetic
            idx_mod = (n - 1) % num_words
            decoded.append(words[idx_mod][0].upper())
        else:
            decoded.append('?')
    return "".join(decoded)

def segment_by_threshold(numbers: list[int], threshold=1000) -> list[dict]:
    """
    Split the sequence into blocks using numbers >= threshold as delimiters.
    Return a list of dictionaries containing metadata for each block.
    """
    chunks = []
    current_chunk = []
    current_delimiter = None
    
    for num in numbers:
        if num >= threshold:
            if current_chunk:
                chunks.append({
                    "data": current_chunk,
                    "delimiter": current_delimiter,
                    "length": len(current_chunk)
                })
                current_chunk = []
            current_delimiter = num
        else:
            current_chunk.append(num)
            
    if current_chunk:
        chunks.append({
            "data": current_chunk,
            "delimiter": current_delimiter,
            "length": len(current_chunk)
        })
        
    return chunks

def simulated_annealing_permutation(chunks: list[dict], words: list[str], iterations=5000, initial_temp=50.0, cooling=0.995) -> tuple[list[dict], float, str]:
    """
    Combinatorial optimization via Simulated Annealing to find the best block permutation.
    """
    current_order = list(chunks)
    
    def get_text_and_score(order):
        flattened = []
        for c in order:
            flattened.extend(c["data"])
        text = decode_numbers(flattened, words)
        eval_res = evaluate_plaintext(text)
        return text, eval_res["score"]
    
    current_text, current_score = get_text_and_score(current_order)
    best_order = list(current_order)
    best_score = current_score
    best_text = current_text
    
    temp = initial_temp
    
    for i in range(iterations):
        if len(current_order) < 2:
            break
            
        # Pick two random blocks and swap them
        a, b = random.sample(range(len(current_order)), 2)
        new_order = list(current_order)
        new_order[a], new_order[b] = new_order[b], new_order[a]
        
        new_text, new_score = get_text_and_score(new_order)
        delta = new_score - current_score
        
        # Accept if better or probabilistically according to temperature
        if delta > 0 or math.exp(delta / max(1e-5, temp)) > random.random():
            current_order = new_order
            current_score = new_score
            current_text = new_text
            
            if current_score > best_score:
                best_score = current_score
                best_order = list(current_order)
                best_text = current_text
                
        temp *= cooling
        if temp < 0.01:
            break
            
    return best_order, best_score, best_text
