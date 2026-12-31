# Production test script — A One-Way Ticket on the Wind

**Engine:** doorlessai/explainer-video  
**Style:** `teded-editorial-cutout` — hand-painted editorial paper theatre  
**Test render:** 8 seconds, 16:9, 24 fps, silent, 960×540 preview render  
**Purpose:** judge the engine's character animation, layered illustration, movement, staging and visual polish before spending time on a longer film.

## Logline
A tiny dandelion-seed traveller with a red suitcase is waiting in a quiet orchard. A gardener's breath catches its parachute; the seed lifts into the breeze and begins a journey.

## Timed shot direction
- **0.0–1.5s — Establish:** wide orchard, hand-painted trees, distant cow and fence. Gardener holds a palm open; tiny seed traveller and suitcase are readable in the foreground.
- **1.5–2.7s — Anticipation:** gentle camera push. Gardener leans forward and takes a breath; leaves and grass respond to a light breeze.
- **2.7–4.5s — The lift:** one clear breath ripple crosses frame. The seed's white filaments spread, then the striped paper canopy unfolds. The suitcase swings naturally.
- **4.5–6.5s — Flight:** the traveller rises and drifts diagonally; canopy ribs flex subtly; orchard parallax gives depth. Keep the character large enough to read on a phone.
- **6.5–8.0s — Button:** hold a clean hero composition with the traveller airborne against the orchard; no title card and no ending text.

## Visual direction
Warm muted sage orchard, terracotta and cream paper shapes, visible paper grain, inked outlines, layered cutout depth, deliberate easing, restrained secondary motion. Prioritize clear silhouettes and readable action over decorative clutter.

## Quality gates
1. Is the seed character clearly identifiable at phone size?
2. Does the parachute visibly unfold and the character move through space?
3. Are there meaningful frame-to-frame changes, not a slideshow?
4. Does the scene have foreground/midground/background depth?
5. Are outlines, colors and paper texture coherent, with no clipping or broken limbs?
6. Inspect the full MP4, poster, animated WebP and contact sheet before judging.

## Important implementation note
This is a deterministic code-animation test, not generative AI footage. The upstream demo already contains the orchard, gardener, traveller and unfolding canopy animation. The current test renders the opening eight seconds of that authored scene without changing its source art, so this first pass measures the actual template. A follow-up pass can customize the scene once the baseline is visually reviewed.
