---
description: Set up Effect Cloner on this Mac. Checks and installs the tools, makes your workspace with the starter effects, and helps you make a brand file.
argument-hint: "[folder for your workspace]"
---

The plugin folder is `${CLAUDE_PLUGIN_ROOT}`. Wherever the skill or its reference files say `${CLAUDE_PLUGIN_ROOT}`, use that folder. Don't look for an environment variable.

Set up Effect Cloner for the user. They may not be technical: say what you're doing in one plain line per step, and never paste long tool output at them.

`FX` means this exact command: `"${CLAUDE_PLUGIN_ROOT}/engine/fx"` (keep the quotes).

1. **Check this Mac.** Run `FX doctor` (allow up to 10 minutes: the first run downloads the private Python, two models and the video renderer). It sets up everything that needs no permission by itself.
2. **If apps are missing** (the RESULT line lists fixes):
   - If the output says `ok Homebrew`, ask once: "I can install the missing apps (<list them>) with Homebrew. It takes a few minutes. Go ahead?" On yes, run `FX doctor --install`.
   - If Homebrew is missing, the user has to install it themselves (it asks for their Mac password, which you must never handle). Give them these exact steps: open the Terminal app (Command+Space, type Terminal, press Return), paste the Homebrew line from the fix list, press Return, type their Mac password when asked (nothing shows while typing, that's normal), and when it finishes, run the 2 lines it prints under "Next steps". Then say "tell me when it's done" and run `FX doctor --install` again.
   - Repeat until the RESULT line says all good. Then run `FX doctor` once more without `--quick` so the test render runs.
3. **Make the workspace.** Use the folder in "$ARGUMENTS" if they gave one. Otherwise ask once where it should go, suggesting `~/Movies/Effect Cloner`. Run `FX setup workspace "<folder>"`. It's safe to run again: it never overwrites their effects.
4. **Brand file.** Ask if they want their effects in their own brand colors, fonts and logo. If yes, follow "Make a brand file" in the effect-editor skill (read `${CLAUDE_PLUGIN_ROOT}/skills/effect-editor/SKILL.md`). If not now, tell them they can say "make my brand file" any time.
5. **Apify (optional).** Explain in 2 short lines: reel links usually download without anything extra. If a download fails, they can drop the .mp4 in, or add their own Apify key (Apify is a paid web-scraping service with a free tier) by double-clicking "Add Apify key" in their workspace folder. The key stays on their Mac and never goes through this chat. Check with `FX setup key-status`. Never ask them to paste a key into the chat. If they paste one anyway, don't repeat it back, and tell them to use the double-click file instead.
6. **Finish** with a short summary: where the workspace is, how many starter effects are in it, whether a brand file exists, and the 3 things they can do next:
   - `/effect-cloner:effects-gallery` to see the effects
   - `/effect-cloner:apply-effects` to put effects on a clip
   - `/effect-cloner:clone-reel <link>` to copy effects from a reel they like
