# NLE timeline: motion spec

An editing-app timeline panel (NLE = non-linear editor, like Premiere) switches on in the lower part of the frame. A thin dark bar opens into a dark green panel. The header, ruler and track labels fade in. Clips fill the five tracks one after another: a filmstrip (V1), a speech waveform (A1), a row of small white clips (V2), a gold title clip (V3) and a music waveform (A2). In/out markers drop onto the ruler and the playhead runs from 0:00 to the end while the timecode counts up. Then the panel switches off like an old TV: the rows squash flat, the panel squashes to a thin light line, and the line shrinks and fades.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f230 to f266. Frame numbers are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y).

## Trigger
- The word "NLE" starts at 7.60 s (f228, whisper). The bar first shows at f230. (f228, f230)
- To reuse: place the effect at the word's start + 0.10 s. The effect's t = 0 is original f228.75.
- Sound: an audio hit at f232 (strength 4.83) lands on the panel opening. It is likely a soft whoosh or click under the speech [INFERRED, not separated from the voice]. Other hits in the window (f236 1.39, f245 2.74) are speech. (f232, f236, f245)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease (fit error) |
|---|---|---|---|
| Open | f228.75 to f232.75 | panel height 0 to full, width 90% to 100%, from the panel's middle line | power3.inOut (rmse 0.024) |
| Header fade | f231 to f236 | title, timecode, icons, zoom slider, ruler | power4.out (rmse 0.006) |
| Ruler draws on | f231 to f234.75 | ticks appear left to right | power1.out (ticks are 1 s apart, so it steps) |
| Track labels | f231.75 to f235.5 | V3 to A2 labels and row backgrounds fade in | power3.out (rmse 0.010) |
| V1 filmstrip | f232.95 to f238.75 | grows from the left edge of the track to the end | power3.out |
| A1 waveform | f233.95 to f239.75 | same as V1, 1 frame later | power3.out |
| V2 clips | f237.83 to f243.5 | 18 clips go solid one after another, 3 per frame, each fades in over 1 frame | linear stagger |
| V3 gold clip | f244.5 to f246 | pops open vertically from its middle | power2.out |
| A2 waveform | f243.95 to f249.75 | grows from the left, same curve as V1 | power3.out (rmse 0.011) |
| Markers | f245.5, f246.5 | in marker at 0:00, out marker at x 0.400 | cut |
| Playhead | f246 to f259 | x 0.112 to 0.882, timecode 00:00:00:00 to 00:00:20:15 | power2.inOut (rmse 0.005) |
| Zoom knob | f246.75 to f252.25 | x 0.791 to 0.863 | power2.inOut (rmse 0.0008) |
| Playhead off | f259.5 | the playhead disappears at the end | cut |
| Header off | f261 to f262 | header, ruler and markers fade out | linear |
| Rows squash | f261.4, f261.9, f262.45 | V3 and A2 first, then V2 and A1, then V1, each flat in 1 frame | linear |
| Panel squash | f262.2 to f264 | panel height to 0 | power1.in |
| Switch-off line | f263.95 to f267 | a light line where the panel was, shrinks toward x 0.505 and fades | power2.in (shrink), power1.in (fade) |

Measured per frame:
- Panel box (x0, y0, x1, y1): f230 0.093, 0.677, 0.867, 0.690. f231 0.054, 0.624, 0.897, 0.743. f232 0.049, 0.608, 0.900, 0.759. f234 to f262 0.047, 0.602, 0.900, 0.763. f263 0.047, 0.616, 0.900, 0.745. (f230 to f263)
- V1 right edge: f233 0.140, f234 0.524, f235 0.738, f236 0.836, f237 0.872, f238 0.881. A2: the same values 11 frames later. (f233 to f249)
- V2 solid clips' right edge: f238 0.149, f239 0.267, f240 0.397, f241 0.529, f242 0.667, f243 0.797, f244 0.881. That is clip 1, then 4, 7, 10, 13, 16, 18 clips. (f238 to f244)
- Playhead x: f246 0.112, f248 0.124, f250 0.206, f252 0.425, f254 0.713, f256 0.848, f258 0.881. Timecode reads 00:00:00:08 at f248, 00:00:08:01 at f252, 00:00:19:14 at f256, 00:00:20:15 at f259. (f248, f252, f256, f259)
- Row heights during the squash (share of full): f262 V3 0.40, V2 0.85, V1 1.0, A1 0.91, A2 0.45. f263 V1 0.55, the rest 0. (f262, f263)
- Switch-off line: f264 x 0.046 to 0.898 at y 0.683, f265 0.051 to 0.892, f266 0.163 to 0.803 and fainter, f267 gone. (f264 to f267)

## Layers (bottom to top)
1. Panel: rounded corners (about 0.011 W), soft drop shadow below. (f250, f263)
2. Header: "Timeline" title, timecode, three tool icons (pointer, razor, link), zoom slider with a round knob, a thin separator, then the ruler with 1 s ticks and labels every 5 s. (f250)
3. Five track rows. Each has a track header box (label and a dot) and a track background. (f236, f250)
4. In/out markers and the playhead (pink head on the ruler, thin pink line down through the tracks). (f248, f250)
5. The switch-off line, drawn after the panel is gone. (f264)

## Geometry and color (held look, f250 to f255)
- **Panel:** x 0.047 to 0.900, y 0.602 to 0.763 (centre 0.4736, 0.6828). Fill #0f1c13. (f250)
- **Tracks:** lanes run x 0.1125 to 0.8806. Rows: V3 y 0.642 to 0.659, V2 0.666 to 0.683, V1 0.689 to 0.708, A1 0.713 to 0.732, A2 0.737 to 0.757. Row background #16231a. Track header boxes x 0.053 to 0.101, #19271d, labels #98a59c, dots #758279. (f236, f250)
- **Ruler:** 0:00 at x 0.1118, 0:20 at 0.8632, so 1 s = 0.0376 W. Minor ticks every second, major ticks and labels every 5 s. (f250)
- **V3 clip:** gold #c2a85d, dark text #4c3505. (f255)
- **V2 clips:** #ebeae2 with dark mono labels #4c4b43. Widths in px at 720 wide: 26, 27, 30, 24, 32, 30, 28, 33, 26, 30, 32, 31, 32, 32, 28, 31, 33, 23, with 1 to 2 px gaps. (f250)
- **V1 filmstrip:** thumbnails 0.0167 W apart, the full track height. (f250)
- **A1:** clip #2f3d31, outline about #5e6a61, sage bars #9aaa9c in short bursts (speech). **A2:** clip #32351e, bars #a9a275, dense (music) with one quiet stretch at about 37% to 45% of the track. (f250)
- **Playhead:** head #b55b75, about 0.015 W wide. In/out markers are small pink triangles. (f250)
- **Text:** title #eff7ef, about 0.0101 H, a clean sans. Timecode gold, mono, about 0.0111 H, centred at x 0.472. Ruler labels grey mono, about 0.0066 H. (f250)
- **Switch-off line:** near white #fdfcf2 with a faint dark edge, about 0.0018 H thick. (f264)
- **Font guess:** title Inter (medium). Timecode and labels JetBrains Mono. [INFERRED from glyph shapes at 720 px]

## What is not cloned
- The V1 thumbnails in the original are tiny frames of the reference's own video. They are replaced by a neutral placeholder (`assets/thumb.svg`, flat shapes). Pass your own frames in the `thumbs` param. (f250)
- Waveform shapes are drawn from a seeded pattern, not copied. Their colours and rhythm (bursts vs dense) match. (f250)

## Brand slots
- `--brand-primary`: panel fill (#0f1c13)
- `--brand-accent`: gold title clip (#c2a85d) and timecode (#cdbb7c)
- `--brand-alert`: playhead and markers (#b55b75)
- `--brand-text`: title (#eff7ef)
- `--brand-muted`: ruler labels (#6f7c72)
- `--brand-font-body`: title. `--brand-font-mono`: timecode and every label.

## Trip-ups
- The thin opening bar (f230) is less green than the full panel. A strict green test drops it. The check counts a pixel as panel when green beats red by 7 or more. The wall's shadows reach 6. (f230, f234)
- The panel's right edge sits next to a greenish shadow on the wall. Measure the edges per row through the panel's centre and take the median, or wall pixels pull the edge out. (f234, f263)
- The switch-off line lies over the bright shirt, so its contrast is low (12+ luma). Only look for it on frames with no panel. (f264, f265, f266)
- The ruler draws on in 1 s steps, so its front is only known to within one tick. (f232, f233, f234)
- `hold` stretches the finished look. The playhead still leaves at f259.5, so a long hold shows the timeline without a playhead. (f259, f260)
