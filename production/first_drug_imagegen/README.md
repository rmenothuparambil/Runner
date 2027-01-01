# First Drug — reference and composition-guided still-image test

This branch tests still-image generation only.

## Current experiment
- Downloads the original 50-frame reference pack from workflow run 53163135470 and extracts the character/style reference crop.
- Uses Stable Diffusion 1.5 with the Canny ControlNet checkpoint `lllyasviel/control_v11p_sd15_canny`.
- Creates five separate hand-drawn composition maps: party doorway, brain/reward pathway, memory corridor, tolerance bedroom, and recovery stairs.
- Uses each guide to control the broad scene layout and protagonist placement/pose.
- Repeats a written character and style bible across prompts.
- Generates at 512x288 on CPU and enlarges previews to 1280x720.
- Archives the guide maps, character crop, original frame, five outputs, contact sheet and diagnostics.

## Important limitations
This is stronger composition guidance than prompt-only generation, but it is not yet an identity-locked character workflow. Canny ControlNet guides edges and layout; it does not guarantee the exact same character face/clothing across scenes. IP-Adapter was attempted earlier but failed in the Diffusers attention processor. Review the five outputs before scaling to 50 or localizing to the user's 8 GB CPU-only machine.

## Run
Workflow: .github/workflows/first-drug-imagegen-repo-test.yml
