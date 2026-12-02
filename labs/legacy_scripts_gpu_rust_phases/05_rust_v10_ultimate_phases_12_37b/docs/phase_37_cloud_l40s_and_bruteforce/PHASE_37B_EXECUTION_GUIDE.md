# Phase 37b - Brute Force Attack Execution Guide

## ✅ Status: READY FOR DEPLOYMENT

### System Validation
- **Local Test**: ✅ Passed (AMD RX 5700 XT)
- **Processing Speed**: ~10 batches/second (~100M combinations/sec)
- **Memory Usage**: Stable (240MB per batch)
- **Bind Group Layout**: ✅ Fixed (explicit layout)

### Attack Parameters
- **Target**: Central block (218 values) between markers 1780-1496
- **Base Key**: [99, 35, 18, 21]
- **Search Space**: ±500 per position = 1,004,006,004,001 combinations
- **Batch Size**: 10 million combinations
- **Total Batches**: 100,401

### Estimated Performance on NVIDIA L40S
Based on previous validation (100M ops in 3.8ms):
- **Processing Rate**: ~26 billion combinations/second
- **Total Time**: 1 trillion ÷ 26B = ~38 seconds of pure GPU time
- **With Overhead**: ~2-5 minutes total
- **Cost**: ~$0.15-0.30 USD

### Deployment Command
```bash
cd labs/legacy_scripts_gpu_rust_phases/05_rust_v10_ultimate_phases_12_37b
venv_beale/bin/modal run scripts/phase_37_cloud_and_bruteforce/modal_bruteforce_search.py --threshold 100
```

### Expected Output
Results will be saved to: `results/hits_bruteforce_phase37b.txt`

Format:
```
RESULT: Rank=1 Score=XXX.X Key=[A, B, C, D]
RESULT: Rank=2 Score=YYY.Y Key=[E, F, G, H]
...
```

### Threshold Recommendations
- **100**: Catch all potentially valid sequences (recommended for first run)
- **150**: More selective, fewer false positives
- **200**: Only high-confidence candidates

### Post-Execution Analysis
1. Review top 20 candidates
2. For each promising key, manually decipher first 20 words
3. Check for coherent English text
4. If found, extend to full 218-value block

### Files Involved
- **Shader**: `src/bruteforce_shader.wgsl`
- **Binary**: `src/bin/bruteforce_attack.rs`
- **Modal Script**: `scripts/phase_37_cloud_and_bruteforce/modal_bruteforce_search.py`
- **Central Block**: `data/cache/beale_cipher1_central_block.bin`

---
**Ready to execute. Awaiting user confirmation.**
