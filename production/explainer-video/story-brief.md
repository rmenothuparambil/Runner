# Explainer Video short-story test

## Working title
**A One-Way Ticket on the Wind**

## Story beat for the first preview
A tiny dandelion seed with a traveler's suitcase waits on a gardener's palm. The gardener blows gently; the seed lifts away, its white parachute filaments unfurl into a striped paper canopy, and the little traveler begins an unexpected journey.

## Engine and style
- Engine: https://github.com/doorlessai/explainer-video
- Style template: `teded-editorial-cutout` (TED-Ed-inspired rich editorial cutout / paper theatre).
- Source demo title: "A One-Way Ticket on the Wind".
- Preview: first 8 seconds, silent, 16:9, 24 fps, half-scale capture (960x540).
- No AI image/video generation and no paid API calls. This is a deterministic Three.js + Canvas rendering test.

## Review checklist
1. Confirm the seed character and suitcase are readable at phone size.
2. Confirm the canopy visibly unfolds and the seed lifts, rather than looking like a static slide.
3. Check paper grain, color contrast, edge detail and camera composition.
4. Inspect the rendered MP4 and contact sheet before calling it a successful preview.

## Provenance
The upstream repository is MIT-licensed. This branch clones the upstream repository during GitHub Actions rather than copying its entire engine into Runner. The tested upstream commit is recorded in the workflow logs.
