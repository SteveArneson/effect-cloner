# Video card: motion spec

A tiny rounded dot appears at the card's centre and opens out (as a mask, the content does not scale) into a dark green card: a dark picture well on top playing a video, a green panel below. A big serif title rises into place, then a small line under it ("WALKTHROUGH 2 chapters") rises in. A cream play button pops up in the middle of the picture, gets pressed, and swells away as a two-track progress bar starts running. The small line swaps to "01 The raw take" and then "02 The finished reel" as the knob moves from track 1 to track 2. Then the mask shrinks back with square corners and the card is gone.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f514 to f546. Frame numbers are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y), pixel numbers at 720 x 1280. Effect time 0 = f513.

In the original the picture is the reference's own screen recording (a browser playing their reel, then an editor). In this effect the card plays the user's clip (a sized copy of the video under the effect), or a `media` file, so it needs `"video"`. Every text is a param with a generic default.

## Trigger
- The spoken words are "video card": "video" starts 16.99 s (f509.7), "card" 17.47 s (f524). (f510, f524)
- The dot first shows at f514. Effect t = 0 is f513, 0.11 s after the start of "video". (f513, f514)
- Sound: no separate sound effect. Audio hits at f504 (1.35), f520 (2.15), f530 (1.26) are speech. (f504, f520, f530)

## Layers (bottom to top)
1. The clip (the plate). (f513)
2. Card back: green panel #1f3d2b with a dark picture well on top, clipped by the growing mask. (f525)
3. The picture: 428 x 240 px well (16:9) at the card's top. (f525, f541)
4. UI over the picture, same mask: two grey chapter tracks with a white fill and a khaki knob, the cream play button, the title and the small line under it, each text in its own clip window. (f525, f533, f541)
5. The reference's own "In this video" list on the right sits on top in the original. It is not part of this effect. (f525)

## Geometry (at full size, f520 to f543)
- Card box x 29 to 457, y 190 to 517: centre (0.3375, 0.2762), width 428 px (0.5944 W), height 327 px (0.764 of the width). (f525, f533)
- Corner radius 16 px (0.0374 of the card width), from the corner's row insets 12, 8, 6, 3, 2, 1. (f525)
- Picture well y 190 to 430 (0.5607 of the width). Green panel y 430 to 517. (f525, f541)
- Tracks: rows 415 to 418 (4 px), track 1 x 40 to 239, track 2 x 244 to 447 (a 5 px gap). (f525, f541)
- Knob: 12 px khaki disc #b0b063 on the bar's centre row 417. (f533, f540)
- Play button: centre (243.5, 310) = the picture's centre, radius 32 px, cream #f1ebdf, a dark green triangle about 12 x 13.5 px set 2 px right of centre. (f522, f525)
- Title: ink x 49 to 180, top 444, baseline 472 ("Video card", ascender 28 px). Window bottom y 481. (f517, f525)
- Small line: ink x 49, cap top 489 to 491, baseline about 501.5. Window y 487 to 509. First word and the rest are 10 px apart. (f520, f525, f528, f531, f533)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease |
|---|---|---|---|
| Mask opens | f513.75 to f522.25 | card scale 0 to 1 about its centre, radius 16 px x scale | expo.out (rmse 0.009) |
| Title rises | f516.25 to f522.75 | 36 px up into its window | power2.out (rmse 0.15 px) |
| Play button in | f518.25 to f525 | scale 0.5 to 1, overshoot to 1.05 at f522 | back.out(1.7) |
| Play button fade in | f518.25 to f521 | opacity 0 to 1 | power1.out |
| Intro line rises | f519.5 to f524.75 | 20 px up into its window | power2.out (rmse 0.18 px) |
| Intro line leaves | f525 to f529.25 | 20 px up out of its window | power3.in (rmse 0.03 px) |
| Play button press | f529 to f530 | scale 1 to 0.85 | linear |
| Play button swell | f530 to f533 | scale 0.85 to 1.31, opacity 1 to 0 | sine.out |
| Knob on track 1 | from f530 | starts at the track's left end, 18.7 px per frame (2.826 tracks/s), white fill behind it | linear (fit to 0.5 px) |
| Chapter 1 line rises | f530 to f533.25 | 20 px up | sine.out (rmse 0.28 px) |
| Chapter 1 line leaves | f533 to f537.25 | 20 px up | power3.in |
| Knob on track 2 | from f538 | track 1 full, knob jumps to track 2's left end, 16.0 px per frame (2.37 tracks/s) | linear (fit to 1.5 px) |
| Chapter 2 line rises | f538 to f541.25 | 20 px up | sine.out |
| Mask closes | f543.5 to f546.7 | card scale 1 to 0, square corners | expo.in (rmse 0.006) |

Measured card height share: f514 0.196, f515 0.633, f516 0.838, f517 0.951, f518 0.976, f519 0.991, f544 1.0, f545 0.985, f546 0.783, f547 gone. (f514 to f519, f544 to f547)
Measured play button radius: f519 23, f520 29, f521 32.6, f522 33.6, f525 32, f530 27, f531 34.6. Opacity f519 0.40, f520 0.87, f531 0.47, f532 0.14. (f519 to f532)
Measured knob x: f530 40.5, f533 96.5, f537 171.5, f538 244, f541 291, f546 369.5. (f530, f533, f537, f538, f541, f546)

## Colours
- Panel #1f3d2b (median), title ink #ecfff2, kicker ink #abb591, count text ink #93b2a0, chapter number #92a784, chapter name #c4ddca. (f525, f533)
- Play disc #f1ebdf, triangle #232e1d, knob #b0b063, fill #f0f0e4. (f525, f533, f541)
- Track #5f5c58: a translucent white (about 36%) over the black bottom of the picture. (f525, f541)

## Fonts
- Title: a condensed high-contrast serif. Closest bundled: EB Garamond at 0.0911 of the card width, squeezed to 0.825 wide. (f525)
- Kicker: semibold caps grotesque, wide tracking (0.13 em): Inter 600. Count and chapter names: Inter 400 and 500. (f525, f533)
- Chapter numbers: monospace with a slashed zero: JetBrains Mono. (f533, f541)

## Check result
PASS 60 of 60 (round 2), see match.json. Worst: play button scale 0.028 of 0.03, kicker colour dE 5.0, card width share 0.019 of 0.03.

## Trip-ups
- The reveal is a mask, not a scale. The title and the picture stay put while the box grows (compare the title's x in f545 and f546, and the speaker's size in f515 and f519).
- The exit corners are square in f546 (the only mid-exit frame) while the opening corners are round. The effect follows that. [INFERRED from one frame]
- The dark picture over the dark wall hides the card's right edge on f515. The check skips that one edge with a note.
- The bottom of the picture is black in the original (the reference's footage has a dark player strip there). The effect draws its own dark shade under the bar so the grey tracks read on any clip. [INFERRED]
- The tiny captions under the tracks in the original are part of the reference's footage, so they are left out. [INFERRED]
- A portrait clip shows its middle band in the 16:9 well (object-fit cover). Use `media` for a landscape video or an image.
- The renderer's base CSS makes top-level videos full frame, so the picture uses `#root > video#<uid>-vid`. No box-shadow on it (there is none in the original anyway).
