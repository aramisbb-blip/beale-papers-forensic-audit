// Beale Cipher Cracker V8.5.0 - "Fuzzy Pulse"
// High-Performance GPU-Accelerated Decipher Engine with Multiverse Search & Fuzzy Validation

mod gpu_engine;
mod web_server;
mod validator;

use anyhow::Result;
use std::fs;
use std::sync::{Arc, Mutex};

#[derive(Debug, Clone)]
pub struct CipherData {
    pub numbers: Vec<u32>,
    pub markers: Vec<(usize, u32)>,
    pub block_lengths: Vec<usize>,
}

#[derive(Debug, Clone, serde::Serialize)]
pub struct DeciperResult {
    pub block_id: usize,
    pub marker_value: u32,
    pub offset: i32,
    pub transformation_id: u32,
    pub score: f32,
    pub text: String,
    pub patterns_found: Vec<String>,
}

fn load_cipher(path: &str) -> CipherData {
    let content = fs::read_to_string(path)
        .expect("Failed to read cipher file");
    
    let numbers: Vec<u32> = content
        .replace(',', " ")
        .split_whitespace()
        .filter_map(|s| s.parse().ok())
        .collect();
    
    // Detect markers (> 1320)
    let markers: Vec<(usize, u32)> = numbers
        .iter()
        .enumerate()
        .filter(|(_, &n)| n > 1320)
        .map(|(i, &n)| (i, n))
        .collect();
    
    // Calculate block lengths
    let mut block_lengths = Vec::new();
    let mut prev = 0;
    for &(pos, _) in &markers {
        block_lengths.push(pos - prev);
        prev = pos + 1;
    }
    block_lengths.push(numbers.len() - prev);
    
    CipherData {
        numbers,
        markers,
        block_lengths,
    }
}

fn load_declaration(path: &str) -> Vec<u32> {
    let content = fs::read_to_string(path)
        .unwrap_or_else(|e| { // Capture error 'e'
            log::warn!("⚠️  Failed to load declaration file '{}': {}. Using fallback.", path, e);
            String::from("when in the course of human events it becomes necessary")
        });
    
    // Convert to first-letter indices (simplified)
    content
        .to_lowercase()
        .split_whitespace()
        .filter_map(|word| word.chars().next())
        .map(|c| c as u32)
        .collect()
}

#[tokio::main]
async fn main() -> Result<()> {
    env_logger::init();
    
    log::info!("🚀 Beale Cipher Cracker V8.5.0 - Fuzzy Pulse");
    log::info!("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
    
    // Load base data
    let cipher1 = load_cipher("data/beale_cipher1.txt"); 
    let cipher2 = load_cipher("data/beale_cipher2.txt");
    
    let declaration_doi = load_declaration("data/declaration.txt");
    let declaration_c2 = load_declaration("data/beale_cipher2_deciphered.txt");
    
    log::info!("📊 Cipher 1 loaded: {} numbers", cipher1.numbers.len());
    log::info!("📊 Cipher 2 loaded: {} numbers", cipher2.numbers.len());
    log::info!("📚 Dict DOI loaded: {} words", declaration_doi.len());
    log::info!("📚 Dict C2 loaded: {} words", declaration_c2.len());
    
    // Shared state
    let results = Arc::new(Mutex::new(Vec::new()));
    let progress = Arc::new(Mutex::new((0u64, 0u64)));
    
    // Spawn GPU with extended data
    let gpu_handle = {
        let results = Arc::clone(&results);
        let progress = Arc::clone(&progress);
        let c1 = cipher1.clone();
        let c2 = cipher2.clone();
        let d_doi = declaration_doi.clone();
        let d_c2 = declaration_c2.clone();
        
        tokio::spawn(async move {
            gpu_engine::run_gpu_search(c1, c2, d_doi, d_c2, results, progress).await
        })
    };
    
    // Run Web Server
    let web_handle = {
        let results = Arc::clone(&results);
        let progress = Arc::clone(&progress);
        
        tokio::spawn(async move {
            web_server::run_web_server(results, progress).await
        })
    };
    
    // Wait for completion
    tokio::select! {
        _ = gpu_handle => log::info!("GPU engine finished"),
        _ = web_handle => log::info!("Web server stopped"),
    }
    
    // Save results
    let final_results = results.lock().unwrap();
    if !final_results.is_empty() {
        let json = serde_json::to_string_pretty(&*final_results)?;
        
        let now = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_secs();
        let archive_dir = "data/results_archive";
        fs::create_dir_all(archive_dir)?;
        let filename = format!("{}/results_{}.json", archive_dir, now);
        
        fs::write(&filename, &json)?;
        fs::write("data/results.json", json)?; // Also keep latest in data/
        
        // Count structural and keyword hits
        let structural_hits = final_results.iter()
            .filter(|r| r.patterns_found.iter().any(|p| p.starts_with("[NUM") || p.starts_with("[GEO-REF")))
            .count();
            
        let keyword_hits = final_results.iter()
            .filter(|r| r.patterns_found.iter().any(|p| p.starts_with("[NOUN") || p.starts_with("[COORD") || p.starts_with("[LANDMARK") || p.starts_with("[DIR") || p.starts_with("[PERSON") || p.starts_with("[ACT")))
            .count();
        
        log::info!("✅ Results saved to {} and data/results.json ({} raw hits)", filename, final_results.len());
        
        if structural_hits > 0 {
            log::info!("🎉 FOUND {} STRUCTURAL MATCHES (Phrases like 'ten feet', 'mountain north')! CHECK JSON!", structural_hits);
        }
        if keyword_hits > 0 {
            log::info!("💎 FOUND {} KEYWORD MATCHES (Target words found)! CHECK JSON!", keyword_hits);
        }
        
        if structural_hits == 0 && keyword_hits == 0 {
            log::warn!("⚠️  No meaningful English found (structural or keywords) in raw hits.");
        }
    } else {
        log::warn!("⚠️  No raw statistical hits found.");
    }
    
    Ok(())
}
