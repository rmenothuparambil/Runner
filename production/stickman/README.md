# Stickman clone experiment

This branch evaluates the public [AI Stickman Series Factory](https://github.com/ajaach4-lgtm/ai-stickman-series-factory) in a clean GitHub Actions runner.

- No Gemini API key is used: a fixed six-scene storyboard is submitted directly to the renderer.
- Target: 30-second, 720x1280 MP4 with simple synthesized dialogue, plus metadata and a contact sheet.
- The upstream renderer draws SVG stick figures and adds slow zoom/pan movement. It is a lightweight 2D animatic, not fluid character animation or AI-generated cinematic footage.
- Workflow: `.github/workflows/stickman-clone-test.yml`
