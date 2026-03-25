@echo off
:: Enable Matrix-Green text for the login sequence
color 0A
cls

echo =======================================================
echo       DEPSTAR CLUSTER : SECURE TERMINAL GATEWAY
echo =======================================================
echo.

:: 1. The Authentication Boundary
set /p USER="Username: "
if not "%USER%"=="nerdygeek007" goto DENY

:: Secure Password Prompt using PowerShell Interop (Masks with ***)
for /f "delims=" %%i in ('powershell -Command "$pwd = Read-Host 'Password' -AsSecureString; $BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($pwd); [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)"') do set "PASS=%%i"

if not "%PASS%"=="dbms01" goto DENY

:: 2. The Handshake Simulation
echo.
echo [AUTH] Verifying cryptographic hash...
timeout /t 1 /nobreak >nul
echo [AUTH] Token generated. Establishing secure session.
timeout /t 1 /nobreak >nul
echo [SUCCESS] Access Granted. Welcome, %USER%.
timeout /t 1 /nobreak >nul

:: Reset terminal colors to standard and clear the screen for the boot sequence
color 07
cls

echo [SYSTEM] Booting DEPSTAR Distributed DBMS Cluster...

:: 3. Safe Directory Creation
if not exist "coordinator" mkdir coordinator
if not exist "nodes\storage\node_1" mkdir nodes\storage\node_1
if not exist "nodes\storage\node_2" mkdir nodes\storage\node_2
if not exist "nodes\storage\node_3" mkdir nodes\storage\node_3

:: 4. Clear old logs for a fresh presentation
break > coordinator\coord.log
break > nodes\storage\node_1\engine.log
break > nodes\storage\node_2\engine.log
break > nodes\storage\node_3\engine.log
break > nodes\storage\node_1\local_wal.log

:: 5. Launch background nodes SILENTLY
start "Coord_BG" /MIN cmd /c "python -u coordinator\main.py > coordinator\coord.log 2>&1"
start "Node_1_BG" /MIN cmd /c "python -u nodes\engine.py 1 > nodes\storage\node_1\engine.log 2>&1"
start "Node_2_BG" /MIN cmd /c "python -u nodes\engine.py 2 > nodes\storage\node_2\engine.log 2>&1"
start "Node_3_BG" /MIN cmd /c "python -u nodes\engine.py 3 > nodes\storage\node_3\engine.log 2>&1"

echo [INFO] Cluster processes detached. Waiting for TCP bindings...
timeout /t 2 /nobreak >nul

:: 6. Launch the Observability Plane in a NEW MAXIMIZED window
start "DEPSTAR Observability Plane" /MAX cmd /k "python -u chaos\monitor.py"

exit

:: 7. The Intrusion Trap
:DENY
echo.
color 0C
echo [FATAL] UNAUTHORIZED ACCESS DETECTED.
echo [FATAL] Connection terminated. Incident logged.
timeout /t 3 /nobreak >nul
exit