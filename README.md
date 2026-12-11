# Effect Cloner

See a reel with a cool effect? Copy the effect, then put it on your own videos in your brand colors.

Effect Cloner is a plugin for Claude Code. You paste a reel link. Claude finds every motion effect in it (title cards, color looks, pop-up comments, sliding cards), asks which ones you want, and rebuilds them from scratch. Each rebuild is checked against the original with real measurements before it goes in your library. Then you say "put the title card on my clip when I say *money*" and get a finished video back.

It comes with **20 starter effects**, so you can try it before cloning anything. 17 are fully checked. 3 are marked *draft* because they still have a small known flaw, and the gallery says what it is.

**You need:** a Mac, the [Claude desktop app](https://claude.com/download) on a paid Claude plan, an internet connection, and about 2 GB of free space. Cloning effects uses a lot of Claude usage. The Max plan is best if you clone often.

---

## Install (3 steps)

**1. Download the plugin.** Download [effect-cloner.zip](https://github.com/SteveArneson/effect-cloner/releases/latest/download/effect-cloner.zip). Don't unzip it.

**2. Add it to Claude.** In the Claude desktop app, open **Settings > Plugins > Add > Upload plugin** and pick the zip you just downloaded.

**3. Run setup.** Open the **Code** tab, pick any folder, and type:

```
/effect-cloner:effects-setup
```

Setup checks your Mac and installs what it can by itself. It makes a folder for your effects (`Movies/Effect Cloner`) with the 20 starter effects inside, and helps you make a brand file with your colors, fonts and logo. If your Mac is missing an app, it tells you exactly what to paste and where. The first run takes about 5 to 10 minutes.

## Use (3 steps)

**1. See your effects.**

```
/effect-cloner:effects-gallery
```

Your browser opens a page with a looping preview of every effect.

**2. Put effects on your video.**

```
/effect-cloner:apply-effects
```

Drag your video into the chat and say what you want, like *"add the title card when I say 'money', in my brand."* You get a short preview first, then the full video. Finished videos go in `Movies/Effect Cloner/apply-runs`.

**3. Copy effects from a reel you like.**

```
/effect-cloner:clone-reel https://www.instagram.com/reel/...
```

Claude shows you every effect it found. You pick, it rebuilds them, shows you the original next to the copy, and adds the ones you approve to your library.

You don't have to use the slash commands. You can also just ask: *"clone the effects in this reel"* or *"put the film look on my clip."*

---

## Questions

**A reel won't download.** Download the video yourself (save it as an .mp4) and drag it into the chat. That always works.

**Do I need Apify?** No. Apify is an optional paid service (with a free tier) that downloads reels more reliably. To add your own key: open your `Effect Cloner` folder and double-click **Add Apify key**. A window asks for the key and saves it on your Mac only. Find your key at [console.apify.com](https://console.apify.com) → Settings → API & Integrations. Never paste the key into the chat.

**Setup says an app is missing.** Run `/effect-cloner:effects-setup` again and follow the steps it gives you. Most fixes are one line pasted into the Terminal app.

**Where's my stuff?**
- `Movies/Effect Cloner/effect-library`: your effects
- `Movies/Effect Cloner/brands`: brand files
- `Movies/Effect Cloner/apply-runs`: finished videos
- `Movies/Effect Cloner/clone-sessions`: reels you studied. These stay on your Mac and are never shared.
- `~/.effect-cloner`: the tools setup downloaded (about 600 MB)

**How do I update?** Download the newest zip and upload it the same way (**Settings > Plugins > Add > Upload plugin**). Your effects and brand files are never touched.

**How do I remove it?** Open **Settings > Plugins** and remove Effect Cloner. To also free the space the tools use, delete the `.effect-cloner` folder in your home folder. Your `Effect Cloner` folder of effects stays until you delete it.

## Use Claude Code in the Terminal instead?

Type these two lines in Claude Code, restart it, then run `/effect-cloner:effects-setup`:

```
/plugin marketplace add SteveArneson/effect-cloner
/plugin install effect-cloner@effect-cloner-marketplace
```

## Credits

Free and open source under the MIT license. Built on HyperFrames (Apache 2.0), MediaPipe (Apache 2.0), whisper.cpp (MIT), GSAP and FFmpeg. Details in [NOTICE.md](NOTICE.md).

Copy technique, not content. Effect Cloner rebuilds how an effect moves, never anyone's footage, logo or face. Downloaded reels stay on your Mac for study only.
