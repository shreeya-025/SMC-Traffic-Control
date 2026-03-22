@echo off
echo Stopping SMC Traffic Control Servers...
taskkill /f /im python.exe /t
taskkill /f /im node.exe /t
echo Done. All servers stopped.
pause
