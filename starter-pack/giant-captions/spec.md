# Giant captions: motion spec

Two caption lines on dark green plates. Line 1 is one huge bold word. It pops in over the speaker's face and flies up to the top left in a third of a second. Line 2 is a gold italic serif word. It cuts in big and stretched, then snaps into place right under line 1, overlapping line 1's plate. Both lines get a tiny knock down, then a slow push-in. They leave with a fast wipe from the right, line 2 first.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f67 to f94. Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y).

## Trigger
- Line 1 first shows at f67. The word "giant" starts at f60 (2.00 s, whisper), so the effect starts 0.23 s after the word. (f66, f67)
- Line 2 first shows at f82. The word "captions" starts at f74 (2.47 s), so it lands 0.27 s after its word. (f81, f82)
- To reuse: place the effect at the first word's start + 0.23 s and set `cap_at` to the gap between the two words + about 0.04 s.
- Sound: no clear sound effect. Audio hits at f67 (strength 2.9) and f76 (4.0) sit on speech syllables. The f76 hit is strong but lands 6 frames before line 2, so it is not a cue for it. [INFERRED] (f67, f76, f82)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease (fit error) |
|---|---|---|---|
| Line 1 pop | f67 | appears at 0.65 to 0.665 size, centred x 0.398, y 0.420 (over the face) | hard cut in |
| Line 1 fly | f67 to f75.75 | centre to x 0.325, y 0.1785, size to 1 | expo.out (rmse 0.002) |
| Hold | f76 to f81 | still | none |
| Line 2 cut in | f81.75 | plate 1.5x, anchored on its right edge and middle; words 1.5x wide, 1.25x tall | hard cut in |
| Line 2 settle | f82 to f86 | plate and words to 1x | power2.out |
| Knock | f84 to f87 | both lines dip 0.0065 H at f85 and come back | linear down, power1.out back |
| Push-in | f86 to f95 | both lines scale 1 to 1.03 around x 0.34, y 0.22 | linear |
| Line 2 wipe | f92.44 to f94.4 | plate clipped from the right to nothing | power1.in |
| Line 1 wipe | f93.38 to f94.98 | plate clipped from the right to nothing | power1.in |
| End | f95 | nothing left | none |

Line 1 plate width as a share of final (f67 to f72): 0.666, 0.848, 0.930, 0.970, 0.980, 0.995. Centre y: 0.420, 0.290, 0.228, 0.198, 0.185, 0.180. (f67 to f72)

Line 2 measured at f82, f83, f84, f85, f86: word height 1.25, 1.12, 1.02, 1.01, 1.00 of final. Plate left edge off-frame, off-frame, 0.047, 0.079, 0.086. Plate right edge stays at 0.631 the whole time. (f82 to f86)

Wipe: on f93 line 2's plate has lost 8% from the right and line 1 is whole. On f94 line 2's cut is at x 0.285 and line 1's cut is at x 0.525. On f95 both are gone. (f93, f94, f95)

## Layers (bottom to top)
1. Line 1 plate with cream text. (f76)
2. Line 2 plate with gold text, drawn over the bottom edge of line 1's plate. At f82 it covers the lower half of the line 1 letters. (f82, f83)

## Geometry and color
- **Line 1 plate:** x 0.045 to 0.603, y 0.1375 to 0.2225 (0.085 H tall), square corners. (f76)
- **Line 1 text:** cap box x 0.081 to 0.569, y 0.146 to 0.214 (cap height 0.068 H). Heavy grotesque, very tight tracking, letters nearly touching. (f76)
- **Line 2 plate:** x 0.086 to 0.631, y 0.218 to 0.305 (0.087 H tall). Starts 0.041 W right of line 1's plate. (f88)
- **Line 2 text:** x 0.122 to 0.576, y 0.227 to 0.296 (ascender to descender). Regular-weight italic serif. (f88)
- **No rotation:** plate edges stay level on every frame. (f67 to f93)
- **Colors:** plate #183626, line 1 text #eeece0, line 2 text #bbae72 (median of the stroke cores). (f86 to f91)
- **Fonts:** line 1 is closest to Inter Black (900) at -0.036 em tracking. Line 2 is closest to Playfair Display Italic at -0.05 em. [INFERRED from glyph shapes at 720 px. The original serif is lighter and has a smaller x-height than Playfair.] (f88)

## Brand slots
- `--brand-primary`: both plates (#183626)
- `--brand-surface`: line 1 text (#eeece0)
- `--brand-accent`: line 2 text (#bbae72)
- `--brand-font-heading`: line 1 (Inter)
- `--brand-font-serif`: line 2 (Playfair Display)

## Trip-ups
- The reference's own checklist panel on the right uses the same green. Measure only left of x 0.645.
- The speaker's cap brim is green too. Keep only big rectangular green shapes when finding the plates.
- Line 2's words stretch more across than up while they settle (1.5x wide but 1.25x tall at f82). A plain uniform scale gets either the width or the height wrong.
- Playfair's descender sits lower than the original font's. The words are nudged up 0.06 em so the "p" stays inside the plate.
- Long words make line 1's plate wider than the frame's left 60%. Shorten the text or lower `giant_size`.
