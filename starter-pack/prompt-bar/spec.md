# Prompt bar: motion spec

A light, rounded chat-style input bar opens near the top left. A small grey label reads PROMPT. Text types in with a caret. The round dark-green send button gets pressed: the arrow flies up out of it, the label rolls to "• SENT" and a thin dark strip sweeps along the bar's bottom edge. Then the typed line rolls up and away, an italic serif copy of it rolls up into place, the label rolls to "• DONE" and a check mark pops into the button. The bar fades out while rising a few pixels.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f98 to f123. Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y). The effect's t = 0 is original f97.

## Trigger
- The bar first shows at f98. The first spoken word starts at 3.36 s (f100.8) and the second at 3.83 s (f115). The first letter types at f100. (f98, f100)
- To reuse: place the effect at the start of the word to be typed minus 0.13 s.
- Sound: no separate sound effect. Audio hits at f102 (1.47) and f110 (2.05) are speech. (f102, f110)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease (fit error) |
|---|---|---|---|
| Fade in | f97.25 to f100.25 | opacity 0 to 1 (f98 0.67, f99 0.92) | circ.out (rmse 0.004) |
| Rise | f97.25 to f100.25 | y +7 px (0.0055 H) to 0 (top 308, 305, 304) | power1.out (rmse 0) |
| Open | f97.4 to f105.25 | revealed width 50% to 100% from the left, right corners stay round | expo.out (rmse 0.8 px) |
| Typing | f99.95 to f109.2 | one key every 0.65 frames, 3.4 extra frames after the space | steps |
| Caret off | f111.5 | caret hidden | cut |
| Label roll 1 | f111.5 to f113.67 | PROMPT up and out, "• SENT" up and in, 20 px slot | power1.inOut |
| Press | f112 to f114 | button scale 1 to 0.849 | circ.in (rmse 0.0004) |
| Arrow out | f112.5 to f114.5 | arrow moves up one button width, clipped by the button | power1.in |
| Strip | f113.65 to f115.08 | dark strip grows left to right along the bottom edge | linear |
| Release | f114 to f119.5 | button scale 0.849 to 1, overshoot 1.015 at f117 | back.out(1.7) (rmse 0.0017) |
| Text out | f114.6 to f116.2 | typed line moves up 46 px, clipped by its window | power1.in |
| Label roll 2 | f114.9 to f117.07 | "• SENT" up and out, "• DONE" up and in | power1.inOut |
| Text in | f116.2 to f117.8 | italic line moves up 46 px into place | power1.out |
| Check | f116 to f120 | check scale 0 to 1 | back.out(1.2) (rmse 0.013) |
| Exit | f122.5 to f124 | opacity 1 to 0, y -12 px, right edge pulls in 3.5% | linear [INFERRED, one frame of data] |

Measured per frame:
- Opacity: f98 0.67, f99 0.92, f100 1.00, f123 0.67, f124 0. (f98 to f100, f123, f124)
- Bar right edge (px at 720 wide): f99 403, f100 437, f101 451, f102 456, f103 457, f104 458, f123 454. (f99 to f104, f123)
- Typed characters: f99 0, f100 1, f101 2, f102 4, f103 5, f104 to f107 7 (the space), f108 8, f109 9, f110 10. (f99 to f110)
- Button size vs rest: f113 0.980, f114 0.849, f115 0.949, f116 0.999, f117 1.015, f118 1.012, f119 1.006, f120 1.000. (f113 to f120)
- Arrow centre moves up 4 px at f113. At f114 only a stub shows at the top of the shrunken button. (f113, f114)
- Strip right end: f114 0.179, f115 0.601, f116 on 0.624 (the bottom-right corner is rounded). (f114 to f116)
- Typed line: top moves -2 px at f115, -35 px at f116 (only the "p" descenders show). Italic line: +11 px at f117, in place at f118. (f115 to f118)
- Label top: PROMPT -2 px at f112, SENT +4 px at f113, in place at f114. At f116 the bottom half of SENT and the top half of DONE show at once. (f112 to f116)

## Layers (bottom to top, all inside the bar's rounded clip)
1. Bar fill. (f110)
2. Status label slot: PROMPT, then dot + SENT, then dot + DONE. (f110, f114, f120)
3. Text window: typed text with caret, then the italic done text. (f110, f120)
4. Send button: arrow, then check mark. (f110, f120)
5. Progress strip on the bottom edge, 4.5 px tall, stays on until the exit. (f115, f122)

## Geometry and colour (px at 720x1280, then fractions)
- **Bar:** x 0.0347 to 0.6375 (width 0.6028 W), y 0.2371 to 0.3144 (height 0.0773 H). Corner radius about 26 px (0.0361 W). Fill #eeeade. (f110)
- **Label:** mono caps, cap height 10.5 px, starts 32 px right of the bar edge, cap top 21.5 px below the bar top. Ink #7f7c6f. PROMPT spans x 0.079 to 0.160. Dot #abad7d, about 5 px, centre 34 px right of the bar edge. SENT/DONE text starts about 11 px after the dot. (f110, f114, f120)
- **Typed text:** sans, regular weight, near black #080400. "prompt bar" spans x 0.081 to 0.279, ascender top to descender bottom 29 px (y 0.2758 to 0.2984). Caret: 2.5 px wide, 33 px tall (y 0.2727 to 0.2984), 2 px after the last letter. (f111, f110)
- **Done text:** italic serif, ink #232416. Spans x 0.078 to 0.324, y 0.2711 to 0.3023 (40 px). (f120)
- **Send button:** disc #193527, diameter 55.9 px (0.0776 W, by area), centre x 0.5685, y 0.2760. Arrow and check in #edfcf1, round caps: arrow 19 x 24 px, check 23 x 17 px. (f110, f120)
- **Progress strip:** same green as the button (reads #243427 after blur), bottom 4.5 px of the bar. (f120)
- **Clip windows:** label slot 20 px tall from 16.5 px below the bar top; text window 46 px tall from 38.5 px below the bar top. (f116, f117)
- **Fonts:** label is closest to JetBrains Mono 500 at 0.10 em tracking. Typed text is closest to Inter 400 at -0.04 em. Done text is closest to EB Garamond Italic. [INFERRED from glyph shapes at 720 px. The original sans is slightly heavier than Inter 400; Playfair Display Italic was tried and came out too wide and too bold.] (f111, f120)

## Brand slots
- `--brand-surface`: bar fill (#eeeade)
- `--brand-primary`: button and progress strip (#193527)
- `--brand-text`: typed text, caret, done text (#0a0805, done text #2d2f22)
- `--brand-text-inverse`: arrow and check (#edfcf1)
- `--brand-muted`: status label (#7f7c6f)
- `--brand-accent`: status dot (#abad7f)
- `--brand-font-mono`, `--brand-font-body`, `--brand-font-serif`: label, typed text, done text

## Params
`text` (typed), `done_text` (italic, empty = same), `label` / `sent_label` / `done_label`, `type_s` (first to last key; the send, done and exit move with it), `space_pause` (extra keystrokes of waiting after each space), `hold`, `x`, `y`, `width`.

## Trip-ups
- The original bar is never scaled. It opens by revealing its width from the left, so the label, text and button stay put while the right edge slides out (f98 to f100). Scaling it would squash the label.
- Long texts need a wider bar (`width`) or a smaller font. The text window clips at its right edge.
- The bar fades in from 67% at its first frame, so a cut placed right before it can look like a pop.
- The check script measures the button by the filled dark disc. While the bar is still opening, the background next to a clipped button merges into the disc; the reveal timing had to match within 2 px at f100 for that to read right.
- GSAP's power2 is cubic. power1 is the quadratic ease.
