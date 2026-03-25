@echo off
setlocal

echo [BREAKER] Initializing Chaos Toolkit...

if "%~1"=="" (
    echo Usage: breaker.bat [target]
    echo Targets:
    echo   kill-node-3   : Simulates a hard crash/partition on Node 3
    echo   kill-coord    : Assassinates the Coordinator mid-flight ^(SPOF^)
    echo   corrupt-wal   : Injects dead bytes into Node 1's Write-Ahead Log
    exit /b
)

if "%~1"=="kill-node-3" (
    echo [FAULT] Assassinating Node 3 ^(Port 5003^)...
    :: WMIC is used to find the exact python process running node 3 and terminate it
    wmic process where "commandline like '%%engine.py 3%%' and name='python.exe'" call terminate >nul 2>&1
    echo [SUCCESS] Node 3 is dead. Watch Coordinator timeout on next TX.
    exit /b
)

if "%~1"=="kill-coord" (
    echo [FAULT] Assassinating Coordinator ^(SPOF Test^)...
    wmic process where "commandline like '%%main.py%%' and name='python.exe'" call terminate >nul 2>&1
    echo [SUCCESS] Coordinator is dead. Nodes are now blocked waiting for Phase 2.
    exit /b
)

if "%~1"=="corrupt-wal" (
    echo [FAULT] Bypassing OS locks to corrupt Node 1 WAL...
    :: FIXED PATH: Removed the '..\' so it works from the root
    echo [FATAL] 0xDEADBEEF_CORRUPTION_DETECTED >> nodes\storage\node_1\local_wal.log
    echo [SUCCESS] Hex injected. Node 1 durability boundary breached.
    exit /b
)

echo [ERROR] Unknown target.