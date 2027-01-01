# First Drug — Image-generation repository test

This branch tests the image-generation path, not animation.

## Objective
Use the original 50-frame art pack as a visual anchor and generate three new scene illustrations. The test uses a CPU Diffusers image-to-image pipeline (SD-Turbo) to check whether the existing protagonist and palette can be carried into new scenes. It also clones and records the exact commits of three candidate ComfyUI repositories:
- ComfyUI-ImageSequencer — batch/prompt orchestration.
- ComfyUI-ZFRNodes — sequential story-frame generation.
- ComfyUI_IPAdapter_plus — reference-image conditioning nodes.

Important: the current GitHub Actions test does not claim to execute the ComfyUI custom nodes in a live ComfyUI graph. It validates their checkout and separately tests actual reference-guided image generation through Diffusers. IP-Adapter is listed for a subsequent GPU-capable test; this CPU run does not load IP-Adapter weights.

## Run
Workflow: `.github/workflows/first-drug-imagegen-repo-test.yml`

Output artifact: `first-drug-imagegen-repo-test`
