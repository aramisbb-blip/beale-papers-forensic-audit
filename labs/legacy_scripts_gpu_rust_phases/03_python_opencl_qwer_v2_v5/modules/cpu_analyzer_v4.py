#!/usr/bin/env python3
"""
Name: cpu_analyzer_v4.py
Version: 4.4.0
Description: Advanced BSRAA Analyzer. Configurable storage and terminal logging.
             1. Filter-based, 2. File rotation by size, 3. Density-tiered files.
"""

import socket
import json
import time
import struct
import os
import csv
import re
from datetime import datetime
from shared import load_config

class Analyzer:
    def __init__(self):
        self.config = load_config()
        self.host = self.config['network']['buffer_host']
        self.port = self.config['network']['buffer_port']
        self.out_dir = self.config['paths'].get('output_dir', 'results/')
        self.arch = self.config.get('beale_architecture', {})
        self.opt = self.arch.get('storage_optimization', {})
        os.makedirs(self.out_dir, exist_ok=True)
        
        # Mode-specific initialization
        self.mode = self.opt.get('mode', 1)
        self.current_part = 1
        self.base_filename = f"hits_v4_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.getpid()}"
        self.results_file = os.path.join(self.out_dir, f"{self.base_filename}.csv")
        
        # Tiered files for Mode 3
        self.tier_files = {
            "low": os.path.join(self.out_dir, f"{self.base_filename}_low.csv"),
            "mid": os.path.join(self.out_dir, f"{self.base_filename}_mid.csv"),
            "high": os.path.join(self.out_dir, f"{self.base_filename}_high.csv")
        }
        
        self.init_files()
        self.keywords = set(self.config.get('analyzer_settings', {}).get('keywords', []))
        self.running = True

    def init_files(self):
        header = ['timestamp', 'key', 'density_score', 'best_block_id', 'words_found', 'text_content']
        if self.mode == 3:
            for fpath in self.tier_files.values():
                with open(fpath, 'w', newline='') as f:
                    csv.writer(f).writerow(header)
        else:
            with open(self.results_file, 'w', newline='') as f:
                csv.writer(f).writerow(header)

    def get_tier_file(self, density):
        tiers = self.opt.get('density_tiers', {"low_threshold": 5, "high_threshold": 15})
        if density < tiers['low_threshold']:
            return self.tier_files['low']
        elif density < tiers['high_threshold']:
            return self.tier_files['mid']
        else:
            return self.tier_files['high']

    def check_rotation(self):
        if self.mode != 2: return
        max_size = self.opt.get('max_file_size_mb', 50) * 1024 * 1024
        if os.path.exists(self.results_file) and os.path.getsize(self.results_file) > max_size:
            self.current_part += 1
            self.results_file = os.path.join(self.out_dir, f"{self.base_filename}_p{self.current_part}.csv")
            header = ['timestamp', 'key', 'density_score', 'best_block_id', 'words_found', 'text_content']
            with open(self.results_file, 'w', newline='') as f:
                csv.writer(f).writerow(header)

    def save_hit(self, cand, density, best_block, words, segments):
        save_full = self.opt.get('save_full_text', False)
        text_to_save = cand['text'] if save_full else segments[best_block]
        row = [datetime.now().isoformat(), cand['key'], density, best_block, "|".join(words), text_to_save.strip()]

        if self.mode == 3:
            target_file = self.get_tier_file(density)
            with open(target_file, 'a', newline='') as f:
                csv.writer(f).writerow(row)
        else:
            self.check_rotation()
            with open(self.results_file, 'a', newline='') as f:
                csv.writer(f).writerow(row)

    def connect_buffer(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect((self.host, self.port))
        return s

    def analyze_segmented(self, segments):
        total_density = 0
        block_scores = []
        all_found = set()
        mult = self.arch.get('density_multiplier', 5.0)
        
        for seg in segments:
            seg_lower = seg.lower()
            found_in_seg = [k for k in self.keywords if k in seg_lower]
            score = len(found_in_seg)
            if score >= 2: score *= mult
            block_scores.append(score)
            all_found.update(found_in_seg)
            total_density += score
            
        best_block_idx = block_scores.index(max(block_scores)) if block_scores else 0
        return total_density, best_block_idx, list(all_found)

    def run(self):
        processed = 0
        log_conf = self.arch.get('terminal_logging', {})
        if log_conf.get('show_analyzer_hits', True):
            print(f"[Analyzer V4.4] System: BSRAA | Output: {self.results_file} | BSRAA active")
        
        while self.running:
            try:
                sock = self.connect_buffer()
                msg = json.dumps({
                    "type": "status", "source": "Analyzer", 
                    "payload": {"analyzer_id": os.getpid(), "processed": processed, "active_count": 1, "version": "4.3.0"}
                }).encode('utf-8')
                sock.sendall(struct.pack('>I', len(msg)) + msg)

                req = json.dumps({"type": "get_job", "source": "Analyzer"}).encode('utf-8')
                sock.sendall(struct.pack('>I', len(req)) + req)
                
                header = sock.recv(4)
                if not header: 
                    sock.close()
                    continue
                length = struct.unpack('>I', header)[0]
                resp_data = b''
                while len(resp_data) < length:
                    packet = sock.recv(length - len(resp_data))
                    if not packet: break
                    resp_data += packet
                
                resp = json.loads(resp_data.decode('utf-8'))
                if resp['type'] == 'job':
                    cand = resp['payload']
                    segments = cand.get('segments', [cand['text']])
                    density, best_block, words = self.analyze_segmented(segments)
                    
                    min_density = self.opt.get('min_density_hit', 5)
                    min_words = self.opt.get('min_unique_words_hit', 3)

                    if density >= min_density or len(words) >= min_words:
                        log_conf = self.arch.get('terminal_logging', {})
                        if log_conf.get('show_analyzer_hits', True):
                            print(f"\n[V4.4 HIT] Key: {cand['key']} | Density: {density} | Words: {words}")
                        self.save_hit(cand, density, best_block, words, segments)
                        
                        report = json.dumps({
                            "type": "analysis_result", "source": "Analyzer", "payload": {"found_words": words}
                        }).encode('utf-8')
                        sock.sendall(struct.pack('>I', len(report)) + report)
                    
                    processed += 1
                else:
                    if resp.get('status') == "SHUTDOWN": self.running = False
                    else: time.sleep(1)
                sock.close()
            except Exception: time.sleep(2)

if __name__ == "__main__":
    Analyzer().run()
