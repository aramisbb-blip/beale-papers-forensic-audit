use std::fs;
use std::path::Path;
use anyhow::{Context, Result};
use crate::models::Manifest;

pub struct ManifestManager {
    pub manifest: Manifest,
}

impl ManifestManager {
    pub fn load<P: AsRef<Path>>(path: P) -> Result<Self> {
        let content = fs::read_to_string(&path)
            .with_context(|| format!("Failed to read manifest file at {:?}", path.as_ref()))?;
        
        let manifest: Manifest = serde_json::from_str(&content)
            .context("Failed to parse manifest JSON")?;

        Ok(Self { manifest })
    }

    pub fn summary(&self) {
        println!("--- Beale V10 Manifest Summary ---");
        println!("Project: {}", self.manifest.project);
        println!("Version: {}", self.manifest.version);
        println!("Ciphers: {}", self.manifest.ciphers.len());
        println!("Dictionaries: {}", self.manifest.dictionaries.len());
        println!("Key Lists: {}", self.manifest.keys.len());
        println!("----------------------------------");
    }
}
