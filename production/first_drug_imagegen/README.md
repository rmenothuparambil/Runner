# First Drug — reference and composition-guided still-image test

This branch tests still-image generation only.

## Current experiment
- Downloads the original 50-frame reference pack from workflow run 53163135470 and extracts the character/style reference crop.
- Uses Stable Diffusion 1.5 with the Canny ControlNet checkpoint `lllyasviel/control_v11p_sd15_canny` and official h94 IP-Adapter weights `ip-adapter_sd15.bin`.
- Creates five separate hand-drawn composition maps: party doorway, brain/reward pathway, memory corridor, tolerance bedroom, and recovery stairs.
- Uses each guide to control the broad scene layout and protagonist placement/pose.
- Supplies the extracted protagonist crop to IP-Adapter at scale 0.70 and repeats a written character/style bible across prompts.
- Generates at 512x288 on CPU and enlarges previews to 1280x720.
- Archives the guide maps, character crop, original frame, five outputs, contact sheet and diagnostics.

## Important limitations
This experiment combines Canny ControlNet composition maps with the official h94 IP-Adapter character-reference input. It is intended to improve recurring character appearance, but it is not a guarantee of perfect identity consistency. The five outputs must be inspected before scaling to 50 or localizing to the user's 8 GB CPU-only machine.

## Run
Workflow: .github/workflows/first-drug-imagegen-repo-test.yml
