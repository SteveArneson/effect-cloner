#!/usr/bin/env python3
"""Make (or repair) the user's Effect Cloner workspace, and write brand files. Standard library only.

  setup.py workspace [FOLDER]        make the workspace (default ~/Movies/Effect Cloner), copy the starter pack in,
                                     remember it for next time. Safe to run again: never overwrites the user's effects.
  setup.py where                     print the saved workspace (or nothing)
  setup.py brand --name "Acme" [--primary #hex] [--secondary #hex] [--accent #hex] [--surface #hex]
                 [--text #hex] [--text-inverse #hex] [--heading FONT] [--body FONT] [--logo FILE]
                                     write <workspace>/brands/<name>.brand.json
  setup.py key-status                say whether an Apify key is saved (never prints the key)

Workspace layout:
  effect-library/   your effects (starter pack copied in) + gallery.html
  brands/           brand files
  clone-sessions/   study work for each reel you clone (big, local only)
  apply-runs/       your finished videos
  Add Apify key.command   double-click to save your own Apify key (optional)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

PLUGIN = C.SKILL_DIR.parent
STARTER = PLUGIN / "starter-pack"
PLATE = C.TEMPLATES / "preview-plate.mp4"
DEFAULT_WS = Path.home() / "Movies" / "Effect Cloner"
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")

KEY_SCRIPT = r'''#!/bin/bash
# Saves your own Apify key for Effect Cloner. Optional: without a key, reels download another way or you drop in an .mp4.
# The key is saved only on this Mac, in ~/.effect-cloner/config.json (readable by you only). It never goes in chat.
clear
echo "Effect Cloner: add your Apify key"
echo
echo "1. Sign in at https://console.apify.com  (free plan is fine)"
echo "2. Click Settings, then API & Integrations, then copy your Personal API token"
echo
read -r -s -p "Paste the key here (it stays hidden), then press Return. Leave empty to remove a saved key: " KEY
echo
mkdir -p "$HOME/.effect-cloner"
PY="$HOME/.effect-cloner/venv/bin/python"; [ -x "$PY" ] || PY=/usr/bin/python3
CFG="$HOME/.effect-cloner/config.json" KEY="$KEY" "$PY" - <<'PY'
import json, os
p = os.environ["CFG"]
try:
    cfg = json.load(open(p))
except Exception:
    cfg = {}
k = os.environ.get("KEY", "").strip()
if k:
    cfg["apify_token"] = k
else:
    cfg.pop("apify_token", None)
json.dump(cfg, open(p, "w"), indent=1)
os.chmod(p, 0o600)
print("Saved. You can close this window." if k else "No key saved. You can close this window.")
PY
'''


def make_workspace(folder: Path) -> None:
    folder = folder.expanduser().resolve()
    lib = folder / "effect-library"
    for d in (lib, folder / "brands", folder / "clone-sessions", folder / "apply-runs"):
        d.mkdir(parents=True, exist_ok=True)
    added, kept = [], []
    for fx in sorted(STARTER.glob("*/effect.json")):
        dest = lib / fx.parent.name
        if dest.exists():
            kept.append(fx.parent.name)
            continue
        shutil.copytree(fx.parent, dest)
        added.append(fx.parent.name)
    plate_dir = lib / "_plate"
    plate_dir.mkdir(exist_ok=True)
    if PLATE.exists() and not (plate_dir / PLATE.name).exists():
        shutil.copy2(PLATE, plate_dir / PLATE.name)
    cfg_path = lib / "library.json"
    if not cfg_path.exists():
        cfg = {"name": "My effect library",
               "preview": {"plate": f"_plate/{PLATE.name}", "start": 0.0, "width": 540, "height": 960}}
        cfg_path.write_text(json.dumps(cfg, indent=1))
    example = folder / "brands" / "example.brand.json"
    if not example.exists() and not any((folder / "brands").glob("*.json")):
        shutil.copy2(C.TEMPLATES / "brand.example.json", example)
    key = folder / "Add Apify key.command"
    key.write_text(KEY_SCRIPT)
    key.chmod(key.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    C.save_config(workspace=str(folder))
    # gallery
    C.run([sys.executable, str(C.SCRIPTS / "gallery.py"), "--lib", str(lib)], check=False)
    print(f"workspace: {folder}")
    print(f"starter effects added: {', '.join(added) or 'none (already there)'}")
    if kept:
        print(f"already in your library (left alone): {', '.join(kept)}")
    print(f"brand files: {', '.join(p.name for p in sorted((folder / 'brands').glob('*.json'))) or 'none'}")
    print("apify key: " + ("saved" if C.config().get("apify_token") or os.environ.get("APIFY_TOKEN") else "not added (optional)"))


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "my-brand"


def make_brand(a) -> None:
    ws = C.workspace()
    if not ws:
        sys.exit("[setup] no workspace yet. Run: setup.py workspace")
    colors = {}
    for k in ("primary", "secondary", "accent", "surface", "text", "text_inverse", "muted"):
        v = getattr(a, k)
        if v:
            v = v if v.startswith("#") else "#" + v
            if not HEX.match(v):
                sys.exit(f"[setup] {k} color '{v}' isn't a 6-digit hex color like #1f2a44")
            colors[k.replace("_", "-")] = v.lower()
    # Fill text colors the user didn't give, so text stays readable on their colors.
    def dark(h: str) -> bool:
        r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b < 140
    if "text" not in colors:
        colors["text"] = colors["primary"] if "primary" in colors and dark(colors["primary"]) else "#111111"
    if "text-inverse" not in colors:
        colors["text-inverse"] = colors["surface"] if "surface" in colors and not dark(colors["surface"]) else "#ffffff"
    brand = {"name": a.name, "colors": colors, "fonts": {}, "font_files": [], "logo": None}
    if a.heading:
        brand["fonts"]["heading"] = a.heading
    if a.body:
        brand["fonts"]["body"] = a.body
    if a.logo:
        src = Path(a.logo).expanduser()
        if not src.is_file():
            sys.exit(f"[setup] logo not found: {src}")
        (ws / "brands" / "logos").mkdir(parents=True, exist_ok=True)
        dst = ws / "brands" / "logos" / f"{slug(a.name)}{src.suffix.lower()}"
        shutil.copy2(src, dst)
        brand["logo"] = f"logos/{dst.name}"
    out = ws / "brands" / f"{slug(a.name)}.brand.json"
    out.write_text(json.dumps(brand, indent=1))
    print(f"brand file: {out}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("workspace")
    p.add_argument("folder", nargs="?")
    sub.add_parser("where")
    sub.add_parser("key-status")
    p = sub.add_parser("brand")
    p.add_argument("--name", required=True)
    for k in ("primary", "secondary", "accent", "surface", "text", "muted"):
        p.add_argument(f"--{k}")
    p.add_argument("--text-inverse", dest="text_inverse")
    p.add_argument("--heading")
    p.add_argument("--body")
    p.add_argument("--logo")
    a = ap.parse_args()
    if a.cmd == "workspace":
        make_workspace(Path(a.folder) if a.folder else Path(C.config().get("workspace") or DEFAULT_WS))
    elif a.cmd == "where":
        ws = C.workspace()
        print(ws or "")
    elif a.cmd == "key-status":
        print("saved" if C.config().get("apify_token") or os.environ.get("APIFY_TOKEN") else "not added")
    elif a.cmd == "brand":
        make_brand(a)


if __name__ == "__main__":
    main()
