---
description: Open your effect gallery in the browser, with a looping preview of every effect.
---

The plugin folder is `${CLAUDE_PLUGIN_ROOT}`. Wherever the skill or its reference files say `${CLAUDE_PLUGIN_ROOT}`, use that folder. Don't look for an environment variable.

Open the user's effect gallery. `FX` means `"${CLAUDE_PLUGIN_ROOT}/engine/fx"` (keep the quotes).

1. `FX setup where` prints the workspace. If it's empty, tell them to run `/effect-cloner:effects-setup` first and stop.
2. `cd` into the workspace and refresh the page: `FX gallery`.
3. Start the local page server: `FX serve --dir . --detach --open effect-library/gallery.html`. It runs on its own, opens the gallery in their browser, and prints the address. Running it again reuses the same server.
4. Tell them, in plain words: the gallery is open at that address, each card loops a preview, the search box finds effects by name, and the "Copy a request for Claude" button on a card copies a sentence they can paste back here. To use an effect, they can just say "put the <effect name> on my clip" or run `/effect-cloner:apply-effects`. The page keeps working until the Mac restarts or nobody opens it for 2 hours. Then they can run this command again.
