# First Drug — detailed still-image generation test

This branch tests still-image generation only.

## Current five-image benchmark
- Downloads the original 50-frame reference pack from workflow run 53163135470.
- Uses the first original frame to inspect the supplied visual direction and extracts a character reference crop for the artifact.
- Generates five distinct 16:9 scenes with Stable Diffusion 1.5 using detailed scene-specific prompts.
- Repeats a written character bible (ivory round head, dot eyes, charcoal hoodie and slim dark trousers) and a style bible (hand-drawn 2D editorial documentary, navy/charcoal, amber and restrained crimson).
- Uses fixed seeds for repeatable comparisons.
- Generates at 512x288 on CPU and enlarges previews to 1280x720.
- Saves the five images, contact sheet, original reference, character crop and diagnostics.

## Important limitation
This is a text-to-image baseline. It does not yet use IP-Adapter or guarantee the exact same character identity across scenes. Earlier IP-Adapter integration attempts failed with a Diffusers attention-processor compatibility error. This version avoids reusing the first reference frame as the image-to-image starting composition, because that caused all scenes to inherit the same framing and poor detail. The next milestone is to compare these five outputs and then repair true image-reference conditioning before scaling to 50.

## Run
Workflow: .github/workflows/first-drug-imagegen-repo-test.yml
