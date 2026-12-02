fn main() {
    let cipher_str = std::fs::read_to_string("data/curated/beale_cipher1.txt").unwrap();
    let cipher: Vec<u32> = cipher_str.trim().split(',').map(|s| s.parse().unwrap()).collect();
    
    println!("Total numbers: {}", cipher.len());
    for (i, &val) in cipher.iter().enumerate() {
        if val > 1320 {
            println!("Marker found at index {}: {}", i, val);
        }
    }
}
