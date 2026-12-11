# Kinetic hook: motion spec

Two lines of heavy sans type at the top left. Line 1 (KINETIC) types in: each letter rises up out of an invisible line box, one after another. Then line 2 (HOOK), bigger, slams in from 1.4x size and lands behind the speaker's head, so the cap cuts off the bottom of the letters. Line 1 gets a small knock down when line 2 lands. Line 2 then pushes in slowly. To leave, line 1's letters fly up out of their box and line 2's letters drop out of theirs, left to right. The letters are cream over dark background and flip to dark green wherever the background behind them is light.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f8 to f29. Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y).

## Trigger
- The first letter starts rising at f7.0 and first shows at f8. The word "Kinetic" starts at 0.02 s (f1, whisper), so the effect starts 0.21 s after the word. (f7, f8)
- Line 2 first shows at f15. The word "hook" starts at 0.70 s (f21), so the big word lands 0.2 s before it is spoken. (f14, f15, f21)
- To reuse: place the effect about 0.2 s after the first word starts and set `hook_at` so line 2 lands just before its word.
- Sound: no separate sound effect. Audio hits at f5 (3.2), f7, f12, f17 and f22 (1.0 to 2.1) are speech. [INFERRED] (f5, f22)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease (fit error) |
|---|---|---|---|
| Line 1 type-in | f7.0 to f17.1 | each letter rises 0.095 H into place, 6.5 f long, next letter 0.6 f later | expo.out (rmse 0.0011 H, all 7 letters) |
| Line 2 cut in | f14.5 | appears at about 1.39x, anchored near its baseline | hard cut in |
| Line 2 land | f13.75 to f20.25 | scale 2.14 to 1 (visible from 1.39 at f15) | power4.out (rmse 0.0019) |
| Knock | f16 to f19 | line 1 dips 0.0055 H, back by f19 | power2.out down, power2.in back |
| Push-in | f20.25 to f26.25 | line 2 scale 1 to 1.03 | linear (rmse 0.0002) |
| Line 2 exit | f26.25 to f29.65 | each letter drops 0.13 H, 2.5 f long, 0.3 f apart | power2.in (rmse 0.0014 H) |
| Line 1 exit | f26.5 to f29.7 | each letter flies up 0.11 H, 2 f long, 0.2 f apart | power2.in (rmse 0.0021 H) |
| End | f30 | nothing left | none |

Line 1 letter offset below its spot (frac H), first visible frames: K f8 0.032, f9 0.011, f10 0.003. I f8 0.059, f9 0.021. N f9 0.040, f10 0.014. E f9 0.073, f10 0.026. T f10 0.048, f11 0.016. I f11 0.029, f12 0.008. C f11 0.059, f12 0.020, f13 0.007. (f8 to f14)

Line 2 size, H height over settled: f15 1.39, f16 1.14, f17 1.04, f18 1.00. Width over settled while pushing: f21 1.005, f22 1.010, f24 1.020, f26 1.030. (f15 to f26)

Exit, how far each letter has moved at f28: line 1 up 0.041, 0.028, 0.019, 0.012, 0.007, 0.004, 0.003. Line 2 down 0.045, 0.023, 0.009, 0.004. At f29 only the last two of line 1 (I, C) and the last two of line 2 (O, K) still show. (f27, f28, f29, f30)

## Layers (bottom to top)
1. The clip.
2. Both lines of letters. They are cut to a line box each: line 1's box runs from 0.97 em above the baseline to 0.21 em below it (y 0.166 to 0.261), so letters rise out of nothing at the bottom edge and vanish at the top edge. Line 2's box ends 0.10 em below its baseline (y 0.371) and is open above. (f9, f28, f29)
3. The person, cut out. Line 2 sits behind the head: the cap cuts off the bottom of the second O and the K. About 6.8% of line 2's letter area is hidden by the head on every hold frame. (f15, f20, f27)
4. The reel's own checklist panel (x > 0.655) sits over the text at f15 to f16. That panel belongs to the reference, not part of this effect. (f15, f16)

## Geometry and color
- **Line 1:** ink x 0.050 to 0.618, cap top 0.185, baseline 0.244 (cap height 0.059 H). (f20)
- **Line 2:** ink x 0.057 to 0.618, cap top 0.280, baseline 0.359 (cap height 0.080 H). Both lines fill about the same width. (f20)
- **Line 2 scale origin:** x 0.3375 (the word's middle), y 0.344 (about 80% down the cap height). Both the slam-in and the push use it. (f15, f17, f26)
- **No rotation:** letter bottoms stay level on every frame (tilt under 0.2 degrees in both). (f12 to f27)
- **Colors:** cream #efebdf over dark background, green #193626 over light background (the ceiling corner and the picture frame). The flip is a hard threshold on the background's brightness, somewhere between luma 46 and 113. The default 0.33 (luma 85) sits in the gap. [INFERRED] (f19 to f26, f31)
- **Font:** Inter Black (900) at -0.023 em tracking is the closest bundled match. Letter widths over cap height match within 0.04 (K 0.91, I 0.26, N 0.90, E 0.75, T 0.83, C 0.92). [INFERRED from glyph shapes at 720 px] (f20)

## How it is built
- The letters are SVG text inside a `clipPath`. Each line's text carries its own clip (the line box). Each letter is a `tspan` whose `y` is tweened.
- The fill under that clip is three layers: a copy of the clip turned black and white by brightness (CSS `grayscale brightness contrast invert`), a cream multiply layer and a green screen layer. Dark background gives cream, light gives green. With `two_tone` off it is a flat cream layer.
- The person cutout (`{{MATTE}}`) goes on top. `behind: false` hides it so the text sits over the person.

## Brand slots
- `--brand-surface`: letters over dark background (#efebdf)
- `--brand-primary`: letters over light background (#193626)
- `--brand-font-heading`: both lines (Inter)

## Trip-ups
- The reference's checklist panel uses the same green and covers x > 0.655. Measure only left of x 0.645.
- The cap logo has green and green-white pixels. Keep only cream pixels where red is not below green, and drop the band under line 2's baseline right of the H.
- A matte cut from the original picks up parts of HOOK next to the head (the text is burned in). For the head mask use a frame with no text (f31).
- The line split by centroid needs y 0.264, not 0.258: line 1's letters show as thin slivers at y 0.259 while they rise.
- Long words overflow the left 62% of the frame. Lower `size` / `top_size` or shorten the text. Line 2 should be about 1.34x line 1's size to fill the same width with the defaults.
- On a clip where the background behind the text is mid-gray, the two-tone flips on noise. Move `threshold` or turn `two_tone` off.
