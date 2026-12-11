# Phone frame zoom: motion spec

The clip shrinks into a cream phone with a black screen rim and two side buttons, sitting left of centre on a flat dark green background. A small video player bar (dark band, time, track, playhead) fades in at the bottom of the screen. The phone pushes in a little, holds, then zooms straight back up to full screen.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f427 to f443. Frame numbers are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y). "Unscaled" sizes are in the clip's own full-frame units, before the phone is scaled.

## Trigger
- It starts on the hard cut out of the title card: f426 is still the title card, f427 is the clip at 98% size with the rim just showing. (f426, f427)
- It lands back on full screen at f444, exactly where the word "playing" starts (14.80 s). It runs during the word "card," (13.84 s to 14.80 s). (f427, f444)
- Sound: none. The only audio hits nearby are speech (strength 1.0 to 1.7 at f423, f448, f450). (f423, f448)
- To reuse: place it so it ends where the next phrase starts (at = word start minus the duration).

## Timing (every frame measured: outer box of the cream body vs the flat background)
| Phase | Frames | Motion | Ease (fit error) |
|---|---|---|---|
| Shrink | f426.95 to f435.25 | screen scale 1 to 0.5183, centre (0.5, 0.5) to (0.3354, 0.4066) | power4.out (joint fit, worst 16% of the limits) |
| Push-in | f434.25 to f440 | scale x1.0606 about the phone's own centre (0.5197 to 0.5497), centre fixed | expo.out (rmse 0.0003) |
| Bar in | f431.5 to f434.25 | player bar opacity 0 to 1 | power2.out (rmse 0.004) |
| Zoom back | f438.9 to f444 | scale 0.5497 to 1, centre back to (0.5, 0.5) | power2.in (joint fit, worst 17% of the limits) |
| Bar out | f439.75 to f443.25 | player bar opacity 1 to 0 | linear (rmse 0.02) |
| End | f444 | full frame, no phone | none |

Measured screen scale (1 = full frame): f427 0.983, f428 0.767, f429 0.637, f430 0.567, f431 0.533, f432 0.521, f433 0.518, f434 0.520, f435 0.537, f436 0.546, f437 0.549, f439 0.550, f440 0.557, f441 0.581, f442 0.648, f443 0.784. (f427 to f443)

Measured centre: f428 (0.421, 0.455), f429 (0.376, 0.430), f431 (0.340, 0.410), f433 to f438 (0.3354, 0.4066), f441 (0.347, 0.414), f443 (0.423, 0.456). (f428, f433, f443)

f427 is measured from the screen edges instead (the body is off-frame on every side): video from y 0.005 to 0.988, rim at the bottom edge, so scale 0.983, centre (0.494, 0.496). (f427)

The content inside the screen is the whole clip frame scaled, not cropped: matching f427's frame into f436's screen gives scale 0.545 and centre (0.333, 0.405), the same as the body box. (f427, f436)

During the push-in the centre does not move, so it is a separate scale about the phone's own centre. One ease for the whole shrink plus push-in fits worse. (f434, f435, f438)

## Layers (bottom to top)
1. Flat background, #173626. (f436 corners and bottom, all the same hex)
2. Phone body: two side buttons on the left edge, cream body with a soft shadow below, black screen rim. (f436)
3. The clip, scaled, with rounded corners. (f436)
4. Player bar, clipped to the screen. (f436)
5. The reference's own checklist panel sits on top of everything in the original. It is not part of this effect. (f428, f443)

## Geometry (unscaled, the whole phone scales together)
- **Body:** screen plus 0.0611 W on every side (cream 0.042 W, then black rim 0.019 W). Fitted from three scales: 23, 25 and 28 px per side at scale 0.518, 0.566, 0.637. (f429, f430, f433)
- **Corners:** body radius 0.147 W, rim radius 0.105 W, screen radius 0.086 W. (f434, f437)
- **Side buttons:** stick out 0.023 W past the body's left edge. Top at 0.222 H and 0.332 H below the screen top, heights 0.0815 H and 0.1316 H. Color about #b9b0a5. (f436)
- **Shadow:** the background is about 8 luma levels darker right under the body, fading over about 0.1 W. Soft, offset down. (f436)
- **Player bar** (screen coords): dark band from y 0.8535 to the bottom, black at about 46% (content behind drops to 0.54 of its brightness). (f436)
- **Time:** "0:15" bright cream (#f6e9dd), " / 0:21" the same cream at about 60%. Digit height 0.023 H, baseline y 0.903, starts x 0.069. Mono, monospaced digits. JetBrains Mono at 0.0563 W with 0.05 em tracking matches the glyph widths. (f433 to f440) [INFERRED font]
- **Track:** x 0.063 to 0.922, centre y 0.935, about 0.009 W thick. Filled part #f2eae2, rest light at about 30%. (f436)
- **Playhead:** disc 0.033 W wide, #f3ebe0. It moves in real time: x 0.6632 at f433 to 0.6722 at f440, about 1/21 of the track per second, which matches the 0:21 label. (f433, f440)

## Colors
- Background #173626 (f436), body cream #eeebe0 (f436), rim #11110e (f436), side buttons #b9b0a5 (f436), knob #f3ebe0 (f436).

## Brand slots
- `--brand-primary`: the background (#173626)
- `--brand-surface`: phone body; side buttons are a darker mix of it (#eeebe0)
- `--brand-font-mono`: player bar time (JetBrains Mono)

## Params
- `scale`, `x`, `y`: where the phone lands. `push`: the small push-in. `hold`: how long it stays small before zooming back.
- `time_now`, `time_total`, `progress`, `total_s`: the player bar text and playhead.

## Trip-ups
- The body runs off every edge on f427 and f443 partly, so measure the body box from whichever edges are visible and derive scale from top plus bottom. On f427 use the screen rim instead. (f427, f443)
- The left side buttons stick out, so measure the left edge low on the phone, below them. (f436)
- The reference's panel covers the phone's right edge above y 0.60 on the big frames. Measure the right edge below it. (f428, f442)
- f444 is also where the reference's own footage changes framing (a punch-in), so the frame after the effect looks tighter than the clip inside the phone. That is the reference's edit, not this effect. (f427, f444)
- The effect needs a video under it. On a flat color the screen is empty.
