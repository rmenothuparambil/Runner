# Sculta Rust 3D integration proof

This branch tests Sculta (the project formerly called Forma) as a **geometry and GLB asset producer**, not as a full Blender replacement.

- Input: `jungle-cradle.sculta`
- Sculta outputs: `jungle-cradle.glb` and its zero-GPU studio PNG
- Independent preview route: Three.js + Playwright/Chromium camera orbit, encoded to a 10-second silent MP4
- Workflow: `.github/workflows/sculta-rust-10s-preview.yml`

Sculta does not supply character rigging, animation timelines, physics or a cinematic video renderer. The camera move is deliberately performed by a separate Three.js route after Sculta creates the mesh.

The wider Runner engines remain separate. The next integration stage will adapt Sculta-produced assets to Bloodshot, Cel Studio, CineCode, HyperFrames, Motion Canvas, PaperCut, Stickman, Zach D Films, Explainer Video and the full Blender comparison route. Each adapter must retain its own renderer and story script; no shared render pipeline is substituted.
