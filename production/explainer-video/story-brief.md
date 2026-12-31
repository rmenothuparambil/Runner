# Production test script — A One-Way Ticket on the Wind

**Engine:** https://github.com/doorlessai/explainer-video  
**Style:** `teded-editorial-cutout` — hand-painted editorial paper theatre  
**Test render:** 8 seconds, 16:9, 24 fps, silent, 960×540 preview render.

## Logline
A tiny dandelion-seed traveller with a red suitcase waits in a quiet orchard. A gardener's breath catches its parachute; the seed lifts into the breeze and begins an unexpected journey.

## Timed direction
- **0.0–1.5s — Establish:** layered orchard, distant cow and fence; gardener holds an open palm. The seed traveller and suitcase must read clearly.
- **1.5–2.7s — Anticipation:** gentle push-in; gardener leans forward; leaves and grass react to the breeze.
- **2.7–4.5s — Lift:** one visible breath ripple crosses frame. White filaments spread and the striped canopy unfolds; suitcase swings naturally.
- **4.5–6.5s — Flight:** traveller rises diagonally; canopy ribs flex; orchard parallax creates depth.
- **6.5–8.0s — Hero hold:** airborne traveller against the orchard, no title card or ending text.

## Visual direction
Warm sage orchard, terracotta and cream paper shapes, visible paper grain, inked outlines, layered cutout depth and deliberate easing. Favor readable silhouettes and clear action.

## Quality gates
1. Character is identifiable at phone size.
2. Parachute visibly unfolds and character travels through space.
3. Meaningful frame-to-frame animation, not a slideshow.
4. Foreground, middle-ground and background depth.
5. Coherent outlines and colors; no clipping or malformed limbs.
6. Inspect MP4, poster, animated WebP and contact sheet before judging.

## Implementation note
This is deterministic code animation, not generative AI footage. The upstream template already authors the orchard, gardener, traveller and canopy animation. The baseline renders its opening eight seconds unchanged to measure the template before custom scene development.
