@echo off
setlocal
REM ==== Khoi dong (lai) EShop backend :3000 ====
REM Backend tu DROP + seed lai toan bo DB moi lan khoi dong, gio hang trong RAM cung mat
REM -> restart = reset du lieu ve trang thai ban dau.
REM Duong dan SUT: bien moi truong ESHOP, mac dinh la ban trong thu muc Seminar.
if "%ESHOP%"=="" set "ESHOP=E:\just_write_some_code\Software Testing\Seminar\eshop-sut"

if not exist "%ESHOP%\backend\server.js" (
  echo [LOI] Khong tim thay EShop tai: %ESHOP%
  echo Dat bien ESHOP hoac sua dong "set ESHOP=..." trong file nay.
  exit /b 1
)

for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":3000" ^| findstr "LISTENING"') do taskkill /PID %%p /F >nul 2>&1
timeout /t 1 /nobreak >nul
start "EShop Backend :3000" cmd /k "cd /d "%ESHOP%\backend" && (if not exist node_modules npm install) && node server.js"
echo Backend dang khoi dong tai http://localhost:3000 (du lieu da ve seed).
endlocal
