# Cinematic Studio evaluation for Runner

## Candidate selected

We evaluated three distinct projects before integration:

1. **Comfy-Org/comfy-cinematic-studio** — MIT, but it is a cinematic *image* generator using Comfy Router's hosted FLUX.2 Pro API. It requires a Comfy API key and workspace credits. It is not a free local video renderer.
2. **kevin9327/OpenSourceHiggsfield** — MIT, a multi-workspace AI cinema project with ComfyUI workflows, LTX-2.5/FLUX model workflows, camera/relight tools, and a CPU OpenCV/FFmpeg fallback. This is the closest match for an end-to-end film studio, so the evaluation pins upstream commit `9014e1e985a2bff0ee69e2ca0b27500d48ab17e8`.
3. **rghrmkr1993/pro-cinematic-studio** — owner-licensed/proprietary Claude Code plugin; requires Higgsfield and ElevenLabs connectors. We will not copy or redistribute its proprietary contents.

## Critical hardware and cost reality

The OpenSourceHiggsfield deployment manifest targets an NVIDIA RTX 5080/5090-class GPU with at least 16 GB VRAM and large model files (including LTX-2.5 22B). GitHub-hosted CPU runners cannot run that full open-weight generative video stack at production quality. Its CPU fallback is useful for testing the camera/relight/FFmpeg processing pipeline, but it is not equivalent to neural text-to-video generation: the inspected implementation starts from bundled showcase images and performs deterministic tensor/image operations and a short depth-warp animation.

The official Comfy-Org Cinematic Studio also is not a free alternative: its README explicitly requires a Comfy Router API key and credits, and it generates images through FLUX.2 Pro.

## What this branch tests

- Clones the pinned MIT upstream into the GitHub Actions runner (no source copied into the production branch yet).
- Installs CPU-only PyTorch and the upstream Python dependencies.
- Runs the upstream automated test suite.
- Attempts one CPU fallback video and uploads any MP4/PNG outputs as a short-lived GitHub Actions artifact.

A passing CI test proves that the upstream app's CPU code path runs on GitHub Actions. It does **not** prove that LTX/FLUX model inference is available, that a GPU workflow is available on GitHub, or that the output is production-ready.

## Next integration gate

Only after the test is inspected should we merge or vendor the UI/backend into Runner. For real neural video generation we need a GPU inference endpoint (self-hosted GPU runner or a provider), compatible model weights, and an explicit cost/usage budget. No paid API or model service should be called without Rahul's approval.
