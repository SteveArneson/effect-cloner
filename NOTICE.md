# Credits and licenses

Effect Cloner's own code, docs and starter effects are under the MIT license (see `LICENSE`).
It stands on these open-source projects. None of them is copied into this plugin: setup downloads each one
onto your Mac from its official source the first time, under its own license.

- **HyperFrames** by HeyGen, Apache License 2.0. Turns each effect (HTML and CSS) into video.
  https://github.com/heygen-com/hyperframes . Pinned to version 0.10.33, run with `npx`.
- **MediaPipe** by Google, Apache License 2.0. The "selfie multiclass" person-cutout model, used for effects
  that pass behind the person. https://ai.google.dev/edge/mediapipe . Downloaded from Google's model storage.
- **GSAP** (GreenSock Animation Platform), loaded by the renderer from the jsDelivr CDN at render time, under
  the GSAP Standard License ("no charge"). https://gsap.com/standard-license
- **whisper.cpp** by Georgi Gerganov and contributors, MIT license, with OpenAI Whisper model weights (MIT).
  Finds when each word is spoken. https://github.com/ggml-org/whisper.cpp
- **FFmpeg**, LGPL/GPL, installed by Homebrew. https://ffmpeg.org
- **OpenCV, NumPy, SciPy, scikit-image, Pillow**, BSD-style and similar licenses, installed with uv into a private
  Python on your Mac.
- **uv** by Astral, Apache 2.0 / MIT. **yt-dlp**, Unlicense (optional).
- **Apify** (optional). A paid web-scraping service with a free tier. Used only if you add your own key.

## About the starter effects

The 20 starter effects are original rebuilds, in HTML, CSS and SVG, of common motion-graphics techniques.
They hold no footage, frames, audio, logos or likeness of any creator. Their previews were rendered on a
generated background.

## Your responsibility when cloning

Effect Cloner copies *technique* (timing, motion, layout), never content. When you clone from someone's reel,
the downloaded reel stays on your Mac in `clone-sessions/` for study only. Don't publish another creator's
footage, and check the terms of the platform you download from.
