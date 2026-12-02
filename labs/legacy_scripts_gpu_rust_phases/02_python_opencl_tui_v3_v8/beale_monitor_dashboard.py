import socket, json, time, os, sys, csv
from datetime import datetime

def get_temp(d_id):
    try:
        # Path for AMD temperature sensors on Linux
        with open(f"/sys/class/drm/card{d_id}/device/hwmon/hwmon{d_id+1}/temp1_input", "r") as f:
            return int(f.read())/1000
    except: return 0

def run_monitor(config_path):
    with open(config_path, 'r') as f: config = json.load(f)
    log_fn = "thermal_history.csv"
    
    with open(log_fn, 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['time', 'buf_size'] + [f'gpu{i}_temp' for i in config['gpu_settings']['devices_to_use']])
        if os.stat(log_fn).st_size == 0: writer.writeheader()
        
        while True:
            try:
                s = socket.socket(); s.settimeout(1); s.connect((config['network']['buffer_ip'], 7000))
                st = json.loads(s.recv(1024).decode()); s.close()
                
                temps = {f'gpu{i}_temp': get_temp(i) for i in config['gpu_settings']['devices_to_use']}
                row = {'time': datetime.now().strftime("%H:%M:%S"), 'buf_size': st['current_size']}
                row.update(temps)
                
                writer.writerow(row); f.flush()
                
                os.system('cls' if os.name == 'nt' else 'clear')
                print(f"--- HARDWARE MONITOR ---")
                print(f"BUFFER QUEUE: {st['current_size']} / {st['max_size']}")
                for g_id, t in temps.items():
                    print(f"{g_id.upper()}: {t}°C {'[ALERT]' if t > 80 else ''}")
                time.sleep(2)
            except:
                print("Waiting for connection to Buffer..."); time.sleep(2)

if __name__ == "__main__": run_monitor(sys.argv[1])
