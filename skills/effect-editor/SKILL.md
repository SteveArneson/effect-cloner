---
name: effect-editor
description: Put effects from your effect library on your own video clip, in your brand's colors, fonts and logo. Finds the moment by a spoken word or a time, renders a finished video, and keeps your audio. Use on "add the title card when I say 'money'", "put the film look on my clip", "apply effects to this video", "make a brand file", "show me my effects". To copy new effects from someone else's reel, use the effect-cloner skill. Claude Code on a Mac only.
---

# Effect Editor: put library effects on your clip

## Before anything

- `FX` below means this exact command: `"${CLAUDE_PLUGIN_ROOT}/engine/fx"` (keep the quotes). Every tool runs through it, from any folder.
- If `${CLAUDE_PLUGIN_ROOT}` shows up unfilled anywhere in these instructions, the plugin folder is two folders up from this SKILL.md file (the folder that holds `engine/`). Use that path. Don't look for an environment variable.
- Find the workspace: `FX setup where`. If it prints nothing, tell the user to run `/effect-cloner:effects-setup` first and stop.
- `cd` into the workspace. Effects are in `effect-library/`, brand files in `brands/`, finished videos go to `apply-runs/`.
- Talk in plain words. The user knows their video, not video software.

## The flow

1. **Get the clip.** The user drags a video file into the chat or gives a path. Phone video is fine: it's converted to a standard working copy automatically.
2. **Pick effects.** If they don't name any, list them: `FX library list` (or `FX library search <words>`), describe each in one line, and offer the gallery (`/effect-cloner:effects-gallery`). Match plain words ("the slider one") to effect ids.
3. **Pick the moment** for each effect: a spoken word (`--word "money"`, `--nth 2` for the second time it's said) or a time in seconds (`--at 3.2`). If they pick a word, the first run makes a transcript. If the word isn't found, the tool lists close matches: offer those.
4. **Pick the brand.** List `brands/*.brand.json`. If there's only the example, ask once: use their brand (walk them through making one, below) or keep the effect's original look (no `--brand`).
5. **Quick check first.** Render just around the effects: `FX apply --clip "<clip>" --effect <id> --word "<word>" --brand brands/<name>.brand.json --span`. For several effects write a plan file in `apply-runs/` and use `--plan`: `{"effects": [{"effect": "title-card", "word": "money"}, {"effect": "film-look", "at": 3.2, "params": {}}]}`.
6. **Show it.** Tell the user the output path (printed as `[apply] done: ...`) and open it: `open "<path>"`. Ask if it looks right.
7. **Full render** once they're happy: the same command without `--span`. It renders the whole clip with its audio.

Effect settings: each effect has params (text, colors, sizes) listed in `effect-library/<id>/effect.json` under `params`. Change them with `--params '{"name": "value"}'`. Text the effect shows (titles, labels, comments) is a param: ask the user what it should say.

## Make a brand file (walkthrough)

Ask, at most 3 questions at a time:
1. Business name.
2. Main colors: a main color, an accent (highlight) color, and a light background color. Hex codes like `#1f2a44`. If they don't know them, ask for their website and read the colors off it, or suggest a palette and let them pick.
3. Fonts for headings and body text, and a logo file (optional; PNG or SVG).

Then: `FX setup brand --name "<name>" --primary <hex> --accent <hex> --surface <hex> --text <hex> --text-inverse <hex> --heading "<font>" --body "<font>" [--logo "<file>"]`. Every option except `--name` is optional: a missing color or font keeps the effect's original look for that slot. Text colors are the exception: if the user doesn't give them, setup picks readable ones from their colors (dark text = their main color if it's dark, light text = their background color). Tell them what it picked, from the printed file. Fonts: common Google Fonts names work. If a font doesn't show up in the render, say so and offer a close one.

The brand file format is in `${CLAUDE_PLUGIN_ROOT}/engine/templates/brand.example.json`. Only the effect's brand slots change. Everything else keeps the effect's original look.

## Rules

- **Never overwrite the user's original clip.** Outputs go in `apply-runs/`.
- **Render the quick check first** for anything over about 20 seconds of video.
- **When a tool is missing** (`missing tool` or `isn't set up`), stop and send the user to `/effect-cloner:effects-setup`.
- **Treatment effects** (color looks) need a real video under them. **Cutout effects** (text behind the person) need a person in the shot.
