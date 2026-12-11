# Clone one effect: the procedure

Use this for each effect the user picked. One effect per helper agent. The finished example to copy is `effect-library/grade-slider/` (effect.json, fragment.html, spec.md, spec.json, match.json) with its check script at `examples/grade-slider-study/check.py` in the plugin folder (the lead gives you the full path). That example's source frames are not shipped: copy its pattern, don't run it.

Paths below are relative to the workspace folder (the one holding `effect-library/` and `clone-sessions/`). `fx` means the full launcher command the lead gives you (`"<plugin>/engine/fx"`).

## Ground rules

- **Python:** run your own scripts with `fx py <script.py>` (the private Python, with numpy, OpenCV and PIL). System python has no numpy.
- **Don't edit shared code:** the engine's code (`${CLAUDE_PLUGIN_ROOT}/engine/`), and other effects' folders. If a shared script blocks you, work around it inside your own study folder and say what's missing in your report.
- **Don't rebuild `gallery.html`.** The lead does that once at the end.
- **Creator content never goes in the library.** No frames, footage, audio, logos, profile photos, other creators' reels, or brand marks. Rebuild graphics as your own SVG/CSS. Where the original shows other people's images or app icons, make them a param (a list of image paths) with neutral placeholder art you draw yourself (flat shapes, gradients, simple glyphs). Their handle or name in on-screen text becomes a placeholder like `@yourhandle`.
- **Deterministic renders:** no `Math.random`, `Date.now`, timers or `.play()`. For "random" jitter use a seeded function written in the fragment.
- **Frames are 0-based.** Frame f shows at t = f/30. Positions are fractions of width (x) or height (y). The source frames are 720x1280.

## Inputs

- Candidate entry: `clone-sessions/<session>/candidates.json`, your id. It holds the frame window, description, trigger and doubts.
- Every frame: `clone-sessions/<session>/frames/f00000.jpg` ... (720x1280).
- Words: `clone-sessions/<session>/words.json`. Audio hits: `scan/signals.json` → `audio_hits` (strength > 3 is a real hit; 1 to 2.5 is usually speech).
- Gridded tiles for looking: `fx scan tiles clone-sessions/<session> --from F0 --to F1 --cols 6 --tile-w 240 --grid --tag <id>` → `scan/tiles/<id>-f*.jpg`. Read them with the image viewer. Zoom by cropping frames with PIL into your scratch folder.
- Measuring helpers: `measure.py` in the engine. In your check script: `sys.path.insert(0, os.environ["EFFECT_CLONER_ENGINE"] + "/scripts"); import measure as M` (copy the top of the example `check.py`), and run it with `fx py check.py`. Look at the function list first (`grep -n "^def \|^class " measure.py`). It has frame loaders, line finders, color masks, boxes, centroids, ΔE, the GSAP ease table, `fit_motion`, `onset`/`offset`, and the `Metric`/`Match` scoring that writes `match.json`.

## Steps

1. **Study (look).** Make tiles for the window ±6 frames. Find the exact first and last frame, every layer, and what moves. Note what you're unsure about.
2. **Study (measure).** Measure every moving thing per frame on the original: position, size, rotation, opacity, color. Fit each motion with `fit_motion` against the GSAP eases (try two segments if one fits badly, like the grade slider's slide-in plus settle). Get exact colors from flat areas (median over a patch, `hex_of`). Guess the font from glyph shapes, and pick the closest bundled font (list below).
3. **Write the effect** in `effect-library/<id>/`:
   - `effect.json`: copy the grade-slider shape. Keys: id, name, what (one plain sentence), version 1, status "draft", recipe, tags, fps 30, duration_s, needs, trigger, params (each with a default, label, type, and min/max for numbers), brand_slots (var, original, used_for), layers, source (url, creator, frames, credit_only true), match null, variants [].
   - `fragment.html`: the markup, CSS and one `<script>` calling `FX.effect('{{UID}}', {{AT}}, {{PARAMS_JSON}}, function (tl, P, U) {...})`. Times in the build function are relative to the effect start. Write them as `U.f(n)` frames.
   - `assets/`: your own SVG/PNG/LUT files only. Refer to them as `{{ASSET}}/name.svg`.
4. **Write the spec:** `spec.md` (plain words, a timing table, every claim cites frames like `(f214, f217)`) and `spec.json` (keys: frames, trigger, sound, keyframes, layers, geometry, colors, font, brand_slots, each claim object carrying non-empty `refs`). Trip-ups go at the end of spec.md.
5. **Rebuild and check** in `clone-sessions/<session>/studies/<id>/`:
   - job files for `render.py`, plus `check.py` that renders, measures the same features on the original window and the rebuild, and writes `match.json` with `measure.Match`. Align rebuild frame `RB0` to the original's first frame.
   - Plates: `{"test":"split"}` (dark top, light bottom), `{"test":"gray"|"light"|"dark"}`, `{"still":"some.jpg"}` (one frozen frame, useful for treatments), or `{"src": "...", "start": s}` for a real clip. The user's own test clip is the one `effect-library/library.json` names under `preview.plate` (a path relative to the library).
   - A frozen original frame is fine as a study plate (it stays in the session folder, never in the library).
6. **Tune.** Up to 3 rounds of changing params or timings to pass. Fix the measurement first if it's the measurement that's noisy (the grade slider's handle size had to be measured by area).
7. **Compare page:** `fx compare clone-sessions/<session>/studies/<id>`.
8. **Log it:** `fx library --lib effect-library add effect-library/<id> --match clone-sessions/<session>/studies/<id>/match.json`. It renders the preview on the test clip and validates. Fix every ERROR it prints.

## The check: what to measure and the limits

Limits (frozen after the first effect):
- start and end within **1 frame**
- position or geometry within **2% of the frame** (0.02) at every frame
- angle within **2 degrees**
- scale within **3%**
- flat colors within **ΔE 6**
- opacity curves within **0.35** per frame, with onset and offset frames within 1

Methods:
- **feature**: shapes, positions, timing and colors measured by the same code on both. Use this when the original sits on the creator's moving footage.
- **pixel**: straight ΔE or SSIM, only where the original background is flat or still (title cards, solid panels, flashes, or a treatment checked on a frozen frame).

Every metric carries its method. Skip frames only with a written reason (in the metric's `note`), such as the creator's own panel covering the measured thing.

If it still fails after 3 rounds: log it anyway with the failing numbers. Never adjust a limit to pass.

## Fragment rules (HyperFrames 0.10.33)

- Everything the fragment adds must be a **direct child of the root**. A wrapper div per layer is fine, but each top-level element needs `class="clip"` (videos don't), `data-start="{{AT}}"`, `data-duration="{{DUR}}"` and its own `data-track-index="{{TRACKn}}"` (n = 0..9, one per top-level element).
- IDs are `{{UID}}-part`. Use `U.$('part')` in the script. Scope CSS by `#{{UID}}-...` or `[data-fx="{{UID}}"]`.
- Sizes scale with the frame: `calc({{W}}px * 0.05)`, `calc({{H}}px * 0.02)`. Never hard-code pixels.
- Brand slots: write colors and fonts as `var(--brand-accent, #original)`. Available: `--brand-primary`, `--brand-secondary`, `--brand-accent`, `--brand-surface`, `--brand-text`, `--brand-text-inverse`, `--brand-muted`, `--brand-alert`, `--brand-font-heading`, `--brand-font-display`, `--brand-font-serif`, `--brand-font-body`, `--brand-font-mono`, `--brand-logo`.
- Text params: `{{P.name}}` puts a param into the markup (HTML-escaped). In the script, use `P.name`.
- Treatments that change the video: add `"video"` to `needs` and put a `<video src="{{SRC}}" data-media-start="{{SRC_AT}}" data-start="{{AT}}" data-duration="{{DUR}}" data-track-index="{{TRACK0}}" muted playsinline>` copy of the clip in the fragment, then transform, clip, filter or color-grade that copy. Color grading: `data-color-grading='{"preset":"bright-pop","intensity":1}'` or a LUT (`{"lut":{"src":"{{ASSET}}/x.cube","intensity":1}}`). Run `npx -y hyperframes@0.10.33 media-treatment --capabilities --json` for every option (exposure, contrast, temperature, vignette, grain, blur, pixelate, bloom, retro-glitch and more).
- Transforms on the video copy (scale, translate, rotate, clip-path, CSS filter) all work. GSAP animates them.
- Bundled fonts (by name, no download): Inter, Montserrat, Outfit, Nunito, Oswald, League Gothic, Archivo Black, Space Mono, IBM Plex Mono, JetBrains Mono, EB Garamond, Playfair Display, Source Code Pro, Noto Sans JP, Roboto, Open Sans, Lato, Poppins.
- HyperFrames seeks the timeline with callbacks off, so `onUpdate`, `onComplete` and `call()` never fire in a render. To draw per frame, tween a property on a plain object whose setter does the drawing, or tween CSS directly.
- Effect time × fps can land a hair under a whole frame (6.99999). Round to the frame where a hard switch must land on an exact frame.
- `measure.Metric` per-frame values must be a number or None per integer frame key. For multi-part data, store the worst part per frame. In measure.py's ease table `power2` is cubic, as in GSAP.
- GSAP 3.14 is loaded. Eases by name: power1-4, sine, expo, circ, back(n), elastic(a,p), "none", `.in/.out/.inOut`.
- Cutouts (things behind the person): `needs: ["matte"]` and use `{{MATTE}}` / `{{MATTE_AT}}`. Read `references/cutout.md` first.

## Report back (to the lead)

Keep it short: the id, PASS or FAIL with the count, the 1 to 3 worst metrics, anything you guessed ([INFERRED]), anything you left out on purpose (creator content), and any shared-script problem you hit.
