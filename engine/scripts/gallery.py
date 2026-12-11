#!/usr/bin/env python3
"""Build <library>/gallery.html: one card per effect with a looping preview, search, tag chips,
duration filter, draft/verified badge and a copy-the-apply-command button. Opens straight from the file.

  gallery.py [--lib effect-library]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402
import library as L  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lib")
    a = ap.parse_args()
    lib = L.lib_dir(a.lib)
    cfg = json.loads((lib / "library.json").read_text()) if (lib / "library.json").exists() else {}
    items = []
    for f in L.effects(lib):
        m = L.load(f)
        items.append({
            "id": m["id"], "name": m["name"], "what": m.get("what", ""), "status": m["status"], "note": m.get("draft_note", "") if m["status"] == "draft" else "",
            "recipe": m.get("recipe", ""), "tags": m.get("tags", []), "dur": m["duration_s"],
            "needs": m.get("needs", []), "match": m.get("match"),
            "params": {k: v.get("default") for k, v in (m.get("params") or {}).items() if v.get("type") != "json"},
            "slots": [s["var"] for s in m.get("brand_slots", [])],
            "credit": (m.get("source") or {}).get("creator", ""), "url": (m.get("source") or {}).get("url", ""),
            "preview": f"{m['id']}/preview.mp4" if (f / "preview.mp4").exists() else None,
            "poster": f"{m['id']}/poster.jpg" if (f / "poster.jpg").exists() else None,
            "trigger": (m.get("trigger") or {}).get("kind", ""),
        })
    page = (C.TEMPLATES / "gallery.html").read_text()
    page = page.replace("{{TITLE}}", cfg.get("name", "Effect library")).replace("/*__DATA__*/[]", json.dumps(items))
    out = lib / "gallery.html"
    out.write_text(page)
    print(f"{out}  ({len(items)} effects)")


if __name__ == "__main__":
    main()
