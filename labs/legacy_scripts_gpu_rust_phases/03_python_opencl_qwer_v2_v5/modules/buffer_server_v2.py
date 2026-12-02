#!/usr/bin/env python3
"""
Name: buffer_server_v2.py
Version: 2.0.0
Description: Central communication hub. Receives messages from GPU/Monitor modules
             and distributes them to Analyzer or Web Interface.
             Manages a FIFO queue for potential decipher candidates.
"""

import socket
import threading
import json
import time
import struct
from shared import load_config
from collections import deque

class BufferServer:
    def __init__(self):
        self.config = load_config()
        self.host = self.config['network']['buffer_host']
        self.port = self.config['network']['buffer_port']
        self.max_queue = self.config['buffer_settings']['max_queue_size']
        
        self.candidate_queue = deque(maxlen=self.max_queue)
        self.module_status = {
            "GPU": {},
            "Analyzer": {},
            "Monitor": {},
            "Buffer": {"status": "Running", "queue_size": 0}
        }
        self.lock = threading.Lock()
        self.running = True

    def handle_client(self, conn, addr):
        # logging only in english as requested
        # print(f"Connection from {addr}") # Reduce terminal noise
        try:
            while self.running:
                # Read message length (4 bytes)
                header = conn.recv(4)
                if not header:
                    break
                length = struct.unpack('>I', header)[0]
                
                # Read payload
                data = b''
                while len(data) < length:
                    packet = conn.recv(length - len(data))
                    if not packet:
                        break
                    data += packet
                
                if not data:
                    break
                    
                msg = json.loads(data.decode('utf-8'))
                self.process_message(msg, conn)
                
        except Exception as e:
            # print(f"Client error: {e}") 
            pass
        finally:
            conn.close()

    def process_message(self, msg, conn):
        msg_type = msg.get('type')
        source = msg.get('source')
        
        with self.lock:
            if msg_type == 'heartbeat' or msg_type == 'status':
                if source:
                    self.module_status[source] = msg.get('payload', {})
            
            elif msg_type == 'candidate':
                # GPU sends candidate -> Store in Queue
                if len(self.candidate_queue) < self.max_queue:
                    self.candidate_queue.append(msg.get('payload'))
                    self.module_status["Buffer"]["queue_size"] = len(self.candidate_queue)
            
            elif msg_type == 'get_job':
                # Analyzer asks for job -> Send candidate
                if self.candidate_queue:
                    job = self.candidate_queue.popleft()
                    self.module_status["Buffer"]["queue_size"] = len(self.candidate_queue)
                    response = json.dumps({"type": "job", "payload": job}).encode('utf-8')
                    conn.sendall(struct.pack('>I', len(response)) + response)
                else:
                    response = json.dumps({"type": "no_job"}).encode('utf-8')
                    conn.sendall(struct.pack('>I', len(response)) + response)
            
            elif msg_type == 'get_state':
                # Web Server asks for full state
                self.module_status["Buffer"]["queue_size"] = len(self.candidate_queue)
                response = json.dumps({"type": "state", "payload": self.module_status}).encode('utf-8')
                conn.sendall(struct.pack('>I', len(response)) + response)

    def start(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((self.host, self.port))
        server.listen(5)
        print(f"[Buffer Server v2.0.0] Listening on {self.host}:{self.port}")
        
        try:
            while self.running:
                conn, addr = server.accept()
                t = threading.Thread(target=self.handle_client, args=(conn, addr))
                t.daemon = True
                t.start()
        except KeyboardInterrupt:
            print("Shutting down Buffer Server...")
        finally:
            server.close()

if __name__ == "__main__":
    BufferServer().start()
