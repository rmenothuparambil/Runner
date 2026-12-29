# Runner — Production AI Video Pipeline

This branch contains two real generation backends:
- A configurable ComfyUI/LTX-2.5 endpoint for a GPU machine you control.
- A public Hugging Face ZeroGPU/LTX-2.5 route for free, quota-limited test renders.

## Free GPU route (start here)
Run **Free GPU Video Test - Hugging Face ZeroGPU** from the Actions tab. It uses the public Space `ChopperBlu/ltx-2-5-demo`, which exposes LTX-2.5 text-to-video and image-to-video through the Gradio API.

- No GPU is needed on your laptop or GitHub Actions runner.
- The public ZeroGPU service has shared capacity and queues. Hugging Face documents 2 GPU minutes/day for unauthenticated visitors and 5 GPU minutes/day for a free account. Availability and queue time are not guaranteed.
- For best attribution, add an optional `HF_TOKEN` Actions secret from a free Hugging Face account. Never commit the token. The Space owner must keep its own gated-model access configured.
- LTX-2.5 is a gated model; the public Space maintainer has to accept the model terms and configure the model token on their Space. If that Space's model setup is unavailable, this job fails rather than generating fake video.
- The sample test is deliberately short (2 seconds per shot, 1024×576) to fit a small free quota. This is a technical quality test, not a full-length film.
- Public ZeroGPU quota and shared availability do not provide a dependable daily production SLA. Do not design unattended five-video-per-day publishing around this free tier.

## Production route (when a GPU endpoint is available)
1. Run current ComfyUI with LTX-2.5 and required nodes/models.
2. Export the official LTX-2.5 Image-to-Video workflow in ComfyUI API format to `workflows/ltx25_i2v_api.json`.
3. Fill `production/node_mapping.json` with exact node IDs and input names from the export.
4. Add GitHub Actions secrets `COMFYUI_BASE_URL` and, if required, `COMFYUI_API_TOKEN`.
5. Run **Production Video - Render with LTX-2.5**.

The GitHub-hosted runner is an orchestration and editing machine, not a GPU inference machine. GitHub's ordinary public runners provide CPU VMs, not a free video-generation GPU.

## Editing and output
`production/assemble.py` normalizes the actual generated shots and joins them into MP4 with FFmpeg. It fails if a shot is missing. Generated shots, final MP4, and render report are uploaded as workflow artifacts.

## Local checks
    python -m pip install requests
    python -m unittest discover -s tests -v

A passing CI run validates code and configuration only. A production film is delivered only after actual model-generated clips have been downloaded, assembled, decoded and inspected.
