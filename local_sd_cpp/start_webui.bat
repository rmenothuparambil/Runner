@echo off
setlocal
cd /d "%~dp0"
if not exist engine\sd-server.exe (
  echo Engine not found. Run install_engine.bat first.
  pause
  exit /b 1
)
if not exist models\checkpoints mkdir models\checkpoints
echo Starting stable-diffusion.cpp Web UI...
echo When ready, open http://127.0.0.1:8368/
engine\sd-server.exe --model-dir models
pause
