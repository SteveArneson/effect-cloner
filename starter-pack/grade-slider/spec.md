# Grade slider: motion spec

A before/after split. A thin light line with a round handle springs in from the right edge. Right of the line the clip shows a color grade. Left of it the clip stays as shot. Two small tags read BEFORE and AFTER. After a short rest the line sweeps off the left edge. The whole frame stays graded until the effect ends, then cuts back to normal.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f302 to f334. Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y).

## Trigger
- The line starts moving at f301.75, 0.07 s before the whisper start of the key word (10.14 s, f304). The word before it starts at f290. (f302, f304)
- To reuse: place the effect at the word's start + 0.10 s, or snap to the spoken onset.
- Sound: no separate sound effect. The audio hits at f304, f311, f315, f318 and f321 are speech syllables (strength 1.1 to 2.3, against 4.15 at f338 for the a following effect's pop).

## Timing (every frame measured, line x from a bright column in the top 30% of the frame)
| Phase | Frames | Motion | Ease (fit error) |
|---|---|---|---|
| Slide in | f301.75 to f304.75 | x 1.000 to 0.4319 (past the rest point) | sine.out (rmse 0.0017) |
| Settle | f305.5 to f307 | x 0.4319 to 0.4763 | power1.out (rmse 0.0009) |
| Creep | f308 to f319.5 | x 0.4763 to 0.4666 | linear (rmse 0.0004) |
| Exit | f320.5 to f324.25 | x 0.4666 to -0.0173 | sine.in (rmse 0.009) |
| Full grade | f325 to f334 | whole frame graded, no line | none |
| End | f335 | hard cut back to the ungraded clip | none |

Measured line x: f303 0.6542, f304 0.4750, f305 0.4292, f306 0.4528, f307 0.4750, f308 0.4736, f314 0.4681, f320 0.4639, f321 0.4542, f322 0.3889, f323 0.2139, f324 0.0347, f325 none. (f303 to f325)

A single back.out(1.7) fits worse (rmse 0.0076) and misses f306 by 2% of the width. That's why the slide-in and the settle are separate.

## Layers (bottom to top)
1. The clip, ungraded. (f310 left of the line)
2. A graded copy of the clip, clipped to the right of the line. (f310 right of the line, f328 whole frame)
3. BEFORE tag, clipped to the left of the line, so the line wipes it away on exit. (f321 to f323)
4. AFTER tag, clipped to the right of the line. (f314)
5. The line and the handle, drawn over both tags. (f306: the handle covers the tag gap)

## Geometry and color
- **Line:** about 0.0042 W wide, full height, color about #f2efe2. (f310)
- **Handle:** a disc centered on the line at y 0.637. Diameter 0.0348 of the frame height (0.0619 W, measured by area, steady across f304 to f322). Fill about #1c3423, thin ring about #efe9d8, two light chevrons ‹ › about #cfe8da. (f310 zoom)
- **Tags:** dark see-through pills, about rgba(36,36,32,0.68), cream uppercase mono text (about #ece9dc), letter spacing about 0.2 em, text height about 0.0138 H. Pill height 0.024 H, top at y 0.630. They sit at fixed spots, not attached to the handle: BEFORE x 0.275 to 0.424, AFTER x 0.531 to 0.657. (f314)
- **Tag fades:** BEFORE f306.9 to f308.4. AFTER f307.75 to f309.3. AFTER fades out f324.8 to f327. BEFORE is wiped by the line, not faded. (f306 to f310, f324 to f327)
- **Font guess:** a mono with wide tracking. JetBrains Mono is the closest bundled match. [INFERRED from glyph shapes at 720 px]

## The grade
Fitted per channel from two sources: the same static background before and during the grade (f309 to f311 against f328 to f331), and pixel pairs right across the line (f310 to f318). Warm lift: shadows raised a little, mids raised more, blue held back. Stored as `assets/warm-lift.cube` (33-point LUT).
- Median color gap after the fit: 3.1 ΔE (static background), 3.9 ΔE (across the line). The gap with no grade is 6.8. (f310, f328 to f331)
- To swap the look, pass any HyperFrames color-grading payload as `grade`, for example `{"preset":"bright-pop","intensity":1}`.

## Brand slots
- `--brand-primary`: handle fill (#1c3423)
- `--brand-surface`: line, handle ring, tag text (#f2efe2)
- `--brand-accent`: chevrons (#cfe8da)
- `--brand-font-mono`: tag font (JetBrains Mono)

## Trip-ups
- Behind the reference's side panel (x > 0.62) the original line can't be seen at f303. The check skips those frames.
- The handle's edge pixels blur at 720 px. Measure its size by area, not by its box.
- The effect needs a video under it. On a flat color there's nothing to grade.
