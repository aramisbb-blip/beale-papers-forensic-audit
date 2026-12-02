import socket, threading, queue, json, sys, struct, time, os, zlib, curses
from datetime import datetime

class BufferManager:
    def __init__(self, config_path):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.version = "7.1.0 - Master Buffer"
        self.max_size = self.config['buffer_fifo'].get('max_queue_size', 5000)
        self.fifo = queue.Queue(maxsize=self.max_size)
        self.producer_finished = False
        
        # Logging Setup
        self.enable_file_log = self.config.get('buffer_fifo', {}).get('enable_file_log', True)
        self.log_file = "buffer_system.log"
        self.logs = []
        
        # Metrics
        self.metrics = {
            "total_received": 0,
            "total_served": 0,
            "producers_count": 0,
            "analyzers_count": 0,
            "start_time": datetime.now(),
            "status": "WAITING"
        }
        self.lock = threading.Lock()

    def add_log(self, message):
        ts = datetime.now().strftime("%H:%M:%S")
        entry = f"[{ts}] {message}"
        with self.lock:
            self.logs.append(entry)
            if len(self.logs) > 50: self.logs.pop(0)
            if self.enable_file_log:
                with open(self.log_file, "a") as f:
                    f.write(entry + "\n")

    def draw_ui(self, stdscr):
        stdscr.clear()
        h, w = stdscr.getmaxyx()
        
        # 1. Header (Top)
        header_win = curses.newwin(3, w, 0, 0)
        header_win.box()
        title = f" CENTRAL BUFFER SYSTEM V.{self.version} "
        header_win.addstr(1, (w - len(title)) // 2, title, curses.A_BOLD | curses.A_REVERSE)
        header_win.refresh()

        # 2. Metrics (Middle - 2 Columns)
        footer_h = h // 3
        mid_h = h - 3 - footer_h
        mid_win = curses.newwin(mid_h, w, 3, 0)
        mid_win.box()
        
        col_w = w // 2
        # Column 1: Capacity & Queue
        q_size = self.fifo.qsize()
        pct = (q_size / self.max_size) * 100
        mid_win.addstr(2, 4, "--- BUFFER CAPACITY ---", curses.A_UNDERLINE)
        mid_win.addstr(4, 4, f"Max Queue Size:     {self.max_size} pkts")
        mid_win.addstr(5, 4, f"Current Elements:   {q_size} pkts")
        mid_win.addstr(6, 4, f"Buffer Usage:       {pct:.2f}%")
        
        # Column 2: Network Traffic
        mid_win.addstr(2, col_w + 4, "--- NETWORK METRICS ---", curses.A_UNDERLINE)
        mid_win.addstr(4, col_w + 4, f"Received (GPU):     {self.metrics['total_received']}")
        mid_win.addstr(5, col_w + 4, f"Served (CPU):       {self.metrics['total_served']}")
        mid_win.addstr(6, col_w + 4, f"Active Analyzers:   {self.metrics['analyzers_count']}")
        mid_win.addstr(7, col_w + 4, f"System Status:      {self.metrics['status']}")
        
        mid_win.refresh()

        # 3. Log Section (Bottom 1/3)
        log_win = curses.newwin(footer_h, w, h - footer_h, 0)
        log_win.box()
        log_win.addstr(0, 2, " SYSTEM LOG EVENTS ")
        for i, log in enumerate(self.logs[-(footer_h - 2):]):
            log_win.addstr(i + 1, 2, log[:w-4])
        log_win.refresh()

    def handle_producer(self):
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(('0.0.0.0', self.config['network']['producer_port']))
        s.listen(5)
        while True:
            conn, addr = s.accept()
            self.add_log(f"New Producer connected: {addr[0]}")
            threading.Thread(target=self.producer_session, args=(conn,)).start()

    def producer_session(self, conn):
        with self.lock: self.metrics['producers_count'] += 1
        while True:
            try:
                h = conn.recv(4)
                if not h: break
                size = struct.unpack('>I', h)[0]
                payload = b""
                while len(payload) < size:
                    chunk = conn.recv(min(size - len(payload), 8192))
                    if not chunk: break
                    payload += chunk
                
                try:
                    check = json.loads(zlib.decompress(payload).decode('utf-8'))
                    if check.get("request") == "EOF":
                        self.add_log("EOF received from a Producer.")
                        self.producer_finished = True
                        break
                except: pass
                
                self.fifo.put(payload)
                with self.lock: self.metrics['total_received'] += 1
            except: break
        conn.close()
        with self.lock: self.metrics['producers_count'] -= 1

    def handle_analyzer_pool(self):
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(('0.0.0.0', self.config['network']['analyzer_port']))
        s.listen(10) # Support for more Analyzers
        while True:
            conn, addr = s.accept()
            self.add_log(f"Analyzer connected: {addr[0]}")
            threading.Thread(target=self.analyzer_session, args=(conn,)).start()

    def analyzer_session(self, conn):
        with self.lock: self.metrics['analyzers_count'] += 1
        conn.settimeout(2) # Prevent infinite blocking
        while True:
            try:
                req = conn.recv(1024).strip() # .strip() is essential to clean the buffer
                if not req: break
                
                if b"GET" in req:
                    if not self.fifo.empty():
                        p = self.fifo.get()
                        conn.sendall(b"DATA" + struct.pack('>I', len(p)) + p)
                        with self.lock: self.metrics['total_served'] += 1
                    else:
                        if self.producer_finished:
                            conn.sendall(b"SHUTDOWN")
                            break
                        conn.sendall(b"EMPTY")
            except socket.timeout:
                continue # Retry if no command received
            except Exception as e:
                self.add_log(f"Analyzer Session Error: {e}")
                break
        conn.close()
        with self.lock: self.metrics['analyzers_count'] -= 1

    def main_loop(self, stdscr):
        curses.curs_set(0)
        stdscr.nodelay(True)
        self.metrics['status'] = "RUNNING"
        
        # Start Network Threads
        threading.Thread(target=self.handle_producer, daemon=True).start()
        threading.Thread(target=self.handle_analyzer_pool, daemon=True).start()
        
        while True:
            self.draw_ui(stdscr)
            time.sleep(0.5)
            # Exit condition: Producer finished and buffer empty
            if self.producer_finished and self.fifo.empty() and self.metrics['total_received'] > 0:
                self.add_log("Processing complete. Closing system...")
                time.sleep(2)
                break

    def start(self):
        curses.wrapper(self.main_loop)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 beale_buffer_fifo_tui.py config.json")
    else:
        BufferManager(sys.argv[1]).start()
