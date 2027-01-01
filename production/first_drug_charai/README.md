# First Drug — CharAI reference-animation experiment

This experiment uses the first 50-frame 16:9 render as the art-direction reference and tests the open-source CharAI deterministic 2D character-animation engine.

## Why CharAI
- Character design is a reusable skin file, not regenerated per shot.
- Timed scripts direct body actions, facial moods, gestures and camera movement.
- It renders transparent video, so original cinematic backgrounds can be composited separately.
- Node + Chrome + FFmpeg; no diffusion model or GPU is required for the character animation engine.

Upstream: https://github.com/riponcm/CharAI (Apache-2.0 engine; check individual character assets for their own licence).

## Reference inputs
The workflow downloads our previous GitHub Actions artifact `first-drug-50-original-16x9-frames`, extracts a crop from `frame_01.png`, and stores it beside the preview. The custom `firstdrug.js` skin translates the reference's cream round head, tiny dark eyes, charcoal hoodie, dark trousers and thin dark limbs into CharAI's stick-figure system. The room background is recreated with original code using the same navy / charcoal / muted amber visual palette.

## Output
- `first-drug-charai-test.mp4`: 12-second 1920x1080 (16:9) composite
- `character-frames/`: transparent 1920x1080 PNG character frames
- `background.png`: original room backdrop
- `reference-character-crop.png`: crop from our generated frame used as art-direction reference

Successful smoke test: GitHub Actions run https://github.com/rmenothuparambil/Runner/actions/runs/53164948448. The 12-second preview is 1920x1080 H.264 MP4. This is a deterministic animation test, not an image-to-video diffusion model. The engine draws character motion consistently; backgrounds and scientific brain visuals remain separate layers to be authored and composited.
