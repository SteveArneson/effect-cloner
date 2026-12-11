# Icon strike: motion spec

Two app icons pop in side by side near the top left, each with its small name under it. A marker-style line strikes through each icon from left to right: a light stroke draws first and a red stroke follows right behind it. The icons dim a little, then drop one after the other to the bottom edge of the frame with gravity, drifting outwards and spinning as they fall. They lie half off the bottom edge for a moment and cut out together. As the second icon leaves, an italic word slides up out of a hidden window where the icons were, holds, and slides back down.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f164 to f195. Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y). The effect's t = 0 is original f163.

The original shows two real app logos and their names. Those are not in the library: the icons are a param (your own image paths) and the default art is two neutral placeholder tiles drawn for this effect (`assets/icon-a.svg`, `assets/icon-b.svg`). The names are a param too.

## Trigger
- The first icon fades in from f164 (opacity 0.52 at f165), on the spoken word that names the icons (5.44 s, f163). (f164, f165)
- The strikes draw on "strike" (5.92 s, f178): first light pixels at f180. (f178, f180)
- To reuse: place the effect at the start of the word that names the icons. Use `hold` to push the strikes later.
- Sound: no separate sound effect. Audio hits in the window (f165 1.06, f170 2.1, f177 1.93, f180 1.8, f188 2.29) are all under 3, so speech. (f165, f170, f177, f180, f188)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease (fit error) |
|---|---|---|---|
| Icon 1 pop | f163.5 to f172 | scale 0.3 to 1, peak 1.06 at f168 to f169, tilt -6.5 deg to 0 | back.out(1.7) (rmse 0.003) |
| Icon 1 fade in | f164 to f167.25 | opacity 0 to 1 (f165 0.52, f166 0.85) | power1.out (rmse 0.004) |
| Icon 2 pop | f167.25 to f174.5 | scale 0.5 to 1, peak 1.04 at f171 to f172, tilt +4.4 deg to 0 | back.out(1.7) (rmse 0.004) |
| Icon 2 fade in | f167 to f170.25 | opacity 0 to 1 (f168 0.48, f169 0.86) | power1.out (rmse 0.008) |
| Strike 1, light stroke | f179.74 to f180.79 | draws left to right (f180 37 px, f181 full 148 px) | linear |
| Strike 1, red stroke | f180.79 to f181.79 | draws over it (f181 31 px, f182 full) | linear |
| Strike 2 | 2 frames after strike 1 | light f181.74 to f182.79, red f182.79 to f183.79 | linear |
| Dim | f181.25 to f185 | both icons fade to 0.84 opacity (f182 0.90, f183 0.87, f184 0.84) | circ.out (rmse 0.003) |
| Icon 1 fall | f182.75 to f189 | centre y 0.2031 to 0.9842 H, x -0.0358 W, spin -24.2 deg | power1.in (y rmse 0.005, angle rmse 0.15 deg) |
| Icon 2 fall | f184.75 to f191 | same drop, x +0.0387 W, spin +19.0 deg | power1.in (y rmse 0.005, angle rmse 0.14 deg) |
| Cut | f193 | both icons gone (last seen f192, lying on the bottom edge) | cut |
| Word in | f186.25 to f189 | slides up 0.0797 H out of its window | circ.out (rmse 0.00001) |
| Word out | f194 to f196 | slides back down 0.0797 H (top +23 px at f195), gone at f196 | power1.in [INFERRED, one frame of data] |

Measured per frame:
- Icon 1 scale (box vs rest): f165 0.75, f166 0.93, f167 1.03, f168 1.07, f169 1.07, f170 1.04, f171 1.01, f172 1.00. (f165 to f172)
- Icon 2 width vs rest: f169 0.89, f170 1.01, f171 1.04, f172 1.04, f173 1.03, f174 1.00. (f169 to f174)
- Icon 1 centre moves 9 px down at f165 while small: it scales about a point 40 px (0.33 of the icon) below its centre. (f165, f166, f167)
- Strike 1 centre y (px): f183 261, f184 293, f185 379, f186 522, f187 719, f188 972, f189 to f192 1261. That is constant acceleration, about 55 px per frame squared. (f183 to f192)
- Strike 1 angle: 27.6, 26.8, 24.8, 21.3, 16.7, 10.5, 3.4 deg from f183 to f189. Strike 2: -28.2 at f185 to -9.2 at f191. (f183 to f191)
- Strike length stays 0.207 W through the fall, so the icons do not scale while falling. (f182, f186, f189)
- Word ink top (px): f187 260 (cut by the window at y 311), f188 235, f189 to f194 228, f195 251, f196 gone. (f187, f188, f189, f194, f195, f196)

## Layers (bottom to top)
1. Each icon group: rounded tile (the image), its name under it. Pops, dims and falls as one. (f169, f185, f186)
2. Each strike, on top of its icon and falling with it, not dimmed: light stroke, then the red stroke on top with a thin light edge showing on both sides. (f182, f185)
3. The italic word, in a window whose bottom edge is at y 0.243 H (just under its baseline). (f187, f190)

## Geometry and colour (px at 720x1280, then fractions)
- **Icons:** centres (110.0, 260.0) and (256.5, 259.5): x 0.1528 and 0.3563, y 0.2031. Size 121.5 px (0.1688 W). Centre spacing 146.5 px (0.2035 W). Corner radius about 27 px (0.225 of the size). (f175)
- **Icon fills on the original:** light tile #fdfdfd, dark tile #020004 with a lighter top and a 2 px grey rim. The placeholders copy these tones only. (f175)
- **Names:** centred under each icon, cap top at y 334 (74 px below the icon centre, 0.0578 H), cap height about 12 px, ink #fffef2. Closest bundled font: Inter SemiBold at 0.0133 H [INFERRED]. (f175)
- **Strike path (centre line, cubic Bezier, units of the icon size, from the icon centre):** icon 1 down-right (-0.515, -0.227) (-0.138, -0.158) (0.138, 0.149) (0.499, 0.252); icon 2 up-right (-0.512, 0.219) (-0.143, 0.114) (0.136, -0.182) (0.503, -0.287). Both are gentle S curves, steeper in the middle. Traced on (f183, f185). The rebuild stretches them 3.8% so the red ink's length matches (0.207 W).
- **Strike widths:** red 9 px (0.0125 W) with round caps, light stroke and edge about 12.5 px (0.0174 W). Red core #c4263d (median of the whole red blob reads #bc2b48), light stroke #f2ebe4. (f183, f185)
- **Dim:** opacity 0.84 on the tiles and names, measured on the light tile: fill luma 253 to 218. (f181, f184)
- **Landing:** icon centres at y 0.9842 H, so most of the tile is under the bottom edge. Icon 1 lands at x 0.1181, icon 2 at x 0.3951. (f189, f191)
- **Word:** "strike." italic serif, ink x 146 to 326, y 228 to 291 (0.2028 to 0.4528 W, 0.1781 to 0.2273 H), ink #fbf8ec. Closest bundled font: Playfair Display Italic at 0.0562 H [INFERRED from glyph shapes; the original is a high-contrast italic serif]. (f190)

## Brand slots
- `--brand-alert`: red strike (#c4263d)
- `--brand-surface`: light leading stroke and the red line's edge (#f2ebe4)
- `--brand-text-inverse`: the word (#fbf8ec) and the names (#fffef2)
- `--brand-font-serif`: the word (Playfair Display Italic)
- `--brand-font-body`: the names (Inter SemiBold)

## More than two icons
The original has two. With more, the icons alternate the two patterns (odd icons tilt left, strike down-right, drift left and spin left; even icons the mirror). The original's gaps between icons (pop 3 frames, strike 2 frames, fall 2 frames) are spread evenly from the first to the last icon, so the length stays 1.1 s plus `hold`. [INFERRED]

## Trip-ups
- Use square images. The tile clips them to a rounded square (`corner`). Set `corner` to 0 if your images already have their own shape.
- Icon paths must sit inside the render project (for example `assets/...`). render.py does not copy them.
- The fall ends with the icons half under the bottom edge. If the frame is cropped later, raise `floor` a little so the landing still shows.
- The red stroke uses `--brand-alert`. A brand without an alert colour keeps the original red.
- Long names run wider than the tile. Keep them to one short word.
- The dark-tile fade-in reads weakly on a dark background in the first frame. That matches the original (f168).
