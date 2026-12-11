# Cutout effects (things behind the person)

A cutout effect puts graphics between the clip and the person, so text or icons pass behind the head or body.

## How it renders

1. `effect.json` lists `"matte"` in `needs`.
2. `render.py` sees that and runs `matte.py` on the plate's span once per render (cached in `.matte-cache/` next to the output). The result is a see-through VP9 video holding only the person.
3. The fragment stacks its layers in track order: graphics that go **behind** the person, then the person video, then anything that goes **in front**.

```html
<div id="{{UID}}-behind" class="clip" data-fx="{{UID}}" data-start="{{AT}}" data-duration="{{DUR}}" data-track-index="{{TRACK0}}">...</div>
<video id="{{UID}}-person" src="{{MATTE}}" data-start="{{AT}}" data-media-start="{{MATTE_AT}}" data-duration="{{DUR}}" data-track-index="{{TRACK1}}" muted playsinline></video>
<div id="{{UID}}-front" class="clip" data-fx="{{UID}}" data-start="{{AT}}" data-duration="{{DUR}}" data-track-index="{{TRACK2}}">...</div>
```

- `{{MATTE}}` is the person video. `{{MATTE_AT}}` keeps it in sync with the clip. Use both exactly as above.
- Higher track index draws on top.
- The person video must not be transformed unless the clip under it gets the same transform (they have to line up).
- A cutout effect can't run on a flat test plate (`{"test": ...}`): there's no person to cut out. Use the user's test clip (`{"src": "<path>", "start": s}`, the clip `effect-library/library.json` names under `preview.plate`) or a frozen original frame (`{"still": "frame.jpg"}`), which does hold a person.

## Measuring the original

To check layer order on the creator's footage, cut a matte of the original window into your study folder (never the library):

```bash
fx matte clone-sessions/<session>/work/reel.mp4 clone-sessions/<session>/studies/<id>/orig-person.webm --start <f0/30> --duration <seconds> --width 720
```

Then, per frame, the graphic's visible pixels that fall inside the person mask tell you whether it's behind (hidden there) or in front (visible there). Compare that "occluded share" between original and rebuild. Matte edges are soft and imperfect around hair and hands, so measure inside the mask eroded by a few pixels.

## Trip-ups

- The matte model is MediaPipe selfie multiclass (Apache 2.0), stored in `effect-cloner/models/`. `doctor.sh` fetches it if missing.
- Dark clothes on a dark wall can leave holes at the edges (seen on the lower hand of the test clip). If it matters, raise `--feather` or accept it and note it.
- Matting a 2 s 1080x1920 span takes about 6 s.
