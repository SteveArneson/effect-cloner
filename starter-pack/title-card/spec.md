# Title card: motion spec

A hard cut to a flat dark green card. A small gold timecode runs at the top of the text column. A big cream condensed serif "TITLE" rises up through an invisible mask, then "CARD" rises the same way one line lower, and a short gold underline grows out from its centre. Then a hard cut out.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f408 to f426. Frame numbers are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y). Only the area left of x 0.62 is measured: a separate side panel sits on the right of the reference and is not part of the effect. (f408, f420)

## Trigger
- Hard cut in at f408: f407 is the previous footage, f408 is the flat card with the timecode already showing. (f407, f408)
- The first spoken word starts at 13.04 s (f391), so the cut lands 0.56 s after it. Line 1 starts rising at f409.75. (f391, f408, f410)
- The second spoken word starts at 13.84 s (f415). Line 2 starts rising at f419.75, 0.16 s after it. (f415, f420)
- Hard cut out after f426. f427 belongs to a different effect, not part of this one. (f426, f427)
- Sound: one real audio hit at f411 (13.70 s, strength 3.65), right as line 1 rises: a whoosh or thud. Other hits nearby are speech (strength 1.0 to 1.5). The effect ships no sound. (f411, f413, f423)

## Timing
| Phase | Frames | Motion | Ease |
|---|---|---|---|
| Cut in | f408 | card, timecode on; no lines yet | hard cut |
| Line 1 rise | f409.75 to f414.5 | y offset +1.486 cap heights (0.13 H) to 0 | power2.out |
| Line 2 rise | f419.75 to f424.5 | the same move, 10 frames later | power2.out |
| Underline | f420.9 to f424.9 | width 0 to 0.1361 W, grows from its centre | power3.out |
| Timecode | every frame | counts up one frame per frame, 00:00:14:09 at f408 to 00:00:14:27 at f426 | step |
| Cut out | after f426 | everything gone | hard cut |

Measured line 1 cap top (settled 0.2828): f410 hidden, f411 0.3344, f412 0.3008, f413 0.2867, f414 0.2828. (f410 to f414)

Measured line 2 cap top (settled 0.4016): f420 hidden, f421 0.4539, f422 0.4203, f423 0.4062, f424 0.4023, f425 0.4016. (f420 to f425)

The two paths are the same within 0.001 H, so line 2 is line 1 shifted by 10 frames. Several eases fit four points (power2.out, power3.out); power2.out over 4.75 frames from 0.13 H fits both lines with rmse under 0.0005. (f411 to f425)

The mask: while rising, the ink is cut off flat at y 0.3898 (line 1, f411) and 0.5086 (line 2, f421). That edge sits 0.223 cap heights under each line's settled bottom. Nothing is clipped at the top. Neither line moves sideways or changes size while rising. (f411, f412, f421, f422)

Measured underline (left, right): f421 about 8 px wide centred at 0.335, f422 (0.2889, 0.3806), f423 (0.2736, 0.3986), f424 (0.2667, 0.4014), f425 (0.2667, 0.4028). (f421 to f425)

## Layers (bottom to top)
1. Flat card, #173626, perfectly flat (std 0 on every patch), full frame. (f408, f420)
2. Timecode, gold mono, centred on the text column. (f408 to f426)
3. Line 1, cream condensed serif, behind its own mask. (f411 to f426)
4. Line 2, same, one line lower. (f421 to f426)
5. Underline, gold, about 2 px tall at 720 wide. (f421 to f426)
6. A side panel on the right of the reference (not part of this effect). (f408, f426)

## Geometry (settled, f425)
- Text column centre x 0.331 (line 1 ink 0.1014 to 0.5569, line 2 ink 0.1097 to 0.5528, timecode 0.2111 to 0.4486, underline centre 0.3347). (f425, f426)
- Line 1 caps 0.2828 to 0.3703 (cap height 0.0875 H = the `size` param). Line 2 caps 0.4016 to 0.4898. Line pitch 0.1188 H = 1.358 cap heights. (f415, f425)
- Timecode digits 0.2336 to 0.2453 (0.134 cap heights tall), top 0.562 cap heights above line 1. (f420)
- Underline centre y 0.5266, 2.79 cap heights under line 1's cap top. (f425)

## Colours (pixel medians on the flat card)
- Card #173626. (f420, f426)
- Line text: brightest 3% of the ink #f1f6eb; the rebuild uses #f0f5ea. (f426)
- Timecode: brightest 3% #b0b689 (thin strokes, so blended); underline brightest row #bdbf97. Both are the same gold; the rebuild sets #afa97b, which reads as #adb28d and #babb94 after the renderer's colour shift. (f426)

## Font
- Lines: a condensed, low-contrast serif with bracketed serifs and wide letter spacing (an Instrument-Serif-like face) [INFERRED]. Closest bundled: EB Garamond 400, squeezed to 68% width with 0.06 em tracking. Ink widths match within 1.3%. (f425)
- Timecode: a monospaced face with wide tracking. JetBrains Mono 400, 0.19 em tracking. (f420)

## Trip-ups
- The renderer shifts thin gold strokes toward green and blue, so the accent colour in the fragment is darker and warmer than the colour you see. Change the brand accent and the look follows; don't re-tune by eye on a single frame.
- The timecode is drawn by a property setter (HyperFrames seeks with callbacks off). A timecode param that isn't `HH:MM:SS:FF` is shown as plain static text; an empty one hides it.
- `rise` must stay above about 1.25 cap heights, or the top of the line peeks over the mask on the first frame.
- Long words: the lines don't wrap. Lower `size` for words much longer than five letters.
- The default `cx` 0.331 keeps the original's left-of-centre column (the original had a side panel on the right). Use 0.5 to centre.
- The fonts are stand-ins. A brand serif with different proportions will change line widths; `size` sets cap height only if the font's cap height is close to EB Garamond's.
