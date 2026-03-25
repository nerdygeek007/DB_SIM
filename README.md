# DEPSTAR Distributed DBMS Showcase (DB_SIM)

**Team:** Maharshi Trivedi (Chaos/Breaker), Harsh Verma (Storage/Builder), Vidhi Sutariya (Consensus/Coordinator)
**Institution:** CHARUSAT (DEPSTAR)

## 1. System Overview & Core Mechanics
This repository contains a raw, from-scratch implementation of a Distributed Database Management System. We bypass high-level frameworks to demonstrate the physical and network-level trust boundaries of distributed architecture.

The system proves four mechanical concepts:
* **The Consensus Protocol (2PC):** Enforcing strict Two-Phase Commit over TCP/IP to prioritize Consistency over Availability (CP in the CAP Theorem).
* **The Persistence Paradox (Durability):** Bypassing OS-level memory buffers using `fsync()` to force the Windows kernel to write the Write-Ahead Log (WAL) directly to the physical hard drive platter.
* **Zero-Trust Networking:** Implementing strict socket timeouts. The system assumes network partitions are inevitable and halts operations rather than risking a split-brain state.
* **Chaos Engineering:** Systematically destroying the system at runtime to verify the Recovery Manager's cryptographic checksums and boundary logic.

---

## 2. The Master Workflow (Execution)
The cluster operates in a completely detached, headless background state, pipelining all I/O to a centralized Observability Plane.

1.  **Initialize Auth Gateway:** Run `start_showcase.bat`. Enter secure credentials (`nerdygeek007` / `dbms01`).
2.  **Cluster Boot:** The OS provisions 1 Coordinator and 3 Storage Nodes in the background.
3.  **Observability:** The system launches the God-Mode Dashboard, multiplexing logs (Consensus, Storage, WAL) in real-time.
4.  **The Breaker Phase:** The Chaos Engine is used in a secondary terminal to inject network partitions, assassinate nodes, and corrupt physical disk bytes.

---

## 3. Individual Workflows & Trust Domains

### [DOMAIN 1] The Consensus Layer (Vidhi)
* **Role:** The Coordinator (`coordinator/main.py`)
* **Mechanic:** Manages the global state machine.
* **Workflow:** Broadcasts `PREPARE` packets via TCP to all nodes. If a node fails to reply within the 2.0-second timeout boundary, the Coordinator identifies a network failure and forces a `Global ABORT` to prevent data anomalies.

### [DOMAIN 2] The Durability Layer (Harsh)
* **Role:** The Storage Engine (`nodes/engine.py`)
* **Mechanic:** Manages physical disk I/O and the Write-Ahead Log (WAL).
* **Workflow:** Receives the `PREPARE` command. Before voting `YES`, it writes the intent to the WAL and executes an OS-level file sync. It holds memory locks on the data until Vidhi's Coordinator sends the final `COMMIT` or `ABORT`. 

### [DOMAIN 3] The Chaos Engine (Maharshi)
* **Role:** Systems Breaker (`chaos/breaker.bat`)
* **Mechanic:** Fault injection and trust boundary violation.
* **Workflow:** Operates a secondary terminal to execute attacks against the active cluster:
    * `kill-node-3`: Proves Network Partition handling (Split-Brain prevention).
    * `kill-coord`: Proves the architectural SPOF flaw of Two-Phase Commit (Blocking State).
    * `corrupt-wal`: Bypasses the application layer to inject `0xDEADBEEF` into the physical NTFS file, proving the Recovery Manager relies on cryptographic hashing, not the OS.