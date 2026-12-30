# Motion Canvas 10-second scene test

A fresh Motion Canvas 2D scene with a running character, moving landscape, rising moon, rotation and animated end title. This branch is intentionally separate from the previous Stickman and Blender tests.

The official Motion Canvas renderer is driven from its editor's Video Settings panel. The upstream documentation describes the UI render/export flow, not a stable headless CLI command. This branch therefore starts with a buildable scene; automated MP4 export is gated on verifying a supported headless render interface rather than inventing a command.

Build note: Vite config now uses Node createRequire for the CommonJS plugin export.
