@echo off
REM ==== Tat EShop backend :3000 ====
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":3000" ^| findstr "LISTENING"') do taskkill /PID %%p /F >nul 2>&1
echo Da tat backend (cong 3000).
