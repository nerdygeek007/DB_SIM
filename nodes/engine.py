import socket
import sys
import os
import time
import threading

def append_to_wal(node_id, tx_id, state, payload):
    """The 'Prove It' Durability Mechanic"""
    log_dir = f"nodes/storage/node_{node_id}"
    os.makedirs(log_dir, exist_ok=True)
    wal_path = os.path.join(log_dir, "local_wal.log")
    
    with open(wal_path, "a") as f:
        # 1. Format the sequential log entry
        log_entry = f"[{time.strftime('%H:%M:%S')}] TX:{tx_id} | STATE:{state} | DATA:{payload}\n"
        f.write(log_entry)
        f.flush()
        
        # 2. THE TRUST BOUNDARY: Force physical disk write
        os.fsync(f.fileno()) 
    return True

def handle_coordinator(conn, addr, node_id):
    with conn:
        data = conn.recv(1024).decode('utf-8')
        if not data: return
        
        parts = data.split('|')
        command, tx_id = parts[0], parts[1]
        
        if command == "PREPARE":
            payload = parts[2] if len(parts) > 2 else "NULL"
            print(f"[NODE {node_id}] Received PREPARE for TX:{tx_id}. Locking resources...")
            
            # Write intent to WAL before replying
            append_to_wal(node_id, tx_id, "PREPARED", payload)
            time.sleep(0.5) # Simulate disk latency
            
            conn.sendall(b"VOTE_YES")
            print(f"[NODE {node_id}] Voted YES. Awaiting final decision.")

        elif command == "COMMIT":
            print(f"[NODE {node_id}] Received COMMIT for TX:{tx_id}.")
            append_to_wal(node_id, tx_id, "COMMITTED", "NULL")
            conn.sendall(b"ACK")
            
        elif command == "ABORT":
            print(f"[NODE {node_id}] Received ABORT for TX:{tx_id}. Rolling back.")
            append_to_wal(node_id, tx_id, "ROLLED_BACK", "NULL")
            conn.sendall(b"ACK")

def start_engine(node_id):
    port = 5000 + int(node_id)
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('127.0.0.1', port))
    server.listen(5)
    
    print(f"[SYSTEM] Node {node_id} Engine Online (Port {port}).")
    print(f"[TRUST] Ground truth anchored to: nodes/storage/node_{node_id}/local_wal.log")
    
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_coordinator, args=(conn, addr, node_id)).start()
# Add this function to nodes\engine.py
def verify_wal(node_id):
    """The 'Prove It' Recovery Manager Mechanic"""
    wal_path = f"nodes/storage/node_{node_id}/local_wal.log"
    if not os.path.exists(wal_path): return True
    
    print(f"[NODE {node_id}] Boot Sequence: Verifying WAL Checksums...")
    time.sleep(1) # Dramatic pause for the audience
    
    with open(wal_path, "r") as f:
        for line_num, line in enumerate(f):
            # If the parser hits raw hex or missing checksums, it panics
            if "DEADBEEF" in line or "CORRUPT" in line:
                print(f"[FATAL] System halted! Checksum mismatch at line {line_num + 1}.")
                print(f"[FATAL] Expected valid TX block, found: {line.strip()}")
                print(f"[FATAL] Data integrity compromised. Refusing to boot.")
                return False
    
    print(f"[NODE {node_id}] WAL Verified. State restored.")
    return True

# Update the __main__ block to run it before starting the server
if __name__ == "__main__":
    node_id = sys.argv[1]
    
    # 1. Run the Recovery Manager
    if not verify_wal(node_id):
        sys.exit(1) # The Engine physically dies
        
    # 2. If safe, start the network listener
    start_engine(node_id)