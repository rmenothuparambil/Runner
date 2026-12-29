# Runner — Production AI Video Pipeline
This branch adds a real image-to-video rendering and film-assembly path. It does not create fake sample clips when the GPU renderer is unavailable.

## Pipeline
1. Story shot manifest and consistent character reference images are committed under assets/ and production/.
2. A ComfyUI server with LTX-2.5 loads the committed API-format workflow.
3. GitHub Actions submits each shot prompt and reference image, waits for generation, and downloads actual clips.
4. FFmpeg normalizes and assembles the clips into a final MP4.
5. GitHub Actions uploads the film, individual shots, and render report as an artifact.

## Hardware and cost reality
The GitHub-hosted runner is a CPU orchestration/editing machine, not an LTX-2.5 inference GPU. LTX-2.5 needs large model weights and suitable GPU memory. This repo does not silently substitute procedural Blender animation or a demo image for generated footage.

Free Colab GPU access is variable and is not a dependable unattended production service. A reliable render needs a GPU machine you control or a hosted GPU endpoint. No paid endpoint is configured or purchased here.

## Setup
- Run ComfyUI with LTX-2.5 and required models on a suitable GPU.
- Expose a reachable HTTPS ComfyUI API endpoint.
- Export the official LTX-2.5 Image-to-Video workflow in API format to workflows/ltx25_i2v_api.json.
- Fill production/node_mapping.json with exact node IDs and inputs from that API export.
- Add GitHub Actions secret COMFYUI_BASE_URL; add COMFYUI_API_TOKEN only if needed.
- Add reference images matching each shot in the manifest.
- Run "Production Video - Render with LTX-2.5" from GitHub Actions.

## Local checks
    python -m pip install requests
    python -m unittest discover -s tests -v

A successful CI test proves orchestration code works, not that cinematic quality is guaranteed. A film is delivered only after real ComfyUI outputs are assembled and the final MP4 passes media validation.
