# First Drug — reference-conditioned image generation test

This branch tests still-image generation only.

## What changed in the corrected run
- Downloads the original 50-frame artifact from workflow run 53163135470.
- Uses the supplied original frame as a character/style reference, extracting a portrait crop without stretching it.
- Runs Stable Diffusion 1.5 with the actual h94/IP-Adapter SD 1.5 checkpoint loaded through Diffusers. This is genuine image conditioning, unlike the previous SD-Turbo img2img test.
- Generates five different 16:9 scenes at 512x288, then upscales the previews to 1280x720.
- Saves the full reference frame, character crop, contact sheet, and diagnostics as an artifact.

## Important limitation
The GitHub runner is CPU-only. This is a functional integration and visual-quality test, not a production-speed GPU render. IP-Adapter is used for reference/style guidance; it does not guarantee perfect character identity. Review the five images before scaling to all 50.

## Run
Workflow: .github/workflows/first-drug-imagegen-repo-test.yml
