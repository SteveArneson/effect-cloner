# Eyedropper grade: motion spec

A light swatch panel slides in from the left under the face. An eyedropper cursor clicks five spots on the picture. Each click leaves a ring filled with the picked color, then a small chip of that color flies down into the next empty swatch and its hex code types out. Then the whole frame drops into a cool, faded grade in three hard steps. Each step fills one of three dots next to GRADE and recolors every swatch and hex code to match. The swatches shrink away, the panel slides out to the left, and the grade cuts off.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f335 to f371. Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y).

## Trigger
- The word "eyedropper" starts at f326 (10.88 s). The panel starts moving at f335, so 0.29 s after the word start. The grade steps (f352 to f358) land on "grade" (f354). (f326, f335, f354)
- Sound: one real audio hit at f338 (strength 4.15), as the panel lands and just before the first click. The small peaks at f340, f343 and f347 (1.0 to 1.6) line up with clicks but are in the speech range, so they may be speech. No sound file is part of this effect. (f338, f340, f343, f347)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease (fit error) |
|---|---|---|---|
| Panel in | f335 to f342.75 | x offset -1.0 W to 0 | power4.out (rmse 0.0031) |
| Cursor shows | f337 | at the first pick, offset (-0.078, -0.005) | power2.out into the pick by f338.75 |
| Clicks | f339, f341, f343, f345, f347 | cursor shrinks to 0.9 on each click frame | hard set |
| Cursor hops | p to p+1.75 | to the next pick | sine.inOut (60% of the way one frame later) |
| Ring | p-0.5 to p+0.85 | diameter grows to 0.054 W (centerline), border stays 0.0042 W | linear, gone at p+1.5 (last one shrinks and holds to p+2.5) |
| Chip flight | p+2 to p+5.25 | pick point to swatch centre | power1.in (rmse 0.013) |
| Swatch fills | f345, f347, f349, f351, f353 | hard | none |
| Hex typing | from p+8 | 2 characters a frame, 7 in all | stepped |
| Cursor out | f348 to f352 | moves (-0.277, -0.156) away | power2.in, fades f350.25 to f351.75 |
| Grade steps | f352, f355, f358 | three hard cuts, one dot each | none |
| Swatches out | f366.1 + 0.55 f each | scale 1 to 0 in 1.6 f | power2.in |
| Panel out | f366.25 to f370.75 | x offset 0 to -0.95 W | power4.in (rmse 0.0022) |
| End | f372 | grade cuts back to the plain clip | none |

Measured panel x offset: f336 -0.4958, f337 -0.2236, f338 -0.0833, f339 -0.0222, f340 -0.0028, f341 0, f368 -0.0056, f369 -0.078, f370 -0.379, f371 gone. (f336 to f371)

Measured cursor tip (masked template match): f337 (0.194, 0.239), f338 (0.267, 0.244), f339 (0.272, 0.244) click, f340 (0.160, 0.409), f341 (0.086, 0.518) click, f342 (0.208, 0.558), f343 (0.290, 0.585) click, f344 (0.339, 0.470), f345 (0.374, 0.393) click, f346 (0.394, 0.442), f347 (0.411, 0.475) click, f348 (0.410, 0.475), f349 (0.406, 0.472), f350 (0.375, 0.454), f351 faded, f352 gone. Scale 0.9 on the click frames, 1.0 between. (f337 to f352)

Chip flight, measured by eye on two chips: MAT is 10% of the way at f344, 36% at f345, 82% at f346, landed f347. SHIRT is 33% at f347, 85% at f348, landed f349. The dark WALL chip is 38% of the way at f343. (f343 to f349)

Hex typing, measured text width: WALL 2, 4, 6, 7 characters on f347 to f350. MAT f349 to f352. SHIRT starts one frame early, f350 (stored as `type_shift: -1`). CAP f353 to f356. SKIN f355 to f358. (f347 to f358)

## Layers (bottom to top)
1. The clip, ungraded.
2. Three graded copies of the clip, each cut on at its step and held to the end. (f352, f355, f358)
3. The swatch panel with title, five swatch slots, hex codes, labels and the grade dots. It is not graded. (f360)
4. Sample rings, flying chips and the eyedropper cursor, over the panel. (f346, f348)

## Geometry and color
- **Panel:** x 0.0375 to 0.9028, y 0.6125 to 0.6703, corner radius 0.0167 W, color #efebdf, soft drop shadow. (f341, f360)
- **Title "SAMPLED":** left 0.0556, cap top 0.6211, cap height 0.0055 H, wide-tracked uppercase sans, #9b968a. (f360)
- **"GRADE" and dots:** GRADE ends 0.081 W from the panel's right edge. Three pill dots 0.0139 W by 0.0039 H, 0.0049 W apart, last one 0.0181 W from the right edge. Empty dots are outlined, filled dots are #1d1a12. (f360)
- **Swatches:** 0.0514 W squares, radius 0.0125 W, left edges at 0.0542 + 0.1667 i, top 0.6344. Empty slots show a faint outline. (f341, f362)
- **Hex codes:** 0.0639 W right of each swatch, cap top 0.6383, mono, about 0.0101 H type, #1d1a12. Labels under them (WALL, MAT, SHIRT, CAP, SKIN), cap top 0.6527, small tracked sans, #a7a397. (f360)
- **Cursor:** black eyedropper with a white outline, tilted 45 degrees, tip at bottom left, about 0.13 W long. Drawn fresh as SVG. (f337 zoom)
- **Ring:** white border with a dark hairline, filled with the picked color, 0.054 W across at full size. (f340, f342, f348)
- **Chip:** 0.042 W rounded square of the picked color, faint light rim. (f345, f349)
- **Fonts:** JetBrains Mono for hex codes and Inter for labels are the closest bundled matches. [INFERRED from glyph shapes at 720 px]

## Swatch colors per grade step (from the on-screen hex codes)
| Swatch | Before | Step 1 | Step 2 | Step 3 |
|---|---|---|---|---|
| WALL | #231D13 | #171713 | #0F110F | #090C0C |
| MAT | #D2BA9B | #B0A392 | #94918A | #7B8183 |
| SHIRT | #EBD7B3 | #CCBDA9 | #AFAAA0 | #949898 |
| CAP | #EBDBC5 | #C6C0B4 | #ABADAA | #919B9F |
| SKIN | #C8968A | #A6827F | #887374 | #6D656D |

Codes read in full off the frames: all of step 2 and step 3 except SKIN step 2, WALL before, MAT/SHIRT step 1 (f350 to f366). The rest were cut short by the next grade step, so the missing digits come from the measured chip colors. [INFERRED: MAT before last digit, SHIRT before last 3, CAP and SKIN before, CAP step 1 last digit, SKIN step 1, SKIN step 2 last digit] (f349 to f357)

## The grade
Fitted per channel from the static background (wall, ceiling, picture) before the grade (f349 to f351, f372 to f373) against each step (f352 to f354, f355 to f357, f358 to f364). Each step darkens and cools: red drops most, blue least, blacks crush a little. Stored as `assets/cool-fade-1.cube`, `-2.cube` and `-3.cube` (33-point LUTs). Each step is close to applying the same change again (ceiling red 162, 131, 108, 88).
- Fit error, median: 1.5 ΔE at each step. With no grade the gap would be 7.3, 11.5 and 14.7. (f352, f355, f358)
- If a swatch's `hex` is one code instead of four, the fragment works out the three graded codes from the same curves.
- To swap the look, pass any HyperFrames color-grading payloads as `grade_1` to `grade_3`.

## Brand slots
- `--brand-surface`: panel (#efebdf)
- `--brand-text`: hex codes, filled dots (#1d1a12)
- `--brand-muted`: SAMPLED, GRADE, swatch labels (#9b968a)
- `--brand-font-mono`: hex codes (JetBrains Mono)
- `--brand-font-body`: labels (Inter)

## Trip-ups
- The pick spots are fractions of the frame. On new footage, set `samples` x, y onto what you want picked, and give each its real color (one hex code is enough).
- The panel sits at y 0.61 to 0.67. Move it with `panel_y` if it covers a face or captions.
- The hex codes type 2 characters a frame. A code that is still typing when a grade step lands switches to the new code mid-word, same as the original.
- The effect needs a video under it. On a flat color there is nothing to grade.
- The cursor and chips run on fixed frame offsets from each pick (`pick_every`). The grade times (`grade_at`, `grade_step`) do not move with it, so keep them after the last chip lands.
- The SHIRT and CAP rings sit on bright cloth in the original, so the check measures ring size only on WALL, MAT and SKIN.
