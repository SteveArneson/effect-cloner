# Jiggle delete: motion spec

A light, rounded phone-style panel pops up in the lower middle of the frame. A small letter-spaced header reads EDIT MODE at the top left, a grey "4 apps" count sits at the top right, and a row of four app icons with names pops in left to right. Dark minus badges pop onto each icon's top-left corner and the icons start to jiggle. Then the icons get deleted one by one, left to right: the badge grows and turns pink, the icon shrinks to nothing, its name fades, and the count drops (3, 2, 1, 0 apps). The remaining icons stay where they are (the gap is not closed). The empty panel then fades out, sinking and shrinking a little.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f269 to f297. Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y), pixels are at 720x1280. The effect's t = 0 is original f268.5.

## Trigger
- The panel starts at f268.5 (8.95 s), 0.08 s before the spoken word "delete" (9.03 s, f271) in "jiggle delete". (f269, f271)
- To reuse: place it at the word you want minus 0.08 s. The first delete lands 0.65 s after the start; `hold` adds jiggle time before it.
- Sound: no separate sound effect. The audio hit at f271 (3.98) is the start of the word "delete". (f271)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease (fit error) |
|---|---|---|---|
| Panel in | f268.5 to f273.5 | opacity 0 to 1, scale 0.958 to 1, y +14 px (0.0113 H) to 0 | power4.out (rmse 0.008) |
| Apps pop in | f269 + stagger, 2 frames each | whole app (icon + name) scale 0.6 to 1 and opacity 0 to 1; stagger 0, 1, 1, 2 frames | power1.out [INFERRED shape, one mid frame per app] |
| Header + count in | f271.2 to f272.8 | opacity 0 to 1 | power1.out |
| Badges pop | f271.9 + stagger, 4.75 frames | badge scale 0 to 1, peaks 1.13x at f275 | back.out(2.1) (max error 0.01) |
| Jiggle | from about f271 + stagger to the delete | rotation = 2.5 deg x sin(2 pi ((f - 268.5) / 4 + phase)), period 4 frames, amplitude ramps in over 1.5 frames | sine (rmse 0.26 to 0.37 deg) |
| Press (icon i = 0..3) | f(287.92 + i) | badge grows to about 1.27x, turns pink at f(288.5 + i) | back.out(1.7) [INFERRED] |
| Delete (icon i) | f(288 + i) to f(291.75 + i) | icon (with badge) scale 1 to 0; name opacity 1 to 0 | power4.in (rmse 0.0015) |
| Count drops | f(290.5 + i) | "4 apps" to "3", "2", "1", "0 apps" | cut |
| Panel out | f296.8 to f297.95 | opacity 1 to 0, scale to 0.958, y +14 px | linear [INFERRED, one frame of data] |

Measured per frame:
- Panel opacity: f268 0, f269 0.42, f270 0.83, f271 0.95, f272 0.99, f297 0.83, f298 0. (f268 to f272, f297, f298)
- Panel width vs rest: f269 0.976, f270 0.991, f271 0.998; centre y offset +8.5, +2.5, +1 px. At f297 width 0.995, offset +2.5 px. (f269 to f271, f297)
- Icon visibility (fade x area, 1 = held): icon 1 f270 0.55, f271 1.00; icons 2 and 3 f271 0.56 and 0.55, f272 1.00; icon 4 f272 0.59, f273 1.00. (f270 to f273)
- Icon size at the mid pop frame: 0.88 of rest (icons 2, 3 at f271, icon 4 at f272). (f271, f272)
- Header and count ink: none at f271, 0.70 at f272, full at f273. (f271 to f273)
- Badge first seen: icon 1 f273, icons 2 and 3 f274, icon 4 f275. Badge 1 size vs rest: f273 0.84, f274 1.11, f275 1.13, f276 1.04, f277 1.01. (f273 to f277)
- Jiggle fit per icon (frames f276 to f289+i, period fixed at 4.0 frames, phase in cycles from f268.5): icon 1 A 2.56 phase 0.650, icon 2 A 2.18 phase 0.878, icon 3 A 2.83 phase 0.395, icon 4 A 2.58 phase 0.633 (free fit gives period 3.95 to 4.01 frames). (f276 to f292)
- Jiggle start: icon 1 full swing by f273; icons 2 and 3 by f274; icon 4 ramps in f274 to f277. (f273 to f277)
- Badge pink: icon 1 f289, icon 2 f290, icon 3 f291, icon 4 f292 (dark at the frame before). Badge 1 size: f288 1.03, f289 1.27, f290 1.20 (icon already 0.95). (f288 to f292)
- Delete, icon i: size 0.95 to 0.96 at f(290 + i), 0.66 to 0.69 at f(291 + i), gone at f(292 + i). Name strength 0.75 at f(291 + i), gone at f(292 + i). (f290 to f295)
- Count: changes at f291, f292, f293, f294. Empty panel f295 to f296. (f291 to f296)

## Geometry (held, f272 to f288)
- Panel: x 39.5 to 612.5 px (0.0549 to 0.8507 W), y 776.5 to 969.5 px (0.6066 to 0.7574 H), corner radius about 24 px (0.033 W), a faint light inner edge and a soft shadow. (f272, f280)
- Icons: 100 px (0.1389 W) rounded squares, corner radius about 23%, centres x 127, 260, 393, 526 px (spacing 133 px = 0.1847 W), y 872 px (95.5 px below the panel top). (f272, f280)
- Panel width = 2 x 87.5 px + (apps - 1) x spacing. (f280)
- Badge: dark disc 24.5 px (0.034 W) with a thin light ring and a white minus, centred 45 px left and 45 px up from the icon centre (just outside the rounded corner). It rotates with the icon. (f277 to f287)
- Header EDIT MODE: x 66 to 149 px, cap top 794 px, cap height 10 px, monospace, letter-spaced. Count: right edge 585 px, same size. (f280)
- Names: semibold sans, cap height 12 to 13 px, centred under each icon, cap top about 934 px. (f280)

## Colours (median over held frames)
- Panel #efebdf. Count ink #787468 (thin grey text, measured as the darkest 8%). Header ink measures #9f7c79 (thin dusty-rose text; the drawn colour is #b2847f so the measured ink matches). Names #292519. Badge #141210 (dark), #bd5a6f (pressed). (f276 to f288, f289)

## Font
- Header and count: a monospace with a slab I, uppercase with wide letter spacing; JetBrains Mono 500 used. Names: a semibold grotesque; Inter 600 used. [INFERRED from glyph shapes] (f280)

## What was left out on purpose
- The four real app icons (and their names) in the original are other companies' logos. They became the `media` param (your own square images) with four neutral drawn placeholder tiles, and `labels` (default: Studio, Clips, Frame, Timeline). (f272 to f294)

## Trip-ups
- The jiggle period is 4 frames, so each icon is only ever seen at 4 points of its swing; a period that is even 1% off drifts the phase by a quarter turn over the reel. Phases are fitted with the period fixed at 4.0 and counted from the effect start, not from frame 0.
- During its own delete the reference's icon rotation leaves the sine: icon 1 holds about -2.5 deg at f290 and f291, icon 3 reads +2.6 deg at f293, icon 4 -2.6 deg at f294, where the sine says about 0 to +2.6. No single rule (freeze at press, freeze at an extreme) fits all four icons, so the rebuild keeps the sine through the delete. These frames fail the 2 deg angle limit (match.json).
- The badge's area is measured differently when it is pink (the light ring blends into pink more than into dark), so the pressed-size target was tuned on the measurement; the last round overshot (rebuild 1.33 vs 1.27 at f289). A 1.28x press scale should land it [INFERRED, untested].
- The panel is see-through on f269 and f270 and the reference's hand moves behind it, so anything measured inside the panel on those frames picks up the hand. The header check starts at f271 for that reason.
- Icons and names are created by the script (one per media item or label). Keep labels short: names are one line, centred, 0.2 W wide.
- duration_from_params assumes 4 apps. With N apps add (N - 4) x delete_step, or pass a duration.
