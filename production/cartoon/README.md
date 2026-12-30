# Cel Studio cartoon-film test

Upstream: https://github.com/scorpile/CartoonAI
Pinned revision: ebda4deae5753768e5b42136981799b6fcdbf466
License: MIT

This branch evaluates Cel Studio's deterministic 2D cut-out puppet renderer. It uses the upstream Three Bears episode as a visual/rig test, then adds an English narration track and timed captions in the finishing stage. The upstream engine itself is silent and has no lip-sync; narration is a separate editorial layer.

The render is performed on a GitHub Actions Linux CPU runner. No paid video/image-generation API is used.
