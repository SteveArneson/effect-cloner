---
name: effect-cloner
description: Clone the motion effects from a reel you liked (an Instagram link or any video file) into your own reusable effect library. Finds every effect frame by frame, asks which ones to clone, rebuilds each one from scratch, checks the rebuild against the original with measured pass/fail numbers, and logs it with a looping preview in a gallery. Use on "clone the effects in this reel", "copy that transition", "what effects are in this video", or a pasted reel link. To put effects on your own clip, use the effect-editor skill. Claude Code on a Mac only.
---

# Effect Cloner: clone effects from a reel

The user gives you a reel they liked. You find every motion effect in it, the user picks, you rebuild each pick as a reusable effect, prove it matches with numbers, and log it in their library.

## Before anything

- `FX` below means this exact command: `"${CLAUDE_PLUGIN_ROOT}/engine/fx"` (keep the quotes). The reference files write it as `fx`. Every tool runs through it, from any folder.
- If `${CLAUDE_PLUGIN_ROOT}` shows up unfilled anywhere in these instructions, the plugin folder is two folders up from this SKILL.md file (the folder that holds `engine/`). Use that path. Don't look for an environment variable.
- Find the workspace: `FX setup where`. If it prints nothing, or `FX doctor --quick` reports problems, stop and tell the user to run `/effect-cloner:effects-setup` first.
- `cd` into the workspace for all work. Paths below are relative to it: `effect-library/`, `clone-sessions/`, `apply-runs/`, `brands/`.
- The engine's code (to read, never to edit) is in `${CLAUDE_PLUGIN_ROOT}/engine/scripts/`. A finished example study is in `${CLAUDE_PLUGIN_ROOT}/examples/grade-slider-study/check.py`, and its finished effect is `effect-library/grade-slider/`.
- Talk to the user in plain words. They are not video engineers. Say what you're doing in one line at each step.

## The flow

1. **Get the video.** Make a session folder `clone-sessions/<yyyy-mm-dd>-<short-name>/`.
   - From a link: `FX fetch clone-sessions/<session> --link "<reel link>" --name reel --frames`. It tries the user's own Apify key (if they added one), then a direct download. It prints which route worked. Tell the user.
   - If both fail, it says so. Ask the user to download the reel themselves and drag the .mp4 into the chat, then: `FX fetch clone-sessions/<session> --input "<file>" --name reel --frames`.
   - A video file they drop in works the same way.
   - Then `FX transcribe clone-sessions/<session> --name reel`.
2. **Scan, three zoom levels.**
   - Level 1, numbers for every frame: `FX scan signals clone-sessions/<session>`. Look at `scan/activity.png` and the `events` in `scan/signals.json`.
   - Level 2, your eyes every 0.25 s: `FX scan sheets clone-sessions/<session>`. Read every sheet. Write the first list of suspects.
   - Level 3, your eyes on every frame of each suspect window ±6 frames: `FX scan tiles clone-sessions/<session> --from F --to F --grid --tag <id>`. Fix exact first and last frames. Split or merge.
3. **Write `candidates.json`** in the session: `{"source": {"url", "note"}, "candidates": [{"id": "c01", "name", "kind": "effect"|"persistent", "recipe": "overlay"|"treatment"|"cutout"|"other", "f0", "f1", "trigger", "confidence": "high"|"medium"|"low", "desc", "unsure"}]}`. Cite frames in desc. Then `FX scan clips clone-sessions/<session>` and `FX scan page clone-sessions/<session>`.
4. **Stop 1: pick.** Serve and open the pick page: `FX serve --dir . --detach --open clone-sessions/<session>/candidates.html`. Report how many effects you found. Ask only about low-confidence ones, at most 3 questions at a time. The page has a "Copy my picks" button for the user's answer.
5. **Clone each pick** with `references/clone-one-effect.md` (read it now). One helper agent per effect, **2 at a time, on the Sonnet model** (bigger batches burn through usage limits fast). Give each helper: that file, the `FX` command written out in full, the workspace path, its candidate id, and the finished example `effect-library/grade-slider/` plus `${CLAUDE_PLUGIN_ROOT}/examples/grade-slider-study/check.py`. A treatment (changes the video's own pixels) is the riskiest kind: clone one first and check it before starting others. Cutouts (pass behind the person) follow `references/cutout.md`.
6. **Strict check.** Every effect gets a `match.json` from measuring the same features on the original and the rebuild. Limits and methods are in `references/clone-one-effect.md`. Up to 3 tuning rounds. Never loosen a limit to pass. A rebuild that still fails is logged with its failures shown.
7. **Stop 2: compare.** `FX compare clone-sessions/<session>/studies/<id>` makes `compare/compare.html`: original beside rebuild, synced, frame-steppable, with the numbers and the 5 worst frames. Open it through the server: `FX serve --dir . --detach --open clone-sessions/<session>/studies/<id>/compare/compare.html`. The user approves or says what's off.
8. **Log.** `FX library add effect-library/<id> --match clone-sessions/<session>/studies/<id>/match.json` (renders the preview, checks for near-duplicates, validates). Mark approved ones `FX library status <id> verified`. Rebuild the gallery: `FX gallery`.
9. **Wrap up.** Tell the user what's in the library now, and that `/effect-cloner:apply-effects` puts these effects on their own clip.

## Rules

- **Copy technique, not content.** The library never holds the source creator's footage, frames, audio, logos, profile photos, other creators' reels or their handle. Rebuild graphics as your own SVG/CSS. Third-party images in an effect become a param with neutral placeholders. `source` in effect.json is a credit link only.
- **Everything stays on this Mac.** `clone-sessions/` holds the downloaded reel. Never share or upload it.
- **No absolute paths** inside effects. `FX library validate` catches them.
- **Deterministic renders:** no random numbers, clocks, timers or `.play()` in fragments.
- **Say what's measured and what's guessed.** Specs cite frames for every claim. Guesses (fonts, hidden layers) are marked as inferred.
- **Don't edit a verified effect in place.** Copy it to a new id or bump `version`, and re-run its check.
- **When a tool is missing** (`missing tool` or `isn't set up`), stop and send the user to `/effect-cloner:effects-setup`.

## References

- `references/clone-one-effect.md`: the per-effect procedure, check limits, fragment rules. Give this to each helper agent.
- `references/cutout.md`: effects that pass behind the person.
- `references/effect-format.md`: the effect folder, params, brand slots and placeholders.
- `references/trip-ups.md`: things that went wrong before and how they were fixed.

## Tools (all through FX)

`doctor` setup check · `setup` workspace and brand files · `fetch` download and working copy · `transcribe` word times · `scan` the three-level scan and pick page · `measure` shared measuring code (import it in check scripts) · `matte` person cutout · `render` render a job · `compare` compare page · `library` add, list, search, validate, preview, status · `gallery` gallery page · `apply` put effects on a clip · `serve` local page server.
