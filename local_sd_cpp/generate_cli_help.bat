@echo off
cd /d "%~dp0"
if not exist engine\sd-cli.exe (
  echo Engine not found. Run install_engine.bat first.
  pause
  exit /b 1
)
engine\sd-cli.exe --help
pause
