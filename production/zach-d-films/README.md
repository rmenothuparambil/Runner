# Zach D Films integration smoke test

This isolated branch evaluates the MIT-licensed `zach-d-films` Three.js engine in Runner without disturbing the existing production-video-pipeline branch.

## Test
- Six-second vertical 3D cartoon scene: Milo discovers a glowing star in a gift box.
- Uses the upstream procedural character rig, lighting, post-processing, camera and render engine.
- Uses FFmpeg for final H.264/AAC MP4 and eSpeak NG for temporary narration.
- No paid API, hosted model, GPU service, or API key is used.
- GitHub Actions runner renders with software WebGL (SwiftShader). This is a feasibility preview, not a claim of cinematic quality or a three-minute production result.

## Run
The workflow runs on a push to this branch when its workflow or scene file changes. It can also be started manually from Actions:
`.github/workflows/zach-d-films-milo-test.yml`.

The output is uploaded as the Actions artifact `Milo-Zach-3D-6s-Preview`.

## Upstream
- Repository: https://github.com/artemnovitckii/claude-animation-skills
- Pinned revision: `e225238a715e5533c0c8f1579eb159a2b849760a`
- Upstream skill: `skills/zach-d-films`
- MIT license; upstream license is retained in the cloned source at render time.

The upstream engine is cloned at a pinned revision during the workflow rather than copied wholesale into this branch. Our custom shot plan and workflow remain versioned here.
