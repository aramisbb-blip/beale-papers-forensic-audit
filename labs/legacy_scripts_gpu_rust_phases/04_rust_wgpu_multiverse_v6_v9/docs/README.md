# Beale Cipher Cracker V8.5.0 - "Fuzzy Pulse"
Built with Rust + wgpu

High-performance GPU-accelerated decipher engine implementing the **Multiverse Search Architecture** and **Fuzzy Pulse (Hamming-1)** validation for the Beale Papers Cipher #1.

## 🚀 Features (V8.5.0)

- **Fuzzy Matching**: CPU detects words with 1-character difference (Hamming distance 1).
- **Multiverse Architecture**: 7-Pass search including Cyclic, Cross-Cipher (C1+C2), and Marker Explosion.
- **The Sniper Filter**: Extreme noise suppression with digram detection (`th`, `he`, `in`, `er`, `an`, `nd`, `ed`, `ou`) and garbage penalty.
- **Native GPU Acceleration**: Uses `wgpu` for cross-platform GPU compute (Vulkan/Metal/DX12).
- **Semantic Dictionary**: 200+ specialized Beale keywords (Lynchburg, Beale, Santa Fe, excavated...).
- **Modern Web Dashboard**: Real-time monitoring via WebSocket (http://localhost:8080).
- **Async Architecture**: Tokio-based for efficient resource management.

## 📊 Architecture

```
┌─────────────────────────┐
│       main.rs           │  Orchestrator (Tokio)
└───────────┬─────────────┘
            │
   ┌────────┴────────┬──────────────┐
   │                 │              │
┌──▼──────────┐  ┌──▼──────────┐  ┌──▼──────────┐
│ GPU Engine  │  │ CPU Analyzer│  │ Web Server  │
│ (wgpu)      │  │ (Fuzzy V8.5)│  │ (Axum)      │
└──┬──────────┘  └──┬──────────┘  └──┬──────────┘
   │                │                │
┌──▼────────────┐┌──▼──────────┐  ┌──▼──────────┐
│ shader.wgsl   ││validator.rs │  │WebSocket   │
│ (Multiverse)  ││(Semantic)   │  │Dashboard   │
└───────────────┘└─────────────┘  └─────────────┘
```

## 🎯 Quick Start

### 1. Prerequisites

```bash
# Rust (latest stable)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Vulkan drivers (for Linux/AMD/Intel/Nvidia)
sudo apt install mesa-vulkan-drivers vulkan-tools
```

### 2. Data Files

Ensure these files exist in `../data/`:
- `beale_cipher1.txt` - The 520 numbers.
- `declaration.txt` - Declaration of Independence (or custom dictionary source).

### 3. Build & Run

```bash
# Quick launch (recommended)
./launch.sh

# Or manually:
cargo run --release
```

### 4. Access Dashboard

Open your browser to: **http://localhost:8080**

The web interface differentiates between:
- 🎉 **Structural Matches**: High-confidence phrases (e.g., "ten feet").
- 💎 **Keyword Matches**: Isolated high-value terms (e.g., "gold", "silver").
- **~** (Tilde prefix): Fuzzy matches with 1-char difference.

## 🎨 Web Dashboard Features

- **Real-time Engine Stats**: Processed combinations across 7 Multiverse passes.
- **Heatmap Triage**: Top 10 hits sorted by linguistic density.
- **Live Patterns**: Detection of `[NUM+UNIT]`, `[GEO-REF]`, and `[ACT]`.
- **Auto-reconnect**: WebSocket handles connection drops gracefully.

## ⚙️ Configuration

### Adjust Sniper Threshold
Edit `src/shader.wgsl` (Line 378):
```wgsl
if score >= 180.0 { // Default for Fuzzy Pulse
```

### Modify Dictionary
Update `src/validator.rs` within the `initialize_dictionary` function to add new keywords or categories.

## 📤 Output Format

Results are saved to `results.json`:

```json
[
  {
    "block_id": 3,
    "offset": -87,
    "score": 245.2,
    "text": "ten ~feut north of marked oak tree...",
    "patterns_found": [
      "[NUM+UNIT] ten ~feet",
      "[GEO-REF] oak north"
    ]
  }
]
```

## 🔥 Performance

Expected throughput on modern hardware (e.g., RTX 3080 / RX 7900):
- **~75M combinations/second**
- **Total Multiverse (750M combos): ~10 seconds**
- **Memory**: ~500MB GPU VRAM, ~150MB RAM

## 🐛 Troubleshooting

### GPU Not Detected
Run `vulkaninfo | grep deviceName`. If empty, install appropriate drivers.

### Out of Memory
Reduce `WORKGROUP_SIZE` in `src/shader.wgsl` or split the search space by narrowing the offset range in `main.rs`.

## 📝 Version History

### v8.5.0 (Current) - "Fuzzy Pulse"
- Integration of Hamming-1 wildcard matching.
- Adjusted sniper threshold for near-miss capture.

### v8.3.x - "The Sniper"
- Garbage indices penalty and ultimate 400.0 threshold.
- Standardization of result buffers.

### v8.1.x - "The Multiverse"
- 7-Pass architecture (Cyclic, Cross-Cipher, Explosion).
- Massive search space expansion to 750M combinations.

### v6.0.0 - "Rust Rewrite"
- Initial transition from Python to Rust + wgpu.

## 📜 License
Research use only. Beale Papers Investigation Suite.
