# Integrated 20-second voice + video test

The workflow exercises the requested stack in one build:

1. Edge TTS: `en-US-AnaNeural` English narrator and `ml-IN-SobhanaNeural` Malayalam character line.
2. faster-whisper: verifies both language segments and produces timed SRT subtitles.
3. Remotion: renders a 4-second animated opening.
4. HyperFrames: renders a 16-second seekable animated forest scene.
5. FFmpeg: joins the visual sections, mixes dialogue with original ambience, burns subtitles and exports MP4.

No paid generation API is used. Visuals are original procedural 2D animation, not AI-generated live-action or cinematic 3D footage. GitHub-hosted Ubuntu performs the render, not the user's laptop.
