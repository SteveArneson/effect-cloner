---
description: Put effects from your library on your own video clip, in your brand.
argument-hint: "[video file] [what to add and when]"
---

The plugin folder is `${CLAUDE_PLUGIN_ROOT}`. Wherever the skill or its reference files say `${CLAUDE_PLUGIN_ROOT}`, use that folder. Don't look for an environment variable.

Use the effect-editor skill (read `${CLAUDE_PLUGIN_ROOT}/skills/effect-editor/SKILL.md` and follow it). The user's request: $ARGUMENTS

If they didn't give a clip, ask them to drag the video file into the chat. If they didn't say which effects, list the library in plain words and offer the gallery.
