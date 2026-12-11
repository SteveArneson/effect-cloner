# Reel feed: motion spec

The speaker flicks up out of frame and the screen becomes a fast scroll through a phone-style reel feed. Eight full-screen cards go by, each held sharp for one or two frames, with a heavy up-down motion blur on the frame between two cards. The last card whips away upward and the speaker comes back up from below.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f485 to f506. Frame numbers are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y).

## Why this recipe
Tagged "other" by the scan. It is a **treatment** with `needs: ["video"]`: the clip itself moves (a copy scrolls up and out at f485 and back in from below at f505 to f506, blurred with the scroll), and for 18 frames the whole frame is replaced by cards. It is not an overlay, because the clip does not stay put under it. No matte: nothing passes behind the person. (f485, f505, f506)

## Trigger
- The speaker says "reel feed": "reel" starts at 16.04 s (f481), "feed," runs to 16.99 s (f510). (f481, f493, f510)
- The first scroll starts at f484.28, 0.10 s after the word start. The clip is back at rest on f507. (f485, f507)
- Sound: none. The only audio hit nearby is speech (strength 1.35 at f504). (f504)

## How it was measured
Each streaked frame was fitted as the sharp frame before it scrolled up plus the sharp frame after it coming in below, meeting at a boundary y, then blurred up-down. Row profiles on x < 0.6 W keep the reference's own effect-list panel (x 0.66 to 0.97, y 0.15 to 0.6, another overlay) out of the fit. A Gaussian blur fits better than a box blur (rms 2.1 to 3.0 vs 2.8 to 3.6 grey levels on f485, f488, f494, f505, f506). Sharp frames before and after each streaked frame show the card fully in place (the chrome sits at the same rows on f486 and f487). (f485 to f506)

## Timing
| Frame | What you see | Boundary y (scroll of the outgoing card) | Blur sigma |
|---|---|---|---|
| f484 | clip at rest | | 0 |
| f485 | clip scrolled up, card 1 coming in | 0.550 (0.450) | 0.0367 H |
| f486 to f487 | card 1 sharp | | 0 |
| f488 | card 1 to 2 | 0.498 (0.502) | 0.0371 H |
| f489 to f490 | card 2 sharp | | 0 |
| f491 | card 2 to 3 | 0.482 (0.518) | 0.0383 H |
| f492 to f493 | card 3 sharp | | 0 |
| f494 | card 3 to 4 | 0.456 (0.544) | 0.0406 H |
| f495 | card 4 sharp | | 0 |
| f496 | card 4 to 5 | 0.449 (0.551) | 0.0398 H |
| f497 to f498 | card 5 sharp | | 0 |
| f499 | card 5 to 6 | 0.450 (0.550) | 0.0402 H |
| f500 | card 6 sharp | | 0 |
| f501 | card 6 to 7 | 0.449 (0.551) | 0.0395 H |
| f502 | card 7 sharp | | 0 |
| f503 | card 7 to 8 | 0.452 (0.548) | 0.0406 H |
| f504 | card 8 sharp | | 0 |
| f505 | card 8 out, clip coming up | 0.387 (0.613) | 0.0430 H |
| f506 | clip almost home | 0.051 (0.949) | 0.0105 H |
| f507 | clip at rest | | 0 |

Card holds: 2, 2, 2, 1, 2, 1, 1, 1 frames. The scroll speeds up a little after card 3. (f486 to f504)

## Motion model (what the fragment does)
- **Card to card:** each scroll is a straight-line move of one full frame height over 1.6 frames (0.0533 s). With only one in-between frame per scroll the shape can't be seen; straight is the simplest fit, and 1.6 frames is the longest span that keeps both neighbours fully sharp while giving the measured mid-scroll values. [INFERRED shape]
- **Scroll starts** (effect time 0 = f484.28): 0, 2.92, 5.89, 8.85, 10.84, 13.84, 15.84, 17.84 frames. Solved from the boundary on each streaked frame: centre = f + (0.5 - scroll) x 1.6. (f485, f488, f491, f494, f496, f499, f501, f503)
- **Whip back:** circ.out from f504.58 to f506.6 (2.02 frames). Fitted to the scroll on f505 and f506 and to their blur (the blur follows the speed). circ.out fit error 0.010, power2.out 0.015, power1.out 0.024. (f505, f506)
- **Blur:** up-down only (the reference's panel stays sharp, and side-to-side detail survives in every streaked frame). Gaussian sigma = 0.0613 x the distance moved in 1/30 s, which gives 0.038 H mid-scroll and the smaller blur on f506 as the whip slows. (f485, f488, f506)
- **One strip:** the clip, the eight cards and the clip again are stacked one frame-height apart and scroll together, so the outgoing card's bottom edge is always the incoming card's top edge. The fits with that rule leave rms errors of 1 to 3 grey levels. (f485 to f506)

## Layers (bottom to top)
1. The clip (plate). (f484)
2. A copy of the clip that scrolls up and out, then back in from below. (f485, f506)
3. The cards, full frame each. In the original they are third-party reels; here they are your clip at later moments, your own media, or drawn placeholders. (f486 to f504)
4. App chrome on each card, scrolling and blurring with it. (f486, f489)
5. The reference's own effect-list panel sits on top in the original. It is not part of this effect. (f485 to f506)

## Chrome geometry (measured on every sharp card frame, redrawn as generic shapes)
- **Icon column:** centre x 0.930. Icons (white stroke extents): bubble y 0.6465 (0.051 W x 0.029 H), loop y 0.7359 (0.049 W x 0.036 H), send y 0.8281 (0.051 W x 0.027 H), save y 0.9168 (0.043 W x 0.028 H). Spacing about 0.090 H. Two cards sit 0.009 H higher. (f486, f489, f492, f500, f504)
- **Heart:** hidden under the reference's panel in the original. Placed at y 0.557, one spacing above the bubble, with its count at 0.593 (the top of that count shows at y 0.60 on f489). [INFERRED] (f486, f489)
- **Counts:** centred 0.036 H below each icon, digit height 0.008 H (Inter 600 at 0.0113 H). (f486)
- **Top bar:** back arrow at (0.085, 0.041), 0.024 W x 0.025 H. Search at (0.925, 0.041), 0.050 W x 0.027 H. (f486, f497)
- **Handle row:** centre y 0.962. Avatar circle 0.081 W, centre x 0.076. Handle bold, about 0.014 H. Outlined follow button 0.026 H tall. (f486, f502)
- **Stroke:** about 0.005 W. (f486)

## Colors
- Chrome white: #fdf6f7, #f9f7f5, #f8f7fe on three cards (median of the icon strokes). Drawn as `--brand-text-inverse`, default #ffffff. (f486, f489, f497)

## Font
- App UI sans. Inter is the closest bundled font. [INFERRED]

## Brand slots
- `--brand-text-inverse`: chrome icons and text (#ffffff)
- `--brand-font-body`: counts, handle, follow button (Inter)
- `--brand-primary`: avatar circle and placeholder card 1
- `--brand-accent`, `--brand-secondary`, `--brand-muted`: placeholder cards 2 to 4

## Left out on purpose
- Every card's contents, the account avatars, handles, verified badges, captions, tag pills and the platform's own icons. Cards take your media or clip; icons are redrawn as a plain heart, bubble, loop, arrow and bookmark; the handle is `@yourhandle`.
- The reference's effect-list panel (another overlay).

## Trip-ups
- **Blurring each card on its own leaves a seam.** A blur that fades both cards' edges lets the clip under them show through at the join. Each card gets its own filter, and the card drawn underneath gets its alpha doubled so its edge stays solid; the card on top keeps a soft edge. This rebuilds a blur across the join.
- **A 2-frame scroll smeared the sharp frames.** With the measured mid-scroll values, a 2-frame span ends 0.1 frame after the next whole frame, so "sharp" frames came out 5% scrolled and blurred. 1.6 frames fixes it.
- **A box blur measured wrong in both directions.** Big Gaussian blurs measured short and small ones long against a box model. The original is a Gaussian, so both the fragment and the check use Gaussians.
- **The streak test needs to be relative.** Flat placeholder cards and busy reels give very different detail ratios; a frame counts as streaked when its ratio is under 0.75 of its sharper neighbour's.
- **Clip mode needs a long enough clip.** Card n plays your clip n x `clip_step` seconds later; past the clip's end it freezes.
- **Changing the number of cards:** shorten `starts` and move `back_at` to just after the last start.
