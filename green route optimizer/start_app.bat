@echo off
echo Starting Green Route Optimizer...

REM Start backend server in a new command window
start "Backend Server" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --reload --port 8000"

REM Start frontend server in a new command window
start "Frontend Server" cmd /k "cd /d %~dp0frontend && python -m http.server 8001"

REM Open browser after a short delay
ping -n 3 127.0.0.1 > nul
start http://localhost:8001

echo.
echo =========================================
echo  Green Route Optimizer is starting...
echo  Backend:  http://localhost:8000
echo  Frontend: http://localhost:8001
echo =========================================
echo.

pause
