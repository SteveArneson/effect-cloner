# Punch-in cuts: study

Reference clip, candidate c20, frames f229 to f300. 30 fps, 720x1280.

## What the scan suggested

At f229 the shot looks tight, at f264 wide, at f299 tight again (f228, f229, f263, f264, f297, f298, f299). Those are the
frames where one overlay leaves and the next starts (File drop ends f228, NLE timeline runs f230-f263, Jiggle delete
runs f269-f298).

## What was measured

**The camera framing never changes at those frames.** The room behind the speaker (the ceiling corner and the left
wall with the framed picture) was fitted frame by frame against f300 with ECC, never using the speaker, the reference's
checklist panel or any overlay:

| Frame | Room scale vs f300 | Room centre (x, y) |
|---|---|---|
| f228 (before cut 1) | 0.9999 | 0.500, 0.500 |
| f229 (cut 1, "tight") | 0.9996 | 0.500, 0.500 |
| f263 (before cut 2) | 0.9989 | 0.499, 0.500 |
| f264 (cut 2, "wide") | 0.9987 | 0.499, 0.500 |
| f298 (before cut 3) | 0.9997 | 0.500, 0.500 |
| f299 (cut 3, "tight") | 0.9997 | 0.500, 0.500 |

Zoom ratio across each cut (after / before): 0.9996, 0.9998, 1.0000 (f229, f264, f299). Rotation within 0.04 degrees.
Every frame from f222 to f306 sits within 0.13% scale and 0.001 of the frame in centre (f222, f264, f300, f306).

**Hard cut or eased? Blur? Settle?** None of these apply: there is no framing change to time. The room matches f300
with ECC correlation 1.000 on each cut frame, so it is not blurred either (f229, f264, f299).

**The tight and wide look is the speaker leaning.** The head, matched on its own (ORB on the face region) against f300,
changes size smoothly: 0.970 at f229, 1.019 at f232, 1.082 at f236, 1.068 at f250, 0.979 at f262, 0.968 at f264,
1.030 at f272, 0.994 at f296, 0.992 at f299, 1.037 at f303. No step at any cut frame: f262 to f265 run 0.979, 0.975,
0.968, 0.973 (f262, f263, f264, f265).

**Whole reel (f0 to f614).** The same room fit over every frame finds no punch-in anywhere. Where a room patch is clear
of overlays (394 frames, correlation 0.985 or better) the room scale stays within 0.2% of f300 in f5-f14, f29-f36,
f60-f81, f95-f169, f188-f197, f221-f323, f479-f484, f547-f572 and f609-f614. Small exceptions: f170-f183 read 0.990
with -0.55 degrees on the wall patch only, while the Icon strike overlay covers the ceiling (an overlay edge or a tiny
drift, not a cut); f585 reads 1.016 on one frame. The only large framing changes belong to other effects: the film-look
zoom jolt (1.045 at f390), the phone frame zoom (f427-f444), the playing grid (f447-f453) and the reel feed exit (f506,
f507). Frames under the title card, the kinetic hook text and the file drop card (f15-f28, f37-f59, f198-f218,
f408-f426) cover both room patches and could not be measured. Study files: `studies/punch-in-cuts/scan_room.py` and
`scratch/room_all.txt` in the session folder.

## What the effect does

Because the reel has no punch-in to copy, the effect is the standard editing move the user asked for: a copy of the
clip that re-frames at given cut times.

- `cuts`: list of `{at, scale, cx, cy}`. `at` is seconds from the effect start. `scale` 1 is the clip's own frame,
  1.15 is 15% tighter. `cx, cy` is the point of the clip that sits at the frame centre, clamped so no edge shows.
- Hard cuts by default: the new framing shows on frame `round(at * 30)` of the effect, with no blend.
- Optional `ease_s` (eased zoom from each cut time) and `settle` (hard cut that lands a little tighter and settles).
- Defaults: cuts at 0, 35 and 70 frames (the c20 cut spacing, f229, f264, f299), scale 1.15 / 1.0 / 1.15, centre
  (0.5, 0.45) for the tight framing so the face stays centred [INFERRED: a common punch-in level, not measured].

## Timing (defaults, effect frames; the reel frames in brackets)

| Effect frame | Reel frame | Framing |
|---|---|---|
| 0 | f229 | scale 1.15, centre (0.5, 0.45) |
| 35 | f264 | scale 1.0 (the clip's own frame) |
| 70 | f299 | scale 1.15, centre (0.5, 0.45) |
| 72 | f301 | effect ends, clip shows unscaled |

## Trip-ups

- Placement lands on frame `ceil(at * 30)`. If `at` is computed as a whole frame time like 0.5, float error can push
  it one frame late. Place a hair early (0.4983 for frame 15) when a cut must hit an exact frame.
- Scale below 1 is clamped to 1: the effect only crops. To get a "wide" cut, open tight (a cut at 0) and cut back to 1.
- The tight crop scales the whole clip, so any burned-in text or overlay in the source clip scales with it. Put
  captions and overlays on tracks above this effect.
- The reel's own "tight/wide" moments came from the speaker leaning toward and away from the camera (f229-f236,
  f264-f272). If the footage already has that, a small punch-in (1.08 to 1.12) reads more naturally than 1.2+.
