# Local SD.cpp Studio — Windows CPU starter

A small, no-Python launcher scaffold for testing [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) on a Windows Intel CPU PC.

## Hardware target
- Windows 10/11, x64
- CPU-only build (no CUDA / NVIDIA dependency)
- 8 GB system RAM is a tight test target. Close browsers and other heavy apps before loading a model.
- Keep model downloads optional; the engine ZIP is small, model weights are not.

## Install
1. Open this folder in File Explorer.
2. Double-click `install_engine.bat`.
3. The script downloads the pinned Windows CPU release, verifies its SHA-256, and extracts it into `engine\`.
4. Put a compatible checkpoint in `models\checkpoints\`. Start with a small SD 1.x checkpoint; the official upstream quick start uses SD 1.5.
5. Double-click `start_webui.bat`. Open http://127.0.0.1:8368/.

## First generation
The upstream web UI currently supports loading SD 1.x from the Recipe selector. Choose the checkpoint, load models, and generate at a modest resolution (start 512x512, batch 1). CPU generation may be slow.

CLI is also available after install:
```powershell
engine\sd-cli.exe --help
``

## What this prototype does / does not do
- Does: fetch the upstream CPU binary, verify it, create model folders, launch upstream Web UI.
- Does not: bundle model weights, guarantee speed, or claim that video models fit in 8 GB RAM.
- Video support exists upstream (including Wan and LTX families), but this PC needs a separate low-memory feasibility test before we add a video tab.

## Upstream
- Repository: https://github.com/leejet/stable-diffusion.cpp
- Release pinned by installer: `master-1352-400a530`
- Windows CPU ZIP SHA-256: `3e33a8c40f7527dcf2a9e0942f44df200529badc1ba7e747c3bc023dcd7e4be0`
- Upstream license: MIT. Model licenses vary; check each model card before use.
