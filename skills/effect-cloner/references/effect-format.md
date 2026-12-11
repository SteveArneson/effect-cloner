# Effect format

One folder per effect: `effect-library/<id>/`. The id is lowercase words joined by hyphens and matches `effect.json`'s `id`.

## Files

- `effect.json`: what the effect is and its settings (below).
- `fragment.html`: the effect itself (markup, CSS, one script), with placeholders that `render.py` fills.
- `assets/`: the effect's own files (SVG, PNG, LUT `.cube`, fonts). Referenced as `{{ASSET}}/name`.
- `spec.md` and `spec.json`: the frame-by-frame study. Every claim cites frames.
- `match.json`: the strict check's numbers (no images).
- `preview.mp4` and `poster.jpg`: small looping preview on the user's preview clip, made by `library.py`.

## effect.json

```json
{
 "id": "grade-slider", "name": "Grade slider",
 "what": "One plain sentence: what you see.",
 "version": 1, "status": "draft",
 "recipe": "overlay | treatment | cutout | other",
 "tags": ["..."],
 "fps": 30, "duration_s": 1.0917,
 "duration_from_params": "0.2083 + hold + 0.1583 + tail",
 "needs": ["video", "matte"],
 "trigger": {"kind": "word | beat | time", "offset_s": 0.0, "note": "..."},
 "params": {"name": {"type": "number | string | bool | json | list", "default": 0.5, "min": 0, "max": 1, "unit": "s", "label": "..."}},
 "brand_slots": [{"var": "--brand-accent", "original": "#cfe8da", "used_for": "..."}],
 "layers": ["bottom to top"],
 "source": {"credit_only": true, "note": "Original rebuild of a common motion-graphics technique. Holds no footage, frames, audio or logos from any creator."},
 "match": {"pass": true, "passed": 18, "metrics": 18, "failed": []},
 "variants": []
}
```

- `duration_from_params` (optional): arithmetic over number params (`+ - * /`, `min`, `max`). Use it when params change the length. A placement can also pass `duration`.
- `needs`: `video` = the effect transforms a copy of the clip (it needs a real video under it). `matte` = it needs the person cut out.
- `status`: `draft` until the user approves the compare page. `library.py status <id> verified` refuses if the check didn't pass.

## Placeholders in fragment.html

| Placeholder | Filled with |
|---|---|
| `{{UID}}` | unique id for this placement (`fx1`, `fx2`...). Prefix every element id with it. |
| `{{AT}}`, `{{DUR}}` | start time and length in seconds |
| `{{SRC}}`, `{{SRC_AT}}` | the clip's path inside the project and the clip time at the effect start |
| `{{MATTE}}`, `{{MATTE_AT}}` | the person-only video and its start time (cutouts) |
| `{{W}}`, `{{H}}`, `{{FPS}}` | frame size and rate |
| `{{ASSET}}` | this effect's assets folder |
| `{{TRACK0}}` to `{{TRACK9}}` | track indexes for this placement's layers (higher draws on top) |
| `{{PARAMS_JSON}}` | all params as JSON (for the script) |
| `{{P.name}}` | one param's value (strings are HTML-escaped) |

## Media params (the user's own images or videos)

Give a param a path to a local file (or a list of paths), relative to the job file, the current folder, or absolute. `render.py` copies each one into the project's `assets/_media/` and passes the new path to the fragment, because HyperFrames only loads files inside the project. In the fragment, use the value as a `src`. Defaults that point at the effect's own art use `{{ASSET}}/name`.

Renderer notes: `render.py`'s base CSS makes top-level `<video>` elements full-frame. A sized video needs a more specific selector (`#{{UID}}-card1`). HyperFrames doesn't draw `box-shadow` on a `<video>`, so put shadows on a separate layer underneath.

## Brand slots

Colors and fonts are written `var(--brand-<slot>, <original>)`. With no brand file the original shows. A brand file (`templates/brand.example.json`) sets any of: primary, secondary, accent, surface, text, text-inverse, muted, alert, and fonts heading, display, serif, body, mono, plus a logo (`--brand-logo`, a CSS `url()`).

## The script

```js
FX.effect('{{UID}}', {{AT}}, {{PARAMS_JSON}}, function (tl, P, U) {
  // tl: GSAP timeline, 0 = effect start.  P: params.  U: helpers
  // U.$('part') -> #{{UID}}-part   U.f(n) -> n frames in seconds   U.W, U.H, U.fps   U.px(frac, 'w'|'h')
});
```
