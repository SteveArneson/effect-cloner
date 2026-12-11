# Comment drop: motion spec

An empty white comment box fades in near the top left. Then a big bold word pops in above it, one letter at a time, each letter overshooting a little. After a short hold the letters fall into the box one by one: each shrinks and slides left toward its slot in the box and disappears behind the box's top edge. As each one arrives, it appears typed in the box, landing squashed and then standing up. The Post button turns dark green when typing starts. After the last letter the comment posts: a small name line appears, the word drops a little and shrinks, and the Post button fades into an outline heart.

The big letters take their colour from what is behind them: cream over the dark wall, dark green over the light ceiling. The switch is hard, pixel by pixel (the T sits half over the ceiling). (f596, f600)

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f589 to f614 (the reel's last frame). Frame numbers are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y). Effect time 0 = f588, the empty frame just before the box shows. (f588, f589)

## Trigger
- The box first shows at f589, 0.42 s after the word "comment" starts (f575.4). (f589)
- The letters start falling at f601, 0.18 s after "drop" starts (f595.5). (f601, f602)
- To reuse: place the effect at the start of the call-to-action word plus 0.4 s.
- Sound: no separate sound effect. Audio hits f591 (2.63), f597 (1.18), f602 (1.29), f606 (1.03) are all speech. (f591, f602, f606)
- The previous effect (c18, a different comment box) slides out at f583 to f586. It is not part of this effect. (f586, f587)

## Layers (bottom to top)
1. The clip. (f588)
2. The big letters: a copy of the clip cut to the letter shapes, recoloured cream or dark green by brightness. (f596, f600)
3. The comment box, drawn over the letters, so a falling letter vanishes behind its top edge. (f605, f606, f607)
4. The reference's own caption and checklist panel sit on top in the original. They are not part of this effect. (f600)

## Timing (every frame measured)
| Phase | Frames | Motion | Ease |
|---|---|---|---|
| Box in | f588 to f590 | opacity 0, 0.51, 1; slides down 0.014 H; grows from 0.96 | linear |
| Caret blink | f589 to f600 | on f589-f593, off f594-f595, on f596-f598, off f599-f600 | 3 on, 2 off |
| E, D, I, T pop in | f592, f593, f594, f595 | scale 0.6, 1.045, 1.06, 1.0 on the four frames after it shows, about the letter centre | keys |
| Hold | f598 to f600 | all four letters still | none |
| E falls | f601 to f606 | x and scale toward its typed slot (size 0.21), height toward the typed line | x, scale power2.in over 5 f; y power1.in over 5.3 f |
| D, I, T fall | start f602, f603, f604 | same, 1 frame apart | same |
| Letter typed | E f606, D f607, I f608, T f609 | lands squashed (width 1.22, height 0.5, on its baseline), full size next frame | keys |
| Caret | f601 to f609 solid, after the last typed letter; gone f610 | none | hard |
| Button turns dark | f605.9 to f607.3 | grey to dark green, cross-fade | linear |
| Box dip | f610 | box down 0.0025 H for one frame (contents hold still) | keys |
| Post | f611 | name line in, word 0.004 H lower and 0.95 size, button opacity 0.89 | hard |
| Heart | f612 | button gone, outline heart in its place | hard |
| End | f614 | still on screen (the reel ends) | none |

Measured big-letter tops during the fall (px at 720 x 1280): E 181, 186, 200, 229, 278 on f601 to f605; D 181, 186, 200, 229, 277 on f602 to f606; I 188, 200, 229, 278 on f604 to f607; T 187, 201, 229, 277 on f605 to f608. Every letter follows the same path one frame apart. (f601, f605, f606, f608)

Measured big-letter left edges while falling: E 104, 104, 103 (f603 to f605), D 184, 180, 171, 152 (f603 to f606). Letters further right travel further left, because each heads for its own slot in the box. (f603, f604, f605, f606)

Fall fit: centre-x progress 0.016, 0.07, 0.22, 0.52 on fall frames 1 to 4 matches (k/5)^3 (GSAP power2.in over 5 frames). Scale progress matches the same curve. Centre-y progress 0.03, 0.13, 0.30, 0.58 matches (k/5.3)^2 (power1.in). (f602, f603, f604, f605)

## Geometry
- Box: x 0.043 to 0.633, y 0.250 to 0.306 (425 x 72 px), corner radius about 0.021 W, white, no shadow. (f592, f600)
- Big word: centred over the box (x 0.338), baseline y 0.2125, cap height 0.0711 H. Letters at rest: E 0.144 to 0.244, D 0.257 to 0.371, I 0.382 to 0.418, T 0.422 to 0.531. (f598, f600)
- Avatar: circle centre x 0.092, on the box's middle line, diameter 0.058 W; green with a cream head-and-shoulders silhouette. (f600)
- Placeholder and typed word start at x 0.140. Placeholder cap 0.0133 H, baseline 0.2848. Typed word cap 0.0148 H, baseline 0.2887. Caret 0.0028 W by 0.0195 H. (f600, f610)
- Posted: name line baseline 0.2715, x-height 0.0066 H; word baseline 0.2926, cap 0.0141 H. (f612)
- Post button: pill 0.115 W by 0.034 H, 0.017 W in from the box's right edge, centred on its middle line; text cap 0.0102 H. Heart: 0.033 W wide, same centre. (f600, f609, f612)
- No rotation anywhere. (f596, f604)

## Colour
- Box #fdfdfd. Big letters over dark #efebdf, over light #193626 (the swap). (f598, f600)
- Avatar #7c977e, silhouette #ebf1da. Placeholder #a3a39e. Typed word #141414. (f600, f612)
- Post button grey #e6e4d7 with grey text; dark #274130 with light text #deeee1. Heart outline #929290. Time label #9d9d9d. (f600, f609, f612)
- Swap threshold: wall luma about 40, ceiling about 132. Set at 0.45 of full range. (f596)

## Fonts
- Big word and typed word: a heavy grotesque. Closest bundled match: Inter Black (900). Inter is a little narrower: E 65 px against 72 at the same cap height. [INFERRED from glyph shapes] (f600, f610)
- Placeholder, name line, button: Inter regular and semibold. [INFERRED] (f600, f612)

## Brand slots
- `--brand-surface`: big letters over dark (#efebdf)
- `--brand-primary`: big letters over light (#193626)
- `--brand-secondary`: dark Post button (#274130)
- `--brand-text-inverse`: text on the dark button (#deeee1)
- `--brand-accent`: drawn avatar (#7c977e)
- `--brand-text`: typed word, caret, name (#141414)
- `--brand-muted`: placeholder, time label (#a3a39e)
- `--brand-font-heading`: big and typed word. `--brand-font-body`: the rest.

## Content
The commenter name, time label, placeholder, button text and word are params with generic defaults ("you", "now", "Add a comment...", "Post", "EDIT"). The avatar is a drawn default silhouette, or the user's own image via the `avatar` param. Nothing from the reference's account is in the library. (f612)

## Check
54 of 54 metrics pass (round 2): box edges, fade and onset; each letter's top, bottom, centre, height scale, area scale, first and last frame; the typed word's edges, ink growth and timing; the name line; the caret blink; the button's grey-to-dark curve and the heart; eight flat colours. Rebuild plate: original frame f588 frozen, study folder only. (f588, f589, f614)

## Trip-ups
- A clipPath may not hold `<g>`. The big letters are `<text>` elements straight inside it.
- GSAP seeks with callbacks off, so `onUpdate` never fires in a render. The fragment draws through a setter method on one tween.
- GSAP `power2` is cubic. The x and scale fall is cubic (`power2.in`), the height is quadratic (`power1.in`).
- The default length (0.8833 s) lands the last frame on f614 exactly: 0.8833 x 30 = 26.5, so frame 26 shows and 27 doesn't. Don't round it up to 0.9.
- The default length assumes a 4-letter word. Each extra letter adds one stagger; pass a longer `duration`.
- The I is only 26 px wide. One pixel of width is 3.8%, more than the scale limit. The check measures scale from soft ink area (edge pixels count by coverage) and from height.
- The original's typed I pokes up a few pixels on f608 to f610. The rebuild leaves that out. (f608, f610)
- The original's I stays 26 px wide during the pop overshoot while E, D and T widen. Probably the app's text renderer snapping stems. The rebuild scales evenly. (f595, f596)
