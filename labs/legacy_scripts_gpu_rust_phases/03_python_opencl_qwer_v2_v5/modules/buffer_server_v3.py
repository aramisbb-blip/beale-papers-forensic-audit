#!/usr/bin/env python3
"""
Name: buffer_server_v3.py
Version: 3.2.0
Description: Central hub with real-time analytics, liver timer, and multi-resource sync.
"""

import socket
import threading
import json
import time
import struct
from datetime import datetime
from shared import load_config
from collections import deque, Counter

class BufferServer:
    def __init__(self):
        self.config = load_config()
        self.host = self.config['network']['buffer_host']
        self.port = self.config['network']['buffer_port']
        self.max_queue = self.config['buffer_settings']['max_queue_size']
        
        # Track multiple GPU workers to avoid premature shutdown
        self.expected_gpu_workers = len(self.config['gpu_settings'].get('devices_to_use', [0]))
        self.completed_gpu_workers = 0
        
        self.candidate_queue = deque(maxlen=self.max_queue)
        self.start_time_raw = datetime.now()
        self.start_time = self.start_time_raw.strftime("%Y-%m-%d %H:%M:%S")
        self.last_activity = "N/A"
        self.total_hits = 0
        self.elapsed_time = "N/A"
        
        self.module_status = {
            "GPU": {"processed": 0, "total": 0, "status": "Idle"},
            "Analyzer": {"processed": 0, "active_count": 0, "word_frequencies": {}},
            "Monitor": {},
            "Buffer": {
                "status": "Running", 
                "queue_size": 0, 
                "max_size": self.max_queue,
                "utilization": 0,
                "start_time": self.start_time,
                "last_activity": self.last_activity,
                "total_hits": 0,
                "elapsed": "N/A"
            }
        }
        
        self.word_counts = Counter()
        self.decipher_finished = False
        self.lock = threading.Lock()
        self.running = True

    def handle_client(self, conn, addr):
        try:
            while self.running:
                header = conn.recv(4)
                if not header: break
                length = struct.unpack('>I', header)[0]
                
                data = b''
                while len(data) < length:
                    packet = conn.recv(length - len(data))
                    if not packet: break
                    data += packet
                
                if not data: break
                msg = json.loads(data.decode('utf-8'))
                self.process_message(msg, conn)
        except Exception:
            pass
        finally:
            conn.close()

    def process_message(self, msg, conn):
        msg_type = msg.get('type')
        source = msg.get('source')
        payload = msg.get('payload', {})
        
        with self.lock:
            if msg_type == 'status':
                if source == "GPU":
                    # Merge status instead of overwrite to see all GPUs? 
                    # For total progress, we sum them
                    dev_id = payload.get("device_id", 0)
                    self.module_status["GPU"][f"dev_{dev_id}"] = payload
                    
                    if payload.get("status") == "Completed":
                        self.completed_gpu_workers += 1
                        if self.completed_gpu_workers >= self.expected_gpu_workers:
                            self.decipher_finished = True
                elif source == "Monitor":
                    self.module_status["Monitor"] = payload
                elif source == "Analyzer":
                    ana_id = payload.get("analyzer_id", "default")
                    self.module_status["Analyzer"][f"ana_{ana_id}"] = payload
            
            elif msg_type == 'candidate':
                if len(self.candidate_queue) < self.max_queue:
                    self.candidate_queue.append(payload)
                    self.update_buffer_stats()
            
            elif msg_type == 'analysis_result':
                # Analyzer reporting back found words
                found_words = payload.get('found_words', [])
                word_count = len(found_words)
                
                # Update Max words per package logic
                current_max = self.module_status["Analyzer"].get("max_words_per_package", 0)
                if word_count > current_max:
                    self.module_status["Analyzer"]["max_words_per_package"] = word_count

                self.total_hits += 1
                self.module_status["Buffer"]["total_hits"] = self.total_hits

                for word in found_words:
                    self.word_counts[word] += 1
                self.module_status["Analyzer"]["word_frequencies"] = dict(self.word_counts)
                self.last_activity = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.module_status["Buffer"]["last_activity"] = self.last_activity

            elif msg_type == 'get_job':
                if self.candidate_queue:
                    job = self.candidate_queue.popleft()
                    self.update_buffer_stats()
                    response = json.dumps({"type": "job", "payload": job}).encode('utf-8')
                    conn.sendall(struct.pack('>I', len(response)) + response)
                else:
                    # Buffer is empty. Check if we should shutdown or wait.
                    # We only signal SHUTDOWN if ALL GPU workers are Done.
                    should_exit = self.decipher_finished
                    status = "SHUTDOWN" if should_exit else "WAIT"
                    response = json.dumps({"type": "no_job", "status": status}).encode('utf-8')
                    conn.sendall(struct.pack('>I', len(response)) + response)
            
            elif msg_type == 'get_state':
                # Aggregate GPU stats for the UI
                gpu_summary = {"processed": 0, "total": 0, "matches": 0, "status": "Running"}
                for k, v in self.module_status["GPU"].items():
                    if k.startswith("dev_"):
                        gpu_summary["processed"] += v.get("processed", 0)
                        gpu_summary["total"] += v.get("total", 0)
                        gpu_summary["matches"] += v.get("matches", 0)
                
                if self.decipher_finished:
                    gpu_summary["status"] = "Completed"
                    # Calculate final elapsed if not already set
                    if self.module_status["Buffer"]["elapsed"] == "N/A" and not self.candidate_queue:
                        end_time = datetime.now()
                        diff = end_time - self.start_time_raw
                        self.elapsed_time = str(diff).split('.')[0] # Format as HH:MM:SS
                        self.module_status["Buffer"]["elapsed"] = self.elapsed_time
                else:
                    # Live duration for UI
                    diff = datetime.now() - self.start_time_raw
                    self.module_status["Buffer"]["elapsed"] = str(diff).split('.')[0]
                
                # Create a copy for the UI that has the flat GPU structure it expects
                ui_status = self.module_status.copy()
                ui_status["GPU"] = gpu_summary
                
                # Aggregate/Cleanup Analyzer stats for UI
                ana_summary = {"processed": 0, "active_count": 0, "word_frequencies": self.module_status["Analyzer"].get("word_frequencies", {}), "max_words_per_package": self.module_status["Analyzer"].get("max_words_per_package", 0)}
                for k, v in self.module_status["Analyzer"].items():
                    if k.startswith("ana_"):
                        ana_summary["processed"] += v.get("processed", 0)
                        ana_summary["active_count"] += 1
                
                ui_status["Analyzer"] = ana_summary
                ui_status["Buffer"]["decipher_finished"] = self.decipher_finished
                
                response = json.dumps({"type": "state", "payload": ui_status}).encode('utf-8')
                conn.sendall(struct.pack('>I', len(response)) + response)

    def update_buffer_stats(self):
        size = len(self.candidate_queue)
        self.module_status["Buffer"]["queue_size"] = size
        self.module_status["Buffer"]["utilization"] = round((size / self.max_queue) * 100, 2)

    def start(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((self.host, self.port))
        server.listen(10)
        # print(f"[Buffer Server v3.0.0] Listening on {self.host}:{self.port}")
        
        try:
            while self.running:
                conn, addr = server.accept()
                threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True).start()
        except KeyboardInterrupt:
            # print("Shutting down Buffer Server...")
            pass
        finally:
            server.close()

if __name__ == "__main__":
    BufferServer().start()
