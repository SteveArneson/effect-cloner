# Gravity drop: motion spec

A small gold italic word slides up out of a line. Then a big cream serif word drops in one letter at a time. Each letter falls from the top of the frame, squashes on landing, hops a little and settles. The letters stand behind the person's head (the cap covers the bottom of O and P). On the spoken second word the whole word thumps down and back. At the end the letters fall away one by one, behind the person, and the small word slides back down into its line.

Each big letter takes its colour from what is behind it: cream over dark background, dark green over light background (the picture mat on the left, the ceiling at the top). The switch is hard, pixel by pixel.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f34 to f61. Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y). Effect time 0 = f34.

## Trigger
- The small word starts sliding up at f34 and first shows at f35. The whisper start of "gravity" is f37, the frame the first big letter lands. (f35, f37)
- The word thump bottoms out at f48, one frame before the whisper start of "drop" (f49). (f48, f49)
- To reuse: place the effect at the first word's start minus 0.07 s. Set `thump_at` to the second word's start minus the placement time minus 0.03 s.
- Sound: no separate sound effect. The audio hits at f43 (1.05) and f47 (2.84) are speech. (f43, f47)

## Layers (bottom to top)
1. The clip. (f52)
2. The small word, gold italic serif, cut by a horizontal line just under its baseline. (f35, f59)
3. The big letters: a copy of the clip, recoloured cream or green by brightness, cut to the letter shapes. (f40, f52)
4. The person cut out, on top. The cap covers the lower O and P from f41 on, and O vanishes behind the face as it falls at f60. (f41, f52, f60)
5. The reference's own caption and checklist panel sit on top of everything in the original. They are not part of this effect. (f52)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease |
|---|---|---|---|
| Small word in | f34 to f40.5 | slides up 0.06 H out of its line | expo.out (rmse 0.0018) |
| D falls | f34.7 to f37 | from 0.42 H above its spot; only f36 shows it, at the top edge | power1.in [INFERRED from one frame] |
| D lands | f37 | squash: height 0.81, width 1.05, standing on the baseline | key |
| D rebound | f37 to f45 | baseline offset +0.003, 0, -0.004, -0.008, -0.003, +0.001, +0.002, +0.001, 0; height 0.81, 1.0, 1.04, 1.0 | keys, linear between frames |
| R, O, P | land f39, f41, f43 | same fall and rebound, 2 frames apart | same |
| Thump | f46 to f51 | baseline +0.002, +0.0125, +0.001, -0.004, 0 at f47 to f51; height 0.955 at f48 | keys |
| Small word thump | f48 to f49 | down about 0.005 H | 0.3 x the word's dip |
| Exit | R f57.4, D and O f58.4, P f59.4 | each letter falls 1 H in 3.7 frames | power1.in |
| Small word out | f57.9 to f59.9 | slides 0.06 H down into its line | power1.in |
| Gone | f61 | nothing left (a sliver of P shows right of the head) | none |

Measured tops (D, R, O, P): f36 D 0.000 (cut by the frame), f37 D 0.277, f38 D 0.252, f39 D 0.244 R 0.277, f41 R 0.244 O 0.277, f43 O 0.242 P 0.277, f45 P 0.240, f48 all 0.270, f52 all 0.252, f58 R 0.276, f59 R 0.423 D 0.276 O 0.274, f60 D 0.443 P 0.276. (f36 to f60)

Each letter shows for exactly one frame at the top edge before it lands: D f36, R f38, O f40, P f42. (f36, f38, f40, f42)

Exit fits from fit_motion: R power4.in (rmse 0.0022), D power2.in (rmse 0.0008). Each letter has only two moving frames before it leaves, so the ease is loose. power1.in over 3.7 frames per frame height lands within 0.017 H on every frame. (f58, f59, f60)

## Geometry
- Big word: centred at x 0.335, baseline y 0.3655, cap height 0.112 H. Letter spans at rest: D 0.060 to 0.189, R 0.206 to 0.339, O 0.353 to 0.479, P 0.496 to 0.611. (f52)
- Small word: centred at x 0.334, top 0.192, bottom 0.234 (descenders), width 0.235 W. Slide line about 0.241. (f35, f52, f59)
- No rotation. The letters fall straight down. (f37, f59, f60)

## Colour
- Letters over dark: #efeadf (median, settled). Over light: #1b3322. Small word: #bcae75. (f50 to f56)
- Swap threshold: background luma between about 30 (wall) and 160 (ceiling) gives cream or green. Set at 0.45 of full range. (f40, f42)

## Fonts
- Big word: a condensed, high-contrast serif. Closest bundled match: Playfair Display at 0.74 width. [INFERRED from glyph shapes at 720 px] (f52)
- Small word: italic serif, Playfair Display Italic. [INFERRED] (f52)

## Brand slots
- `--brand-surface`: letters over dark (#f0ece0)
- `--brand-primary`: letters over light (#1a3423)
- `--brand-accent`: small word (#b6a96f)
- `--brand-font-display`: big word
- `--brand-font-serif`: small word

## Check
36 of 36 metrics pass (round 2): every letter's top, centre, width and height curves, landing and exit frames, the small word's slide, colours, and a behind-the-head check (cream share in the cap box, f44 to f57). Rebuild plate: original frame f34 frozen, study folder only. (f34, f44, f57)

## Trip-ups
- A clipPath may not hold `<g>`. Put the `<text>` elements straight inside it, or nothing shows.
- GSAP seeks with callbacks off, so `onUpdate` never fires in a render. The fragment drives its draw function through a setter method.
- GSAP `power2` is cubic. The measured falls are quadratic: `power1.in`.
- The swap filter must keep the source alpha (`0 0 0 1 0`). Forcing alpha to 1 fills the clip's whole box with cream.
- Effect time times 30 lands a hair under whole frames (6.99999). The fragment rounds it, or a letter misses its landing frame.
- The cap crown is cream like the letters. Measure O and P only above y 0.335.
- On a still plate the person doesn't move, so a falling letter can show over the reference's burned-in caption where the original hid it behind the body (f61 on the study plate).
