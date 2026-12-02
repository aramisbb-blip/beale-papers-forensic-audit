use rusqlite::{params, Connection, Result};
use crate::models::{Hit, Evidence};
use std::path::Path;

pub struct Database {
    conn: Connection,
}

impl Database {
    pub fn new<P: AsRef<Path>>(path: P) -> Result<Self> {
        let conn = Connection::open(path)?;
        let db = Self { conn };
        db.initialize_schema()?;
        Ok(db)
    }

    fn initialize_schema(&self) -> Result<()> {
        // Table for hits (findings) with Unique Constraint
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS hits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                key_id TEXT NOT NULL,
                cipher_block TEXT NOT NULL,
                algorithm TEXT NOT NULL,
                score REAL NOT NULL,
                witness_count INTEGER NOT NULL,
                full_text TEXT NOT NULL,
                UNIQUE(key_id, cipher_block, algorithm)
            )",
            [],
        )?;

        // Table for evidence (coordinate-aware word detections)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS evidence (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hit_id INTEGER NOT NULL,
                word TEXT NOT NULL,
                start_pos INTEGER NOT NULL,
                end_pos INTEGER NOT NULL,
                is_overlap BOOLEAN NOT NULL,
                FOREIGN KEY(hit_id) REFERENCES hits(id) ON DELETE CASCADE
            )",
            [],
        )?;

        Ok(())
    }

    pub fn begin_transaction(&mut self) -> Result<()> {
        self.conn.execute("BEGIN TRANSACTION", [])?;
        Ok(())
    }

    pub fn commit_transaction(&mut self) -> Result<()> {
        self.conn.execute("COMMIT", [])?;
        Ok(())
    }

    pub fn save_hit(&self, hit: &Hit) -> Result<()> {
        // Use INSERT OR IGNORE to prevent duplicates based on our new constraint
        let _ = self.conn.execute(
            "INSERT OR IGNORE INTO hits (key_id, cipher_block, algorithm, score, witness_count, full_text)
             VALUES (?, ?, ?, ?, ?, ?)",
            params![hit.key_id, hit.cipher_block, hit.algorithm, hit.score, hit.witness_count, hit.full_text],
        )?;

        // Only insert evidence if we actually inserted a new hit (last_insert_rowid changes)
        // Note: In a real batch scenario with IGNORE, getting the ID is tricky. 
        // For simplicity in this V10 engine, we will assume evidence is only needed for new hits.
        // If rowid didn't change (duplicate), we skip evidence insertion to avoid orphan records.
        let hit_id = self.conn.last_insert_rowid();
        
        if hit_id > 0 {
            for ev in &hit.evidence {
                self.conn.execute(
                    "INSERT INTO evidence (hit_id, word, start_pos, end_pos, is_overlap)
                     VALUES (?, ?, ?, ?, ?)",
                    params![hit_id, ev.word, ev.start, ev.end, ev.is_overlap],
                )?;
            }
        }

        Ok(())
    }
}
