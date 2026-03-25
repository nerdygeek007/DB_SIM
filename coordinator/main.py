import socket
import time

NODES = [5001, 5002, 5003]

def send_message(port, message):
    """Sends a TCP packet to a node and waits for a response."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(2.0) # Network Trust Boundary: 2 Second Timeout
            s.connect(('127.0.0.1', port))
            s.sendall(message.encode('utf-8'))
            return s.recv(1024).decode('utf-8')
    except socket.timeout:
        return "TIMEOUT"
    except ConnectionRefusedError:
        return "DEAD"

def execute_transaction(tx_id, payload):
    print(f"\n{'='*40}\n[COORD] Initiating Transaction {tx_id}\n{'='*40}")
    
    # --- PHASE 1: PREPARE ---
    print("[COORD] Phase 1: Broadcasting PREPARE...")
    votes = []
    for port in NODES:
        resp = send_message(port, f"PREPARE|{tx_id}|{payload}")
        print(f"  -> Node on port {port} replied: {resp}")
        votes.append(resp == "VOTE_YES")
    
    # --- CONSENSUS LOGIC ---
    if all(votes):
        print("\n[COORD] Global Consensus Reached: COMMIT")
        decision = "COMMIT"
    else:
        print("\n[COORD] Consensus Failed (Timeout/No). Global ABORT.")
        decision = "ABORT"

    # --- PHASE 2: RESOLUTION ---
    print(f"[COORD] Phase 2: Broadcasting {decision}...")
    for port in NODES:
        send_message(port, f"{decision}|{tx_id}")
    
    print(f"[COORD] Transaction {tx_id} Finalized.\n")

if __name__ == "__main__":
    print("[SYSTEM] 2PC Coordinator Online. Managing Cluster...")
    tx_counter = 100
    try:
        while True:
            time.sleep(4) # Run a new transaction every 4 seconds
            execute_transaction(f"TX-{tx_counter}", "UPDATE_BALANCE=500")
            tx_counter += 1
            time.sleep(4)
    except KeyboardInterrupt:
        print("\n[SYSTEM] Coordinator Shutting Down.")