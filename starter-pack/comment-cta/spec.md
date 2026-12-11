# Comment CTA: motion spec

A white pill-shaped comment box fades in near the top left. It has a round avatar, a grey "Add a comment..." placeholder with a caret, and a grey round send button. The keyword types in, one letter every 2 frames, and the send button turns dark green. Two white caption chips pop in at the centre of the frame: "Get the free guide" first, then "comment GUIDE below" with the keyword in green. The send button gets pressed, the comment posts: the pill becomes a rounded rectangle, a small "you · now" header fades in and the keyword drops under it, the arrow flies out and the button turns into a heart outline. A reply card slides down from behind the comment and its words fade in one by one ("Sent. Check your DMs."). The heart pops in filled red. Then the reply and the comment wipe up from their bottom edges, one frame apart. The caption chips stay.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f549 to f586 (caption chips to the end of the clip, f614). Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y), pixels are at 720x1280. The effect's t = 0 is original f549. A different effect starts at f589 and is not part of this one.

## Trigger
- The spoken word that introduces the call to action starts at 18.04 s (f541), the next at 18.71 s (f561). The box first shows (faint ghost) at f549, half opaque at f550, solid at f551. (f541, f549, f550, f551)
- To reuse: place the effect about 0.25 s after the start of the word that introduces the call to action.
- Sound: none. Audio hits in the window are all under 2.5 (speech): f552 2.47, f567 2.38. (f552, f567)

## Layout at rest (f560 before posting, f580 after)
- Comment card: x 30 to 456 (0.0417 to 0.6333 W), y 200 to 266 (0.1562 to 0.2078 H), height 66 px. Fill #fdfdfd. Pill (radius 33 px) before posting, radius about 17 px after. Soft shadow below. (f560, f580)
- Avatar: disc 41 px, centre (63, 233). Generic person glyph. (f560, f580)
- Text starts at x 97. Typed keyword: bold, cap height 19 px, rows 224 to 243 before posting, 233 to 252 after. Caret 2 px wide, rows 221 to 247. (f560, f566, f580)
- Header after posting: "you" bold + "· now" grey, rows 215 to 226. (f580)
- Send button: disc 41 px, centre (423, 233). Grey #d4d3cc with a white arrow while empty, dark green #273f32 once a letter is typed. (f552, f560)
- Heart: about 24 px wide, centre (424, 232). Black 2.5 px outline, then filled #bf5c71. (f575, f582)
- Reply card: x 70 to 456, y 275 to 341 (0.0972 to 0.6333 W, 0.2148 to 0.2664 H), radius about 17 px, same fill. Avatar disc 37 px, centre (106, 309). Name + "· now" rows 287 to 298, reply text rows 299 to 329, both starting at x 135. (f580)
- Caption chip 1: x 188 to 532, y 796 to 855 (top 0.6219 H). Chip 2: x 163 to 557, y 855 to 914. Both centred on x 360, touching, radius about 10 px, fill #fdfdfd, bold black text about 36 px, keyword in green. (f580)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease (fit) |
|---|---|---|---|
| Box in | f549 to f551 | opacity 0.05 to 1 (f550 0.51), blur 3 px to 0 | linear |
| Box scale | f549 to f553 | scale 0.95 to 1 (width f551 0.988, f552 0.995, f553 1) | power2.out |
| Placeholder | f550 to f552 | grey "Add a comment..." after the caret | hold |
| Caption 1 pop | f552 to f558.5 | opacity 0 to 1 by f554; scale 0.6 to 1, 0.968 at f554, 1.038 at f556, 1.0 at f558 | back.out(1.7) (rmse 0.0016) |
| Typing | f552.6 to f558.6 | one letter every 2 frames: 1 letter f553, 2 letters f555, 3 letters f557, 4 letters f559 | steps |
| Button on | f553.4 to f555.4 | grey to green (f554 halfway, f555 almost done) | power1.out |
| Caret blink | f560.6 to f562.6 | caret off at f561 and f562, back on f563 to f567 | cut |
| Press | f566.6 to f568, f568 to f570 | button scale 1 to 0.853 (f568), back to 1 (f569 0.954, f570 1.005) | power1.in, power1.out |
| Caret off | f567.5 | caret gone for good | cut |
| Caption 2 pop | f567 to f573.5 | same as caption 1, exactly 15 frames later (0.967 f569, 1.038 f571) | back.out(1.7) |
| Post: corners | f568.8 to f573 | radius 33 px to about 17 px | power1.out |
| Post: text drop | f568.75 to f572.75 | keyword moves down 9 px (f569 +1, f570 +5, f571 +7, f572 +9) | power1.out (rmse 0.22 px) |
| Post: header | f569 to f572.3 | "you · now" fades in (f570 0.54, f571 0.79, f572 1), down 2 px | power1.out |
| Arrow out | f570.25 to f572.75 | arrow moves up 20 px, clipped by the disc (f571 -6, f572 -14) | linear |
| Disc out | f571 to f573 | disc opacity 1 to 0, scale 1 to 0.75 (f572: 0.87, about 0.7 opaque) | power1.in, linear |
| Heart outline in | f571.5 to f573 | fades in inside the fading disc, scale 0.85 to 1 | linear |
| Reply slides | f570.75 to f576.5 | from 66 px up (behind the comment) to rest; bottom edge f572 -21, f573 -3, f574 +3, f575 +3, f576 +1, f577 0 | back.out(1.2) (rmse 0.34 px) |
| Reply fade | f571 to f573 | opacity 0 to 1 (f572 0.52), slight blur | linear |
| Reply words | f571.9 + 1.7 per word | each word fades in over 1 frame: Sent. f573, Check f574-f575, your f576, DMs. f578 | linear |
| Like | f578.75 | outline swaps to the filled heart | cut |
| Heart pop | f578.75 to f584.5 | scale 1.5 to 1: f579 1.40, f580 1.16, f581 1.03, f582 0.97, f583 0.98, f584 0.99 | back.out(1.2) (rmse 0.008) |
| Reply out | f584 to f586 | wiped up from its bottom edge (f585: bottom 25% gone), up 4 px; gone at f586 | power1.in |
| Comment out | f585 to f587 | same wipe, one frame later (f586: bottom 25% gone); gone at f587 | power1.in |

Measured per frame:
- Comment card opacity: f549 0.00 (a faint blurred ghost), f550 0.51, f551 1.00. (f549 to f551)
- Comment card box (px): f551 x 33 to 453, f552 31 to 455, f553 on 30 to 456; top 202, 201, 200. (f551 to f553)
- Typed text right edge with caret: 1 letter 115, 2 letters 133, 3 letters 140, 4 letters 157 (152 without the caret). (f553, f555, f557, f559, f561)
- Button fill (25th percentile luma inside the disc): f553 205, f554 107, f555 60, f556 on 53. (f553 to f556)
- Button diameter vs rest: f567 0.977, f568 0.853, f569 0.954, f570 1.005, f571 0.990, f572 0.874. (f567 to f572)
- Corner radius estimator: 0.0497 W up to f568, f569 0.0490, f570 0.0399, f571 0.0337, f572 0.0312, f573 on 0.0302. (f568 to f573)
- Reply card opacity: f572 0.52, f573 1.00. Card height stretches 64, 67, 67, 65, 66 px at f573 to f577 (left as a plain slide, see trip-ups). (f572 to f577)
- Reply line right edge (px): f573 183, f575 249, f576 295, f578 347. (f573 to f578)
- Caption chip 1 width vs rest: f554 0.968, f555 1.026, f556 1.038, f557 1.020, f558 1.003. Chip 2: f569 0.967, f570 1.030, f571 1.038, f572 1.023, f573 1.003. (f554 to f558, f569 to f573)
- Caption text ink at f553 is 23% of its rest amount, at f568 24% (line 2). (f553, f568)

## Colours (medians on flat areas)
- Cards and chips #fdfdfd. Typed keyword, names, reply and caption text near black (#020202 core, #111111 with edges). Placeholder #a7a8a4 (with edges), time label #9d9d9d. Send button #273f32 (green), #d4d3cc (empty), arrow #f1fff9. Heart #bf5c71. Caption keyword #1f322c (with edges). Avatar disc #78987d with a #f0f8e2 glyph. (f552, f560, f580)

## Font
- A geometric grotesque close to Inter. Keyword bold, reply text medium, names semibold, caption chips bold with tight tracking. Inter is the closest bundled font. (f560, f580)

## What became params (no third-party content in the library)
- keyword, both caption lines (line 2 holds `{keyword}`), placeholder, user name, time label, reply name and reply text, both avatars (paths). The reply avatar default is a drawn placeholder. The reply name default is `yourhandle`. Defaults are generic ("Get the free guide", "comment GUIDE below").
- Timing params: `type_s` (typing length), `hold` (wait before posting), `reply_hold` (wait before the exit), `caption_tail` (caption stays after the cards; the reference keeps it to the end of the clip, 28 frames, `caption_tail` 0.9333).

## Trip-ups
- The reference's side panel sits at x 472 and up, right next to the cards. Card measures stop at x 468.
- The chips touch (y 855), so each chip's shared edge is not measured; only the outer edges and widths.
- The reply name line sits 1 px above the reply text. While the reply slides, the name dips into the text rows, so the reply text width is read from the middle band of the line only.
- In the original the reply card's height stretches by 2 to 3 px while it lands (f574, f575). The rebuild only slides it. The difference is under 0.3% of the frame.
- `font:` shorthand resets `line-height`. Put `line-height` after it or the chip text sits high.
- The heart keeps breathing a little after the pop (sizes 0.97 to 1.04 to f586). The rebuild settles with back.out and stays put [INFERRED: the original's tail looks like the same overshoot].
- The caption exit is never seen in the original (the clip ends with it on screen). The rebuild cuts it at the effect end plus `caption_tail` [INFERRED].
- The original's faint ghost at f549 is a blurred box at very low opacity. The rebuild starts at opacity 0.05 with a 3 px blur.
