---
description: Copy the motion effects from a reel you like into your effect library. Give it a reel link or a video file.
argument-hint: "<reel link or video file>"
---

The plugin folder is `${CLAUDE_PLUGIN_ROOT}`. Wherever the skill or its reference files say `${CLAUDE_PLUGIN_ROOT}`, use that folder. Don't look for an environment variable.

Use the effect-cloner skill (read `${CLAUDE_PLUGIN_ROOT}/skills/effect-cloner/SKILL.md` and follow it) to clone effects from: $ARGUMENTS

If no link or file was given, ask for one: an Instagram reel link, or drag a video file into the chat.
