import os
import time
import threading
import sys

# ANSI Colors for Terminal Aesthetics
COLORS = {
    "COORD": "\033[95m",   # Magenta
    "NODE_1": "\033[94m",  # Blue
    "NODE_2": "\033[96m",  # Cyan
    "NODE_3": "\033[92m",  # Green
    "WAL": "\033[93m",     # Yellow
    "CHAOS": "\033[91m",   # Red
    "RESET": "\033[0m"
}

LOG_FILES = {
    "COORD": "coordinator/coord.log",
    "NODE_1": "nodes/storage/node_1/engine.log",
    "NODE_2": "nodes/storage/node_2/engine.log",
    "NODE_3": "nodes/storage/node_3/engine.log",
    "WAL": "nodes/storage/node_1/local_wal.log"
}

def tail_file(tag, filepath):
    """Continuously reads a file and prints new lines with color tags."""
    # Wait for the OS to create the file via the engine processes
    while not os.path.exists(filepath):
        time.sleep(0.5)
        
    while True:
        try:
            with open(filepath, 'r') as f:
                f.seek(0, 2) # Jump to the end of the file
                while True:
                    line = f.readline()
                    if not line:
                        time.sleep(0.1)
                        continue
                    
                    color = COLORS.get(tag, COLORS["RESET"])
                    sys.stdout.write(f"{color}[{tag}] {line.strip()}{COLORS['RESET']}\n")
                    sys.stdout.flush()
        except PermissionError:
            # If Windows temporarily locks the file during a heavy write, wait and retry
            time.sleep(0.1)

if __name__ == "__main__":
    os.system('') # Enable VT100 Escape Codes for Windows CMD
    
    print(f"{COLORS['CHAOS']}====================================================")
    print("      DEPSTAR DISTRIBUTED SYSTEM OBSERVABILITY PLANE    ")
    print(f"===================================================={COLORS['RESET']}\n")

    for tag, path in LOG_FILES.items():
        t = threading.Thread(target=tail_file, args=(tag, path), daemon=True)
        t.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[SYSTEM] Terminating Observability Plane.")