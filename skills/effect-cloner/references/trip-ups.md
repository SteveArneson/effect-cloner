# Trip-ups

Things that went wrong while building this, and the fix.

- **Frame stepping does nothing in the pick or compare page.** Python's built-in web server can't serve byte ranges, so the browser can't seek video. Use `fx serve`.
- **Pages opened straight from disk don't play video in some in-app browsers.** Serve them over localhost.
- **System `python3` has no numpy.** Run tools through `fx`, and your own scripts with `fx py <script.py>`.
- **Phone clips are HDR with uneven frame timing.** `fetch.py` makes a Rec.709, constant-frame-rate working copy. Study and render only the working copy.
- **Whisper word starts run early.** Place word-triggered effects at start + 0.10 s, or snap to the audio onset.
- **One spring ease didn't fit a slide-in.** `back.out` missed a frame by 2% of the width. Two segments (slide past, then settle) fit 4x better. Try segments when one ease's error is high.
- **A size check jumped between runs.** Edge pixels of a small disc blur at 720 px. Measure size by area, not by the box.
- **The creator's own panel hid the measured thing on some frames.** Skip those frames with a note in the metric. Never skip without a reason.
- **HyperFrames clip visibility at the last frame is ambiguous between its docs.** Keep `data-duration` a little past the last visible frame.
- **Treatment effects need a real video under them.** `render.py` refuses a flat plate for effects that need `video` or `matte`.
- **Person cutouts:** see `cutout.md`. Dark clothes on a dark wall leave soft spots at the edges.
- **An effect placed exactly on a frame boundary (for example `at` 0.5 at 30 fps) can start one frame late.** Frame time n/30 can land a hair under the effect's start in floating point. Effects that need a hard switch on an exact frame put it a fraction of a frame early (for example `at` 0.498333, or a switch at f210.9). The renderer writes times to 6 decimals. Changing it to shift every effect would have meant re-checking every effect, so it doesn't.
- **The scan's whole-frame zoom estimate can miss or invent framing changes** when a big static overlay (like a checklist panel) covers much of the frame. Before calling something a punch-in or zoom, measure scale on an empty, overlay-free patch of the background on both sides of the cut. Example: apparent "punch-in cuts" can turn out to be the speaker leaning in and out.
- **CSS `font:` shorthand resets `line-height`.** Put `line-height` after it.
- **`media-treatment --capability` names:** the vignette and grain area is `finishing`, glitch is `retro-glitch`. Run `--capabilities --json` for the list.
