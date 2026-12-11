# Playing grid: motion spec

Six video cards drop in from above the frame one at a time, tilted, and snap into a 3 by 2 grid in the top left of the frame, behind the speaker's head. Each card plays its own video. After a short hold they fly back up and off, a few at a time.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f447 to f479. Frame numbers are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y), measured at 720x1280. The cards in the original show third-party reels and app screens. Those are not cloned: only geometry, timing and layering were measured. The clone shows your clip, your own media, or drawn placeholder cards.

## Trigger
- The first card's sliver shows at the top of f447. f446 has no card. (f446, f447)
- The speaker says "playing" from f444 to f464 and "grid," from f464 to f481. The last card leaves after f479, so the effect covers the two words. (f444, f464, f479, f481)
- Sound: none. Nearby audio hits are speech (strength 1.0 to 1.7 at f448, f450, f452). (f448, f450, f452)
- Fitted start: the first card starts its fall (off screen) at f443.375, 0.02 s before "playing". To reuse, place it at the start of the word. (f444, f447)

## Layering (confirmed by eye and by the matte)
- Every card sits behind the speaker. The cap hides most of the bottom-middle and bottom-right cards for the whole hold. (f452, f460, f470)
- Cards in the bottom row draw over cards in the top row: card 4 passes over the resting card 1 (f456), card 2 covers card 3 while both fly off (f477), card 5 covers card 6 (f478). (f456, f477, f478)
- A card falling in draws over resting cards. (f456)
- The reference's "In this video" list panel on the right is a separate effect drawn on top of everything. It is not part of this effect and is masked out of every measurement. (f450, f470)

## Grid (hold, f466 to f475)
| Slot | Where | Box (x0, y0, x1, y1) |
|---|---|---|
| 0 | top left | 0.029, 0.155, 0.226, 0.301 |
| 1 | top middle | 0.239, 0.155, 0.435, 0.301 |
| 2 | top right | 0.446, 0.155, 0.640, 0.301 |
| 3 | bottom left | 0.025, 0.307, 0.226, 0.459 |
| 4 | bottom middle | 0.238, 0.307, 0.435, 0.452 (bottom behind the head) |
| 5 | bottom right | 0.449, 0.307, 0.642, 0.45 (mostly behind the cap) |

Card size 0.196 W by 0.146 H (141 by 187 px, about 3:4 portrait). Column pitch 0.208 W (gap 0.0125 W). Row pitch 0.151 H (gap 0.0055 H). (f466, f470, f475)

## Entry (drop order and timing)
Each card falls straight down its column from above the frame, speeding up (circ.in), tilted, and straightens as it lands. Fit over all six cards at once: start centre y -0.1406 H, 5.25 frames, worst error 14 px. (f447 to f463)

| Card | Slot | Starts falling | First visible | Lands | Tilt while falling |
|---|---|---|---|---|---|
| 1 | 0 top left | f443.375 | f447 | f448.6 | -9 deg (counter-clockwise) |
| 2 | 5 bottom right | f446.125 | f449 | f451.4 | +9 deg |
| 3 | 2 top right | f449.125 | f453 | f454.4 | +9 deg |
| 4 | 3 bottom left | f451.125 | f454 | f456.4 | -9 deg |
| 5 | 4 bottom middle | f454.125 | f457 | f459.4 | +9 deg |
| 6 | 1 top middle | f457.125 | f461 | f462.4 | -9 deg |

Measured card centre y (px) per visible frame: card 1 f447 -64, f448 72, f449 287; card 3 f453 -13, f454 122, f455 284; card 2 f449 -75, f450 32, f451 237, f452 486; card 4 f454 -78, f455 28, f456 232, f457 489; card 5 f457 -75, f458 36, f459 237, f460 479. (f447, f449, f454, f457)

Tilt from the card's top border: card 1 f448 -6.4, f449 -3.4, f450 -1.3, f451 0; card 3 f454 +4.6, f455 +2.9, f456 +1.0; card 4 f455 -7.4, f456 -4.8; card 6 f461 -6.3, f462 -3.7, f463 -3.0. Model: tilt holds until 2.5 frames before landing, then goes to 0 in a straight line by 2.5 frames after. (f448, f455, f461)

Settle: each card lands about 7 px (0.0055 H) high, sits there about 3 frames, then eases down into its slot (sine.inOut, landing +3.5 to +6.5 frames). Card 1 sits at centre 283 to 287 on f450 to f454, 292 on f455; card 6 at 282 to 283 on f465 to f467, 291.5 on f469. (f451, f455, f465, f469)

## Exit
Each card flies straight up, speeding up (power2.in, 3.875 frames), until its top edge reaches -0.289 H (well off frame). Joint fit worst error 9 px. (f476 to f479)

| Card | Starts | Gone after | Tilt reached |
|---|---|---|---|
| 1 and 2 | f474.375 | f477 | +2 and -2.5 deg |
| 3, 4 and 5 | f475.375 | f478 | -2.5, +2 and -2.5 deg |
| 6 | f476.375 | f479 | +3.5 deg |

Measured top edges: card 1 f476 164, f477 28; card 4 f476 389, f477 343, f478 148; card 6 f478 about 150 (hidden under card 5), f479 28. Measured exit tilts: card 1 +1.1 (f477), card 4 +1.3 (f478), card 3 -1.6 (f478), card 6 +2.4 (f479). (f476, f477, f478, f479)

## Look
- Card border: a thin near-white line, about 3 to 4 px at 720 wide (0.005 W), with a dark 1 px line just inside and just outside it. Peak border color near #f3f3ec. (f470)
- Corners rounded about 9 px (0.0125 W). (f470)
- Soft drop shadow under each card: the wall 2 to 8 px below a card is about 30% darker (luma 37 to 25). No shadow above. (f470)
- The video inside each card fills it edge to edge (cover). (f466)

## What the clone does differently
- Card contents: your clip (each card from a later moment, `clip_step`), your own media (`media`), or drawn placeholder cards (`fill: "placeholder"`). The original's card contents are never used.
- The renderer does not draw `box-shadow` on a video, so the shadows are separate boxes on a layer under the cards.

## Trip-ups
- `media` paths must be inside the render project (for example `assets/...`). `render.py` does not copy param files into the project yet, so a path to a file elsewhere will fail the render.
- The cutout needs a person in the plate: a real clip or a frozen frame. A flat test plate stops the render.
- Placeholder and image cards all draw on one layer above the video cards, so if you mix videos and images, the image cards are always on top of the video cards.
- In clip mode each card plays from the clip start plus `clip_step` times its drop number. Near the end of a clip, a card may run out and hold its last frame.
- The grid is laid out for a 9:16 frame. In a wider frame, lower `tile_w` so cards stay about 3:4.
- `exit_delays` larger than 0.0667 s run past the effect's length and get cut off. Raise `exit_at` instead.
