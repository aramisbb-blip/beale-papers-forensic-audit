use std::fs;
use std::path::Path;
use anyhow::{Context, Result};
use crate::models::{Manifest, CipherInfo, DictionaryInfo, KeyInfo};

pub struct BinaryAsset {
    pub id: String,
    pub data: Vec<u8>,
}

pub struct DataLoader {
    pub cache_dir: String,
}

impl DataLoader {
    pub fn new(cache_dir: &str) -> Self {
        Self {
            cache_dir: cache_dir.to_string(),
        }
    }

    pub fn load_cipher(&self, info: &CipherInfo) -> Result<Vec<u32>> {
        // Source: curated/filename.txt -> Cache: curated/filename.bin
        let bin_path = Path::new(&self.cache_dir)
            .join(info.source_file.replace(".txt", ".bin"));
        
        let bytes = fs::read(&bin_path)
            .with_context(|| format!("Failed to read binary cipher at {:?}", bin_path))?;
        
        let u32_data: Vec<u32> = bytes
            .chunks_exact(4)
            .map(|chunk| u32::from_le_bytes(chunk.try_into().unwrap()))
            .collect();
            
        Ok(u32_data)
    }

    pub fn load_dict_blob(&self, info: &DictionaryInfo) -> Result<Vec<u8>> {
        // Source: dictionaries/name.txt -> Cache: dictionaries/name_blob.bin
        let name = info.source_file.replace(".txt", "");
        let blob_path = Path::new(&self.cache_dir).join(format!("{}_blob.bin", name));
        fs::read(&blob_path).with_context(|| format!("Failed to read dict blob at {:?}", blob_path))
    }

    pub fn load_dict_offsets(&self, info: &DictionaryInfo) -> Result<Vec<u32>> {
        // Source: dictionaries/name.txt -> Cache: dictionaries/name_offsets.bin
        let name = info.source_file.replace(".txt", "");
        let off_path = Path::new(&self.cache_dir).join(format!("{}_offsets.bin", name));
        let bytes = fs::read(&off_path).with_context(|| format!("Failed to read dict offsets at {:?}", off_path))?;
        
        Ok(bytes.chunks_exact(4)
            .map(|chunk| u32::from_le_bytes(chunk.try_into().unwrap()))
            .collect())
    }

    pub fn load_key_list(&self, info: &KeyInfo) -> Result<Vec<u8>> {
        // Source: keys/cat/name.txt -> Cache: keys/cat/name_keys.bin
        let bin_path = Path::new(&self.cache_dir)
            .join(info.source_file.replace(".txt", "_keys.bin"));
        fs::read(&bin_path).with_context(|| format!("Failed to read binary keys at {:?}", bin_path))
    }
}
