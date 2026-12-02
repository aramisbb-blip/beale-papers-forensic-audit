mod models;
mod database;
mod manifest_manager;
mod data_loader;
mod gpu_engine;

use anyhow::{Context, Result};
use database::Database;
use manifest_manager::ManifestManager;
use data_loader::DataLoader;
use gpu_engine::GpuEngine;


#[tokio::main]
async fn main() -> Result<()> {
    // 1. Load Config
    let config_content = std::fs::read_to_string("config.json")
        .context("Failed to read config.json")?;
    let config: models::AppConfig = serde_json::from_str(&config_content)
        .context("Failed to parse config.json")?;

    env_logger::Builder::from_env(env_logger::Env::default().default_filter_or(&config.logging.level)).init();
    log::info!("Starting Beale V10 Ultimate Engine...");
    log::info!("Config Loaded: Threshold={}, BatchSize={}", config.engine.threshold, config.engine.batch_size);

    let manifest_mgr = ManifestManager::load(&config.paths.manifest)?;
    manifest_mgr.summary();

    let loader = DataLoader::new(&config.paths.cache);
    let gpu = GpuEngine::new(&config).await?; // Pass config here
    log::info!("GPU Compute Engine ready.");

    let mut db = Database::new(&config.paths.database)?;
    log::info!("Database initialized at {}", config.paths.database);

    let stats = gpu.run_sweep(&manifest_mgr.manifest, &loader, &mut db)?;

    // Save Benchmark
    let bench_filename = format!("results/benchmark_{}.json", stats.timestamp.replace(":", "-"));
    let bench_json = serde_json::to_string_pretty(&stats)?;
    std::fs::write(&bench_filename, bench_json)?;
    
    log::info!("Sweep completed successfully. Stats saved to {}", bench_filename);
    log::info!("Throughput: {:.2} keys/sec", stats.throughput_keys_per_sec);

    Ok(())
}
