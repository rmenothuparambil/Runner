# Bloodshot code-first film smoke test

This branch tests Anomaly's MIT-licensed Bloodshot engine independently of the Zach D Films test.

- Upstream: https://github.com/anomalyco/bloodshot
- Pinned upstream revision: `a15d4dbf1c6e26d705973619e7c5dc6416691606`
- Baseline: upstream Celadon 3D path-traced ceramic study.
- Custom scene: `milo.blood`, a code-authored stylized character, gift and golden star, compiled as its own Bloodshot film.
- Render target: 640x360 MP4, 2 seconds, 4 spp CPU trace for a manageable CI smoke test.
- Workflow: `.github/workflows/bloodshot-code-film-test.yml`
- Artifact: `Bloodshot-Celadon-3D-Preview`

Bloodshot is code-first 3D/motion-graphics software, not a prompt-to-video neural model. Windows support is experimental; this test runs on Ubuntu GitHub Actions so it does not depend on the user's 8 GB Windows laptop.

The first test deliberately uses the upstream Celadon scene rather than claiming a custom children's film is ready. Once the renderer passes and the output is visually inspected, we can write a custom Milo story scene in Blood and render it through the same pipeline.
