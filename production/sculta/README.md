# Sculta Rust 3D integration proof — forest river landscape

This branch tests Sculta as a small scripted 3D geometry and GLB asset producer, not as a full Blender replacement.

- Sculta creates the timber footbridge deck as a GLB.
- The independent Three.js route builds the surrounding forest valley: winding river, layered mountains, fir trees, rocks, flowers, stepping stones, lighting and camera movement.
- Playwright/Chromium renders a 10-second silent 1280×720 MP4; FFmpeg encodes it and creates a contact sheet.
- Workflow: `.github/workflows/sculta-rust-10s-preview.yml`.

Sculta does not supply character rigging, animation timelines, physics or a cinematic video renderer. This preview intentionally keeps its asset-generation role separate from the Three.js landscape route. The wider Runner engines remain separate; each future adapter must retain its own renderer and story script.
