struct Config {
    dict_len: u32,
    threshold: u32,
    k0: i32,
    k1: i32,
    k2: i32,
}

struct ResultItem {
    score: u32,
    k_v: array<i32, 5>,
}

@group(0) @binding(0) var<uniform> config: Config;
@group(0) @binding(1) var<storage, read> base_values: array<i32>;
@group(0) @binding(2) var<storage, read> l_map: array<u32>;
@group(0) @binding(3) var<storage, read> r_map: array<u32>;

@group(1) @binding(0) var<storage, read> letters: array<u32>; // Table of 1320 first letters

@group(2) @binding(0) var<storage, read_write> results: array<ResultItem>;
@group(2) @binding(1) var<storage, read_write> hit_count: atomic<u32>;

// English bigram probability table (simplified for GPU)
// 1 = High probability (th, he, in, er, an, re, nd, at...)
fn is_common_bigram(a: u32, b: u32) -> u32 {
    // a and b are 0-25 (a-z)
    // TH (19, 7), HE (7, 4), IN (8, 13), ER (4, 17), AN (0, 13)
    if (a == 19u && b == 7u) || (a == 7u && b == 4u) || (a == 8u && b == 13u) || (a == 4u && b == 17u) || (a == 0u && b == 13u) { return 2u; }
    if (a == 17u && b == 4u) || (a == 13u && b == 3u) || (a == 0u && b == 19u) || (a == 4u && b == 13u) || (a == 14u && b == 13u) { return 1u; }
    return 0u;
}

@compute @workgroup_size(256)
fn main_phase36(@builtin(global_invocation_id) global_id: vec3<u32>) {
    let gid = global_id.x;
    if (gid >= 148877u) { return; }

    // Generate keys k3..k7 from gid
    var k_v: array<i32, 5>;
    var temp = gid;
    for (var i = 0u; i < 5u; i++) {
        k_v[i] = i32(temp % 53u) - 26;
        temp = temp / 53u;
    }

    var current_letters: array<u32, 20>;
    var score = 0u;

    // 1. Extract the first 20 letters using symmetry and the key
    for (var i = 0u; i < 20u; i++) {
        let l_bid = l_map[i];
        let r_bid = r_map[i];
        
        var k_l = 0;
        if (l_bid == 0u) { k_l = config.k0; }
        else if (l_bid == 1u) { k_l = config.k1; }
        else if (l_bid == 2u) { k_l = config.k2; }
        else { k_l = k_v[l_bid - 3u]; }

        var k_r = 0;
        if (r_bid == 4u) { k_r = k_v[1]; } // Dynamic mapping according to k_v
        else if (r_bid == 5u) { k_r = k_v[2]; }
        else if (r_bid == 6u) { k_r = k_v[3]; }
        else { k_r = k_v[4]; }

        let val = base_values[i] + k_l - k_r;
        let word_id = u32((val - 1) % i32(config.dict_len));
        current_letters[i] = letters[word_id];
    }

    // 2. Score the linguistic quality of the 20 letters (Bigrams and Vowels)
    var vowels = 0u;
    for (var i = 0u; i < 19u; i++) {
        let a = current_letters[i];
        let b = current_letters[i+1];
        score += is_common_bigram(a, b);
        
        // Count vowels (a, e, i, o, u)
        if (a == 0u || a == 4u || a == 8u || a == 14u || a == 20u) {
            vowels++;
        }
    }

    // Penalize if vowel balance is not within a reasonable range (approx 30-45%)
    if (vowels >= 5u && vowels <= 11u) {
        score += 5u;
    }

    // 3. Save if score is promising
    if (score >= config.threshold) {
        let idx = atomicAdd(&hit_count, 1u);
        if (idx < 1000u) {
            results[idx].score = score;
            results[idx].k_v = k_v;
        }
    }
}
