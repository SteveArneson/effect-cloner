# File drop: motion spec

A thin cream line opens into a panel over the subject. The cream fades to dark green and shows a dashed drop zone with a gold download icon and "Drop raw footage". The text fades, a white file chip falls in from above the frame and lands in the middle, and the outline turns solid gold. The chip's thumbnail then grows into a portrait card of the footage while the chip and panel fade. A caption pill ("0:21 of raw footage") rises in under the card and a small "RAW" tag fades in on its corner. Then card, tag and caption fade out together.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f197 to f228. Frame numbers are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y). Effect time 0 = f196.

In the reference the card shows a different take of the footage. In this effect the card shows the clip itself (a scaled copy of the video under the effect), so it needs `"video"`. Every text is a param. The file name is a made-up neutral one.

## Trigger
- The cream line first shows at f197. The whisper start of "file" is 6.74 s (f202.2). (f197, f202)
- The chip first shows at f208, on the second spoken word at 6.96 s (f208.8). (f208, f209)
- To reuse: place the effect at the first spoken word minus 0.21 s.
- Sound: no separate sound effect. The audio hits at f202 (1.88), f208 (1.18) and f212 (2.43) are speech. (f202, f208, f212)

## Layers (bottom to top)
1. The clip. (f196)
2. Drop panel: green fill, dashed outline (solid gold from f211), a cream layer on top while it opens, then the download icon and text. (f199, f205, f211)
3. File chip: white, thumbnail on the left, bold two-line file name, grey mono details line. (f213)
4. The clip again, scaled into the chip's thumbnail and then grown into the card. (f213, f217, f222)
5. Card outline, RAW tag and caption pill. (f222, f223)
6. A side list on the right of the reference sits on top of everything. It is not part of this effect. (f205)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease |
|---|---|---|---|
| Line opens to panel | f197 to f202.5 | height 0.057 to 1 of full, about its centre | expo.out (rmse 0.021) |
| Cream to green | f198 to f203 | cream layer opacity 1 to 0 | power3.out (rmse 0.020) |
| Icon and text in | f199.5 to f200.75 | opacity 0 to 1 | power1.out |
| Icon and text out | f207 to f210.25 | opacity 1 to 0 | sine.out (rmse 0.011) |
| Chip falls | f206.25 to f211 | bottom from 10 px above the frame to its spot | power2.in (cubic, rmse 0.0022) |
| Landing | f211 | outline switches dashed to solid gold (hard cut) | key |
| Chip rebound | f211 to f214 | up 6 px (0.0047 H) at f212-f213, back at f214 | keys |
| Panel press | f211 to f214 | scale x 0.985, y 0.97 at f212; 0.995, 0.984 at f213 | keys |
| Chip fades | f214.95 to f217.95 | opacity 1 to 0 | linear |
| Thumbnail grows into card | f214.75 to f219.75 | size 0.0847 to 0.3153 of the frame, centre from the chip's left to the panel centre | power2.inOut (rmse 0.0046) |
| Card outline in | f215.7 to f217.7 | opacity 0 to 1 | linear |
| Panel out | f216 to f220.5 | opacity 1 to 0, scale 1 to 0.9 | power1.in (rmse 0.014) |
| Caption in | f219.4 to f221 | opacity 0 to 1, rises 6 px, scale 0.92 to 1 | power2.out |
| RAW tag in | f220.3 to f222.5 | opacity 0 to 1 | linear |
| Exit | f226.8 to f229 | card, tag and caption fade; card shrinks 7%, caption rises 15 px and shrinks 12% | power1.in |

The `hold` param adds time between the card landing and the exit.

## Geometry (at the defaults)
- Panel: centre (0.3372, 0.3289), 0.5722 W by 0.3430 H (37 to 449 px, 201 to 641 px), corner radius 0.0222 W. (f202, f205)
- Dashed outline: 0.0153 W inside the panel edge, 2 px line, dashes 12.5 px with 7.5 px gaps, corner radius 0.0139 W. The gold outline sits on the same rectangle. (f205, f213)
- Download icon: 30 px square centred 0.0195 H above the panel centre. Text centred below it, ink 158 to 328 px wide. (f205)
- Chip: 0.5458 W by 0.0984 H (393 by 126 px), centred on the panel, corner radius 8 px. Thumbnail 61 px wide (0.0847 of the frame), 40 px from the chip's left to its centre. Name starts 85 px in, two lines at a 22 px pitch. (f213)
- Card: 0.3153 of the frame (227 by 403 px), centred at (0.3382, 0.3277), corner radius 12 px, 2 px near-white outline with a dark hairline outside. (f222)
- RAW tag: 40 by 23 px, 13 px in from the card's right and 11 px down from its top. (f222)
- Caption pill: 261 by 46 px, 32 px under the card, corner radius 8 px. (f222)

## Colours (median of flat areas)
- Panel fill #173626, cream flash #f0ebdd, dashed outline about #6b8a7a, gold outline #bcbf8a at its brightest. (f197, f205, f213)
- Icon gold #b6b686, drop text #ebfdf0. (f205)
- Chip #fdfdfd, file name #030302, details #727272. (f213)
- Card outline #ffffec, caption pill #fdfdf8, caption text #030200, caption time #9d5f6e, tag body #161005, tag text #e4dfd6. (f222, f223)

## Fonts
- Drop text, file name and caption: a neutral grotesque. Closest bundled match Inter (500, 700, 700). (f205, f213, f222)
- Details line and RAW tag: monospace. Closest bundled match JetBrains Mono. (f213, f223)

## Trip-ups
- The card is the clip itself. On a still plate it shows that still; on a real clip it plays in sync with the clip under it.
- File names wrap at hyphens. Names much longer than about 40 characters run past two lines and spill out of the chip.
- The reference's card shows a different take of the footage. That picture is not reproduced.
- Hard switch (dashed to gold) is placed at f210.9 so it lands on f211 even when the placement time is rounded.
- The panel sits over the subject. Move it with `x` and `y` if your subject is framed differently.
