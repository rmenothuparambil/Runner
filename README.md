# SORYNTH Cinematic Engine — first cloud render

This repository contains a small Blender-based 3D animation experiment. The first film is **The Little Elephant and the Hidden River**.

## Run
A push to `main` (or a manual workflow dispatch) starts the GitHub Actions render workflow. It installs Blender and FFmpeg on an Ubuntu cloud runner, renders the scene, assembles an MP4 with generated ambient audio, and uploads the result as a workflow artifact.

## Output
- 8-second 1280×720 MP4 at 12 fps
- Stylized 3D forest, baby elephant, winding river, camera movement
- Generated ambient sound and NyraPi watermark

This is a technical quality test, not yet a photorealistic production pipeline. GitHub-hosted runners are CPU-based and have limited rendering resources.
