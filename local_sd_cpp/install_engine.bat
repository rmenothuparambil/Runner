@echo off
setlocal
cd /d "%~dp0"
set "URL=https://github.com/leejet/stable-diffusion.cpp/releases/download/master-1352-400a530/sd-master-400a530-bin-win-cpu-x64.zip"
set "ZIP=%TEMP%\sd-cpp-win-cpu.zip"
set "EXPECTED=3e33a8c40f7527dcf2a9e0942f44df200529badc1ba7e747c3bc023dcd7e4be0"

echo Downloading stable-diffusion.cpp Windows CPU build...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ProgressPreference='SilentlyContinue'; Invoke-WebRequest -Uri '%URL%' -OutFile '%ZIP%'"
if errorlevel 1 (
  echo Download failed.
  pause
  exit /b 1
)

echo Verifying SHA-256...
for /f %%H in ('powershell -NoProfile -Command "(Get-FileHash -Algorithm SHA256 '%ZIP%').Hash.ToLower()"') do set "ACTUAL=%%H"
if /i not "%ACTUAL%"=="%EXPECTED%" (
  echo ERROR: SHA-256 mismatch. Archive will not be extracted.
  del "%ZIP%" >nul 2>&1
  pause
  exit /b 1
)

if not exist engine mkdir engine
powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -LiteralPath '%ZIP%' -DestinationPath '%CD%\engine' -Force"
if errorlevel 1 (
  echo Extraction failed.
  pause
  exit /b 1
)
del "%ZIP%" >nul 2>&1
if not exist models\checkpoints mkdir models\checkpoints
echo.
echo Engine installed. Check engine\ for sd-server.exe and sd-cli.exe.
echo Add a compatible model checkpoint under models\checkpoints\.
pause
