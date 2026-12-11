# Film look: motion spec

A thin warm-white line runs from the top of the frame to the bottom in 7 frames. Above the line the picture has a film look: warm, contrasty, crushed blacks, a dark vignette, coarse grain and a slow gate weave. Below the line the clip is untouched. Once the line leaves, the whole frame holds the look. Halfway through, the picture jolts 4% bigger and settles back. The look ends with a hard cut.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f375 to f407. Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y). r is the distance from the frame centre in half-frame units per axis (1 = middle of an edge, 1.414 = a corner).

## Trigger
- The wipe starts at f375 (12.50 s), 0.02 s after the start of the key word (12.48 s, f374). The next word starts at f381. (f374, f375)
- Sound: no separate sound effect at the wipe. Speech only.

## Timing
| Phase | Frames | What happens | Ease (fit error) |
|---|---|---|---|
| Before | f372 to f374 | clip as shot | none |
| Wipe | f375 to f382 | line centre y 0 to 1.0, look on above the line | power1.inOut (rmse 0.00015 H) |
| Line visible | f376 to f382 | line drawn (at f382 it is half off the bottom edge) | none |
| Hold | f383 to f407 | full frame graded, gate weave | none |
| Zoom jolt | f390 to f400 | scale jumps to 1.040 on f390, settles to 1.005 | power4.out (rmse 0.00034) |
| End | f408 | hard cut (the next shot) | none |

Measured line centre y: f376 0.0406, f377 0.1633, f378 0.3676, f379 0.6328, f380 0.8367, f381 0.9590, f382 1.0 (cut by the edge). No line at f375 or f383. (f375 to f383)

Each static patch switches from ungraded to graded on the frame the line passes it, with no fade: ceiling top at f376, ceiling centre at f377, left wall at f378, picture at f379, low left wall at f380. (f376 to f380)

## Layers (bottom to top)
1. The clip, ungraded (shows below the line during the wipe). (f378, f379)
2. A graded copy of the clip: LUT, grain, zoom 1.005 and weave, clipped above the line. (f383 to f407)
3. The vignette: black radial overlay, clipped above the line like the graded copy. The vignette is not on below the line. (f379: the right wall below the line is still 35,37,24)
4. The wipe line, drawn over both. (f377, f378)

A side list panel (top right) sits on top of everything in the reference and is not graded. It is not part of this effect. (f374 vs f385: panel green 23,54,38 both)

## The grade
- Per-channel curves fitted from 207,932 static background pixels (ceiling, left wall, picture), each graded frame first aligned back onto the ungraded f374. Mid tones the background lacks (luma 60 to 110) come from colour quantiles of the subject in the centre, where the vignette is 1. (f372 to f375 against f383 to f389 and f395 to f407)
- Fit error: median 1.06 ΔE, p90 2.9 ΔE. With no grade the gap would be 10.6 ΔE. Centre quantiles: 1.38 ΔE median.
- Shape: blacks crushed hard (input 32 gives about 5), mids pulled down (input 128 gives R 95, G 106, B 98), upper mids pushed up and warm (input 223 gives R 238, G 227, B 202), highlights capped (input 255 gives R 242, G 235, B 223). Blue is held back across the top half. (f383 to f407)
- Sample colours, ungraded to graded: ceiling 148,140,125 to 122,118,97. Dark wall 52,46,26 to 14,15,1. Picture print 176,151,124 to 155,131,98. Picture mat 210,187,148 to 219,179,128. (f374, f385)
- Saturation: the background drops (median HSV S 0.333 to 0.282) because the dark green walls crush to near black. The subject gets slightly richer (0.315 to 0.338, pose-affected). (f372 to f407)
- Stored as `assets/film-look.cube` (33-point LUT), pre-corrected once for the render pipeline: the plain fitted LUT came out 1 to 2.5 levels dark after rendering, so each point was moved by the measured gap (tuning round 2).

## Vignette
- Measured falloff (graded luma at radius r over the same input in the centre): r 0.78 1.00, 0.88 0.96, 0.98 0.88, 1.08 0.80, 1.18 0.73, 1.28 0.65, 1.38 0.59. (f383 to f407)
- Model: no darkening inside r 0.81, then straight down to 0.55 at the corners (black overlay, alpha 0 at r 0.81 to 0.45 at r 1.414). Params `vignette` 0.45 and `vignette_start` 0.81.
- It follows the frame shape (an ellipse), not a circle.

## Grain [INFERRED]
- The source is compressed, so fine grain does not survive. What is left is coarse, blotchy frame-to-frame noise on flat areas: 2.33 luma levels std frame to frame on the ceiling after removing the weave, 1.60 after a 1.5 px blur. The still frame shows only 0.69 levels of 1 px detail. (f395 to f407)
- HyperFrames grain 0.3 with grain size 1.0 matches both numbers. Some of the original's noise is probably the codec re-encoding a weaving picture, so the true grain may be lighter.

## Gate weave and zoom
- Base zoom about 1.005 (measured 1.000 to 1.010 outside the jolt). Slow drift, not frame-to-frame shake: x moves within -0.0048 to +0.0017 W, y within -0.0009 to +0.0026 H, rotation within 0 to 0.21 degrees. (f377 to f407)
- Rebuilt as seeded smooth noise with those amplitudes (`weave` 1, `seed` 7). It is not the original's exact path.
- Zoom jolt: scale 1.0004 at f389, 1.0398 at f390, 1.0252, 1.0160, 1.0112, 1.0081, 1.0065 at f395, about 1.005 by f400. The centre does not move. (f389 to f400)

## Things checked and not there
- No letterbox bars (top and bottom rows match the picture). (f383 to f407)
- No flicker: the ceiling patch stays within 121 to 125 across the hold, outside the jolt frames. (f383 to f389, f393 to f407)
- No light leaks: corners stay black. (f383 to f407)
- No held frames or frame-rate stutter: every frame differs from the one before. (f372 to f407)
- No text or UI from this effect.

## Brand slots
- `--brand-surface`: the wipe line (#f0e5cf).

## Trip-ups
- The effect needs a video under it. On a flat colour the grade, grain and weave have nothing to work on.
- The graded copy is zoomed (1.005 plus weave), so a sliver past each edge is cropped. The jolt crops 4% for a moment.
- The look cuts off hard at the end. In the original that cut lands on a shot change, which hides it. Place it the same way or set `hold` to reach your next cut.
- The vignette darkens only above the line during the wipe, so the line reads as a boundary between "as shot" and "film".
- Grain strength is a guess from a compressed source. Lower `grade.details.grain` if it looks too busy on a clean clip.
