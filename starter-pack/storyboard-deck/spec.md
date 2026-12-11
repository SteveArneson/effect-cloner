# Storyboard deck: motion spec

A deck of storyboard cards slides in from the left edge, script side up. The cards deal off the deck one by one. Each one turns face up while it flies right, tilted, and lands in a row of portrait thumbnails. The last card turns over where the deck was, pops up big for a moment, then drops into place. The row gives a small bump, rests, and falls off the bottom of the frame.

Reference: a common motion-graphics technique, measured at 30 fps on reference frames f126 to f160. Frame numbers below are the reference's (0-based, frame f shows at f/30 s). Positions are fractions of frame width (x) or height (y). Every card pose was measured by matching that card's own settled look (f155) under rotation and scale, every frame f122 to f163.

## Trigger
- The deck starts moving at f126.25, 0.03 s before the whisper start of the key word (4.24 s, f127.2). (f126, f127)
- The effect's t = 0 is f124.5. To reuse: place it at the word's start - 0.09 s.
- Sound: no separate sound effect. Audio hits in the window (f128, f132, f140, f146, f153) are speech, strength 1.0 to 2.1. (signals.json)

## Timing
D is each flying card's edge-on frame: f127 (card 5, rightmost), f130 (card 4), f133 (card 3), f136 (card 2). The fits pool all four cards, which move the same way relative to D.

| Phase | Frames | Motion | Ease (fit error) |
|---|---|---|---|
| Deck slides in | f126.25 to f130.5 | right edge 0 to 0.185 W (off the left edge to rest) | power4.out (rmse 0.0018) |
| Top back nudges out | D-1.5 to D-1 | deck's top card moves right 0.019 W, 0.015 W, 0.007 W (2nd, 3rd, 4th deal), the next card shows under it | linear |
| Card leaves deck | D-0.5 | top back hides, the front shows edge-on | cut |
| Fly | D-1 to D+5 | x from the deck to the slot | power3.out (rmse 0.003) |
| Turn over | D-2 to D+3.25 | visible width 0 to 1 (pure horizontal squash, no perspective) | expo.inOut (rmse 0.006) |
| Tilt | D-0.25 to D+3.5, then D+4 to D+5 | 12 deg to -1 deg, then to 0 | power3.inOut (rmse 0.05 deg), linear |
| Scale | D+1.5 to D+4.5 | 1.04 to 1 | sine.in (rmse 0.005) |
| Last card turns over in place | f142.5 | deck hides, card 1 front shows | cut |
| Last card pop | f142.25 to f144 | scale 1 to 1.23 around a point 20% in from its left, on its bottom edge. Width 0.7 to 1 (the turn) | power2.out |
| Last card drops in | f145.75 to f147 | scale 1.23 to 1 | power2.in |
| Row bump | f147 to f148, f149 to f152 | whole row scales 1.016 about its centre and back | power1.out, sine.inOut |
| Drop | f157 to f161.25 | row y + 0.8 H (gone by f161) | power3.in (rmse 0.0009) |

Measured flying card x as a share of the deck-to-slot distance (mean of 4 cards): D+1 0.808, D+2 0.942, D+3 0.989, D+4 0.998. (f128 to f141)
Measured tilt: D+1 10.8 deg, D+2 1.8, D+3 -1.0, D+4 -1.0, D+5 0. Visible width / height: D+1 0.82, D+2 0.98, D+3 0.99. Scale: D+1 1.04, D+2 1.04, D+3 1.03, D+4 1.01. (f128 to f141)
Card 1: f143 x 0.118, y 0.667, scale 1.20, width ratio 0.93. f144 to f146 x 0.121, y 0.664, scale 1.23. f147 x 0.111, y 0.684, scale 0.99. (f143 to f147)
Row bump: card 5 x 0.801 (f147), 0.807 (f148, f149), 0.805 (f150), 0.801 (f152). Card 1 mirrors it. (f147 to f152)
Drop: row y offset 0.003 (f158), 0.041 (f159), 0.200 (f160), no cards at f161. (f158 to f161)

## Layers (bottom to top)
1. The footage, untouched.
2. The deck: one card back per card, stacked on the leftmost slot, tilted -3 deg, the next card to deal on top. (f140)
3. Card fronts, each in its slot. Later cards draw over earlier ones and over the deck. (f137, f143)

## Geometry and color
- **Row:** 5 cards, centres x 0.111, 0.283, 0.456, 0.628, 0.801 (slots 0.1726 W apart, row centre 0.4558), centre y 0.684. (f155)
- **Card:** 0.1425 W x 0.157 H (103 x 201 px at 720 wide), corners about 0.003 W, a faint dark halo. (f150, f155)
- **Front:** picture inset 2.9% of the card width each side, 1.25% from the top, 85.1% of the card high (9:16). Dark strip 87.1% to 90.6% down with a tiny label left and timecode right. Italic serif caption below. (f150 zoom)
- **Back (deck):** header bar 6% of the card high with label and timecode, italic script line, a note in small serif, a pill button at the bottom. (f140 zoom)
- **Deck:** rests at x 0.046 to 0.185 (paper rows y 0.70 to 0.72), tilt -3 deg from both side edges. Its cards have a thin gray edge and shadow, so the card under a nudged one shows as a separate sliver. Nudge frames: x 0.069 to 0.204 (f129), 0.063 to 0.199 (f132), 0.055 to 0.190 (f135). (f129 to f142)
- **Colors:** card paper #efebdf, deck paper #f2eee2, strip #253c2c, deck header #263f2e, caption ink about #3b3a33. (f140, f150)
- **Fonts:** captions and script in an old-style italic serif: EB Garamond is the closest bundled match. Labels in a small mono: JetBrains Mono. [INFERRED from glyph shapes at 720 px]

## What changed on purpose
- The reference cards show its own footage and script text. Here every picture is a param (`images`, your own 9:16 frames) with neutral placeholder art drawn for this effect, and every text is a param (`captions`, `labels`, `timecodes`, `scripts`, `notes`, `button`).
- The deck's button text is a param (default "Add a note").
- For a card count other than 5, the flying cards share the same 9-frame deal window (f127 to f136) and the last card still pops at f142.5, so the length stays the same.

## Brand slots
- `--brand-surface`: card paper (#efebdf)
- `--brand-primary`: picture strip and deck header (#253c2c)
- `--brand-text`: captions (#3b3a33)
- `--brand-font-serif`, `--brand-font-mono`, `--brand-font-body`: captions and script, labels, deck button

## Trip-ups
- The edge-on frame of each flying card (f127, f130, f133, f136) is a sliver too thin to match. Its spot was read by eye: about 0.43 to 0.55 of the way from the deck to the slot, tilted about 12 deg, front face showing. (f127, f130, f133, f136 zoom)
- The row is still bumping at f148 to f150. Take settled templates from f152 or later.
- Many cards look alike (same frame, strip and caption). Match each card against its own settled look, weight only the picture, and only in its own video. Placeholder pictures need different layouts, not only different colors, or a gray match mixes them up.
- The card paper is close to the shirt color. Paper-run measures need luma above 230: paper sits at 235 to 238, the shirt's highlights reach 228.
- The drop's ease past f160 is [INFERRED]: only three frames move (f158 to f160) and no card shows at f161, so the fit needs the cards off screen by f161.
- The list order is deal order: the first item lands on the right and the last one pops on the left, as in the original.
