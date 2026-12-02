#!/usr/bin/env python3
"""
Name: cpu_analyzer_v5.py
Version: 5.2.1
Description: Beale Scorer (QWER Protocol).
             Implements Proximity Clustering and Coherence Window Validation.
             Now tracks 'Best Hits' for Dashboard telemetry.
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

class BealeAnalyzerV5:
    def __init__(self):
        self.config = load_config()
        self.v5 = self.config['beale_architecture']['protocol_v5']
        self.v5_2 = self.config['beale_architecture'].get('protocol_v5_2', {})
        self.out_dir = self.config['paths'].get('output_dir', 'results/')
        os.makedirs(self.out_dir, exist_ok=True)
        
        self.results_file = os.path.join(self.out_dir, f"v5_drift_hits_{os.getpid()}.csv")
        self.init_csv()
        
        self.keywords = set(self.config['analyzer_settings']['keywords'])
        self.num_keywords = set(self.v5['structural_validation']['numeric_keywords'])
        self.unit_keywords = set(self.v5['structural_validation']['unit_keywords'])
        
        self.hits_found = 0
        self.word_freq = {}
        self.best_hits_local = [] # Top 5 local hits to report
        self.running = True
        
        # QWER Settings
        self.proximity_window = self.v5_2.get('proximity_window_chars', 20)
        self.vowel_anchor = self.config['beale_architecture'].get('anchor_code', 95)

    def init_csv(self):
        with open(self.results_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'key', 'structure_hit', 'proximity_hits', 'density', 'text'])

    def validate_qwer(self, text):
        text_lower = text.lower()
        words = text_lower.split()
        
        found_structure = []
        for i in range(len(words) - 1):
            if words[i] in self.num_keywords and words[i+1] in self.unit_keywords:
                found_structure.append(f"{words[i]} {words[i+1]}")
            elif i < len(words) - 2 and words[i] in self.num_keywords and words[i+2] in self.unit_keywords:
                found_structure.append(f"{words[i]} {words[i+2]}")

        proximity_hits = []
        kw_indices = []
        for k in self.keywords:
            for m in re.finditer(rf"\b{k}\b", text_lower):
                kw_indices.append((m.start(), k))
        
        kw_indices.sort()
        for i in range(len(kw_indices) - 1):
            dist = kw_indices[i+1][0] - kw_indices[i][0]
            if dist <= self.proximity_window:
                proximity_hits.append(f"{kw_indices[i][1]}<->{kw_indices[i+1][1]}")

        return found_structure, proximity_hits

    def report_status(self, sock):
        try:
            top_freq = dict(sorted(self.word_freq.items(), key=lambda x: x[1], reverse=True)[:20])
            status = {
                "pid": os.getpid(),
                "hits": self.hits_found,
                "freq": top_freq,
                "best_hits": self.best_hits_local
            }
            msg = json.dumps({"type": "status", "source": "Analyzer", "payload": status}).encode('utf-8')
            sock.sendall(struct.pack('>I', len(msg)) + msg)
        except: pass

    def run(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.connect((self.config['network']['buffer_host'], self.config['network']['buffer_port']))
            print(f"[Scorer V5.2.1] QWER Coherence Engine Active (PID: {os.getpid()})")
            
            while self.running:
                try:
                    self.report_status(sock)
                    
                    req = json.dumps({"type": "get_job"}).encode('utf-8')
                    sock.sendall(struct.pack('>I', len(req)) + req)
                    
                    header = sock.recv(4)
                    if not header: break
                    length = struct.unpack('>I', header)[0]
                    resp = json.loads(sock.recv(length).decode('utf-8'))
                    
                    if resp['type'] == 'job':
                        cand = resp['payload']
                        segments = cand.get('segments', [])
                        
                        full_struct_hits = []
                        full_prox_hits = []
                        max_density = 0
                        best_txt = ""
                        
                        for seg in segments:
                            seg_lower = seg.lower()
                            s_hits, p_hits = self.validate_qwer(seg)
                            full_struct_hits.extend(s_hits)
                            full_prox_hits.extend(p_hits)
                            
                            density = len([k for k in self.keywords if k in seg_lower])
                            if density > max_density:
                                max_density = density
                                best_txt = seg
                            
                            for k in self.keywords:
                                if k in seg_lower:
                                    self.word_freq[k] = self.word_freq.get(k, 0) + 1

                        if full_struct_hits or full_prox_hits or max_density > 3:
                            self.hits_found += 1
                            # Score calculation: Importance
                            score = (max_density * 2) + (len(full_struct_hits) * 10) + (len(full_prox_hits) * 5)
                            
                            hit_data = {
                                "score": score,
                                "key": f"T{cand.get('trans_id', 0)}:{cand['key']}",
                                "desc": "|".join(full_struct_hits) if full_struct_hits else "High Density",
                                "time": datetime.now().strftime("%H:%M:%S")
                            }
                            
                            # Update local best
                            self.best_hits_local.append(hit_data)
                            self.best_hits_local = sorted(self.best_hits_local, key=lambda x: x['score'], reverse=True)[:5]
                            
                            with open(self.results_file, 'a', newline='') as f:
                                csv.writer(f).writerow([
                                    datetime.now().isoformat(),
                                    hit_data['key'],
                                    "|".join(full_struct_hits),
                                    "|".join(full_prox_hits),
                                    max_density,
                                    best_txt.strip()
                                ])
                    else:
                        time.sleep(1)
                except KeyboardInterrupt:
                    break
                except Exception:
                    time.sleep(2)
        finally:
            sock.close()

if __name__ == "__main__":
    BealeAnalyzerV5().run()
