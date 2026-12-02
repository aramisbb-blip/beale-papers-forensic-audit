#!/usr/bin/env python3
"""
Name: gpu_decipher_v5.py
Version: 5.2.0
Description: Beale Shift Engine (QWER Protocol).
             Implements Marker Transformation Module (16 variants) and Double Marker Fusion.
"""

import sys
import socket
import json
import struct
import numpy as np
import re
import os
import threading
import time
from shared import load_config
from itertools import islice, product

try:
    import pyopencl as cl
except ImportError:
    print("Error: pyopencl not installed.")
    sys.exit(1)

class DriftGenerator(threading.Thread):
    def __init__(self, device_idx, device, base_patterns, global_total, cipher_np, markers_info, config):
        super().__init__(daemon=True)
        self.device_idx = device_idx
        self.device = device
        self.base_patterns = base_patterns
        self.global_total = global_total
        self.cipher = cipher_np
        self.markers = markers_info # List of (pos, value)
        self.config = config
        self.running = True
        self.processed_count = 0
        self.v5_2 = self.config['beale_architecture']['protocol_v5_2']

    def get_transformations(self, marker_val):
        """
        Implementation of Section 4A: QWER Transformation Suite (16 variants).
        Based on digits d1 (first) and d4 (last).
        """
        s = str(marker_val)
        if len(s) < 4: s = s.zfill(4)
        d1, d2, d3, d4 = int(s[0]), int(s[1]), int(s[2]), int(s[3])
        
        funcs = [
            d1 + d4,           # 0: Pure sum
            abs(d1 - d4),      # 1: Pure diff
            d1 * d4,           # 2: Product
            (d1 + d2) - (d3 + d4), # 3: Balance
            d1 + d2 + d3 + d4, # 4: Total sum
            (d1 * 10) + d4,    # 5: Boundary concat
            (d4 * 10) + d1,    # 6: Reverse boundary
            abs(d2 - d3),      # 7: Internal diff
            d2 + d3,           # 8: Internal sum
            (d1 + d4) * 2,     # 9: Harmonic 1
            (d1 + d4) // 2,    # 10: Harmonic 2
            d1 ^ d4,           # 11: XOR resonance
            (d1 + d4) % 26,    # 12: Alpha mod
            d1,                # 13: Lead
            d4,                # 14: Tail
            (d1+d2+d3+d4) // 4 # 15: Mean
        ]
        return funcs

    def run(self):
        try:
            ctx = cl.Context([self.device])
            queue = cl.CommandQueue(ctx)
            mf = cl.mem_flags
            
            cipher_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=self.cipher)
            
            # Load Book
            book = ["?"] * 5000
            dict_path = self.config['paths']['dictionary_file']
            import csv
            if os.path.exists(dict_path):
                with open(dict_path, 'r') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        idx = int(row.get('index', 0))
                        if idx < 5000: book[idx] = (row.get('word') or row.get('init') or "?")[0]
            book_np = np.array(book, dtype='|S1').view(np.uint8)
            book_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=book_np)

            kernel_src = """
            __kernel void beale_drift_vigenere(
                __global const int* cipher, 
                __global const int* key, 
                int k_len, 
                int start_pos,
                int end_pos,
                int seed_shift,
                __global const char* book, 
                __global char* out) 
            {
                int tid = get_global_id(0);
                int abs_pos = start_pos + tid;
                if (abs_pos >= end_pos) return;

                int k_val = key[(tid + seed_shift) % k_len];
                int idx = cipher[abs_pos] + k_val;
                out[tid] = (idx >= 0 && idx < 5000) ? book[idx] : 63;
            }
            """
            prg = cl.Program(ctx, kernel_src).build()
            knl = cl.Kernel(prg, "beale_drift_vigenere")

            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.config['network']['buffer_host'], self.config['network']['buffer_port']))
            
            init_status = {"device_id": self.device_idx, "processed": 0, "total": self.global_total, "status": "QWER Engine Ready"}
            msg = json.dumps({"type": "status", "source": "GPU", "payload": init_status}).encode('utf-8')
            sock.sendall(struct.pack('>I', len(msg)) + msg)

            key_len = self.config['vigenere_settings']['brute_force_ranges']['key_length']
            marker_positions = [m[0] for m in self.markers]
            marker_values = [m[1] for m in self.markers]
            boundaries = marker_positions + [len(self.cipher)]

            for base_key in self.base_patterns:
                if not self.running: break
                
                # V5.2 QWER Protocol: Run 16 transformations per base key
                for trans_idx in range(16):
                    block_texts = []
                    current_pos = 0
                    cumulative_seed = 0
                    
                    p_np = np.array(base_key, dtype=np.int32)
                    p_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=p_np)

                    for i, end_point in enumerate(boundaries):
                        block_len = end_point - current_pos
                        if block_len <= 0: continue
                        
                        if i > 0:
                            # Handle Double Marker Fusion (Cumulative Phase)
                            # Check if current marker is preceded by another very close marker
                            # If markers are close (e.g. within 2 positions), fuse them
                            prev_marker_pos = marker_positions[i-1]
                            current_marker_val = marker_values[i-1]
                            
                            seeds = self.get_transformations(current_marker_val)
                            seed = seeds[trans_idx]
                            
                            # Fusion Logic for Block 6 type scenarios
                            if i > 1 and (marker_positions[i-1] - marker_positions[i-2]) <= 2:
                                prev_seeds = self.get_transformations(marker_values[i-2])
                                seed += prev_seeds[trans_idx] # Harmonic fusion
                            
                            cumulative_seed += seed

                        block_out_g = cl.Buffer(ctx, mf.WRITE_ONLY, block_len)
                        
                        knl(queue, (block_len,), None, cipher_g, p_g, np.int32(key_len), 
                            np.int32(current_pos), np.int32(end_point), np.int32(cumulative_seed), 
                            book_g, block_out_g)
                        
                        res = np.empty(block_len, dtype=np.uint8)
                        cl.enqueue_copy(queue, res, block_out_g)
                        block_texts.append(res.tobytes().decode('ascii', 'ignore'))
                        current_pos = end_point + 1

                    v_count = 0
                    for seg in block_texts:
                        v_count += sum(1 for c in seg if c.lower() in 'aeiou')
                    
                    v_thresh = (self.config['gpu_settings']['vowel_threshold_pct'] / 100.0) * len(self.cipher)
                    
                    if v_count >= v_thresh:
                        payload = {
                            "key": base_key, 
                            "segments": block_texts, 
                            "architecture": "QWER_V5_2",
                            "trans_id": trans_idx,
                            "status": "Active"
                        }
                        msg = json.dumps({"type": "candidate", "source": "GPU", "payload": payload}).encode('utf-8')
                        sock.sendall(struct.pack('>I', len(msg)) + msg)

                self.processed_count += 1
                if self.processed_count % 100 == 0:
                    status = {"device_id": self.device_idx, "processed": self.processed_count, "total": self.global_total, "status": "QWER Resonating..."}
                    msg = json.dumps({"type": "status", "source": "GPU", "payload": status}).encode('utf-8')
                    sock.sendall(struct.pack('>I', len(msg)) + msg)

            # Send completion signal
            final_status = {
                "device_id": self.device_idx, 
                "processed": self.processed_count, 
                "total": self.global_total, 
                "status": "Completed"
            }
            msg = json.dumps({"type": "status", "source": "GPU", "payload": final_status}).encode('utf-8')
            sock.sendall(struct.pack('>I', len(msg)) + msg)
            
            # Send completion candidate to trigger overlay
            completion_payload = {"status": "Completed", "key": [], "segments": []}
            msg = json.dumps({"type": "candidate", "source": "GPU", "payload": completion_payload}).encode('utf-8')
            sock.sendall(struct.pack('>I', len(msg)) + msg)
            
            sock.close()
        except Exception as e:
            print(f"[GPU Error] {e}")

def main():
    config = load_config()
    with open(config['paths']['cipher_file'], 'r') as f:
        nums = [int(n) for n in re.findall(r'\d+', f.read())]
    cipher_np = np.array(nums, dtype=np.int32)
    markers = [(i, n) for i, n in enumerate(nums) if n > config['beale_architecture']['marker_threshold']]
    
    bf = config['vigenere_settings']['brute_force_ranges']
    base_list = bf['custom_list'] if bf.get('use_custom_list') else list(range(bf['range_start'], bf['range_end']+1))
    total = len(base_list)**bf['key_length']
    
    platform = cl.get_platforms()[0]
    devs = platform.get_devices()
    use_devs = config['gpu_settings'].get('devices_to_use', [0])
    
    threads = []
    for i, d_id in enumerate(use_devs):
        chunk = total // len(use_devs)
        gen = islice(product(base_list, repeat=bf['key_length']), i*chunk, (i+1)*chunk)
        t = DriftGenerator(d_id, devs[d_id], gen, total, cipher_np, markers, config)
        threads.append(t)
        t.start()
    
    try:
        while any(t.is_alive() for t in threads):
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[GPU Manager] Stopping QWER threads...")
        for t in threads: t.running = False
        time.sleep(1)

if __name__ == "__main__":
    main()
