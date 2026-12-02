use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct Manifest {
    pub project: String,
    pub version: String,
    pub last_updated: String,
    pub ciphers: Vec<CipherInfo>,
    pub dictionaries: Vec<DictionaryInfo>,
    pub keys: Vec<KeyInfo>,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct CipherInfo {
    pub id: String,
    pub source_file: String,
    pub description: String,
    pub checksum: String,
    pub size_bytes: u64,
    #[serde(default)]
    pub start_index_in_original: Option<u32>,
    #[serde(default)]
    pub start_markers: Option<Vec<u32>>,
    pub status: String,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct DictionaryInfo {
    pub id: String,
    pub source_file: String,
    pub r#type: String,
    pub description: String,
    pub checksum: String,
    pub word_count: u32,
    pub status: String,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct KeyInfo {
    pub id: String,
    pub source_file: String,
    pub category: String,
    pub checksum: String,
    pub key_count: u32,
    pub status: String,
}

pub struct Evidence {
    pub word: String,
    pub start: usize,
    pub end: usize,
    pub is_overlap: bool,
}

pub struct Hit {
    pub key_id: String,
    pub cipher_block: String,
    pub algorithm: String,
    pub score: f32,
    pub witness_count: u32,
    pub full_text: String,
    pub evidence: Vec<Evidence>,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct AppConfig {
    pub engine: EngineConfig,
    pub paths: PathsConfig,
    pub logging: LoggingConfig,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct EngineConfig {
    pub threshold: f32,
    pub batch_size: u32,
    pub workgroup_size: u32,
    pub reset_threshold: u32,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct PathsConfig {
    pub manifest: String,
    pub cache: String,
    pub database: String,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct LoggingConfig {
    pub level: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct BenchmarkStats {
    pub timestamp: String,
    pub duration_seconds: f64,
    pub total_keys_processed: u64,
    pub total_combinations_tested: u64,
    pub total_hits_found: u64,
    pub throughput_keys_per_sec: f64,
    pub config: AppConfig,
}
