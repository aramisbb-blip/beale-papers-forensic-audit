#!/usr/bin/env python3
"""
Name: buffer_server_v5.py
Version: 5.2.1
Description: Beale Sync Engine (QWER Protocol). Orchestrates Marker Transformation Pipeline.
             Aggregates 'Top 10 Resonances' for Dashboard.
"""

import socket
import threading
import json
import time
import struct
from datetime import datetime
from shared import load_config
from collections import deque

class SyncEngineV5:
    def __init__(self):
        self.config = load_config()
        self.host = self.config['network']['buffer_host']
        self.port = self.config['network']['buffer_port']
        self.max_queue = self.config['buffer_settings']['max_queue_size']
        
        self.candidate_queue = deque(maxlen=self.max_queue)
        self.start_time_raw = datetime.now()
        self.start_time_str = self.start_time_raw.strftime("%H:%M:%S")
        self.active_analyzers = {}
        self.global_top_hits = [] # Top 10 hits across all analyzers
        
        self.module_status = {
            "GPU": {"processed": 0, "total": 1, "status": "Initializing QWER..."},
            "Analyzer": {
                "active_count": 0, 
                "hits": 0, 
                "word_frequencies": {},
                "top_hits": []
            },
            "Buffer": {
                "status": "Sync v5.2.1 (QWER) Active", 
                "queue_size": 0,
                "max_size": self.max_queue,
                "utilization": 0,
                "elapsed": "00:00:00",
                "start_time": self.start_time_str,
                "decipher_finished": False
            }
        }
        self.decipher_finished = False
        self.lock = threading.Lock()
        self.running = True

    def process_message(self, msg, conn):
        msg_type = msg.get('type')
        payload = msg.get('payload', {})
        source = msg.get('source', 'Unknown')
        
        with self.lock:
            if msg_type == 'status':
                if source == 'Analyzer':
                    pid = payload.get('pid', 'unknown')
                    self.active_analyzers[pid] = {
                        "last_seen": time.time(),
                        "hits": payload.get('hits', 0),
                        "freq": payload.get('freq', {}),
                        "best_hits": payload.get('best_hits', [])
                    }
                    now = time.time()
                    self.active_analyzers = {p: s for p, s in self.active_analyzers.items() if now - s['last_seen'] < 20}
                    
                    total_hits = sum(s['hits'] for s in self.active_analyzers.values())
                    agg_freq = {}
                    
                    # Aggregate Best Hits from all analyzers
                    all_best = []
                    for s in self.active_analyzers.values():
                        all_best.extend(s['best_hits'])
                        for w, c in s['freq'].items():
                            agg_freq[w] = agg_freq.get(w, 0) + c
                    
                    # Deduplicate by Key + Score and sort
                    final_top = {}
                    for h in all_best:
                        key = h['key']
                        if key not in final_top or h['score'] > final_top[key]['score']:
                            final_top[key] = h
                    
                    self.global_top_hits = sorted(final_top.values(), key=lambda x: x['score'], reverse=True)[:10]
                    
                    self.module_status["Analyzer"].update({
                        "active_count": len(self.active_analyzers),
                        "hits": total_hits,
                        "word_frequencies": agg_freq,
                        "top_hits": self.global_top_hits
                    })
                    if "GPU" in self.module_status:
                        self.module_status["GPU"]["matches"] = total_hits
                else:
                    self.module_status[source] = payload
            
            elif msg_type == 'candidate':
                self.candidate_queue.append(payload)
                if payload.get('status') == 'Completed':
                    self.decipher_finished = True
                    self.module_status["Buffer"]["decipher_finished"] = True
            
            elif msg_type == 'get_job':
                if self.candidate_queue:
                    job = self.candidate_queue.popleft()
                    res = json.dumps({"type": "job", "payload": job}).encode('utf-8')
                    conn.sendall(struct.pack('>I', len(res)) + res)
                else:
                    conn.sendall(struct.pack('>I', 7) + b'{"type":"no_job"}')
            
            elif msg_type == 'get_state':
                if not self.decipher_finished:
                    diff = datetime.now() - self.start_time_raw
                    self.module_status["Buffer"]["elapsed"] = str(diff).split('.')[0]
                
                size = len(self.candidate_queue)
                self.module_status["Buffer"]["queue_size"] = size
                self.module_status["Buffer"]["utilization"] = int((size / self.max_queue) * 100)
                
                res = json.dumps({"type": "state", "payload": self.module_status}).encode('utf-8')
                conn.sendall(struct.pack('>I', len(res)) + res)

    def start(self):
        print(f"[Sync V5.2.1] QWER Pipeline Online at {self.host}:{self.port}")
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((self.host, self.port))
        server.listen(20)
        while self.running:
            conn, addr = server.accept()
            threading.Thread(target=self.self_handle, args=(conn,)).start()

    def self_handle(self, conn):
        try:
            while True:
                h = conn.recv(4)
                if not h: break
                l = struct.unpack('>I', h)[0]
                data = b''
                while len(data) < l:
                    chunk = conn.recv(l - len(data))
                    if not chunk: break
                    data += chunk
                
                if len(data) == l:
                    msg = json.loads(data.decode('utf-8'))
                    self.process_message(msg, conn)
        except: pass
        finally: conn.close()

if __name__ == "__main__":
    SyncEngineV5().start()
