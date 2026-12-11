#!/usr/bin/env python3
"""The effect library: add, list, search, validate, preview.

  library.py add <effect-folder> [--match study/match.json] [--no-preview]
  library.py list
  library.py search <words...>
  library.py validate [<id> ...]
  library.py preview <id> [--plate clip.mp4 --start 2.0]
  library.py status <id> draft|verified

Library folder: --lib, else $EFFECT_LIBRARY, else ./effect-library, else the workspace /effects-setup made.
"""
import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

REQUIRED = ["id", "name", "what", "version", "status", "recipe", "tags", "fps", "duration_s", "needs",
            "params", "brand_slots", "source"]
SPEC_REQUIRED = ["frames", "trigger", "sound", "keyframes", "layers", "geometry", "colors", "font", "brand_slots"]
PLACEHOLDERS = {"UID", "AT", "DUR", "SRC", "SRC_AT", "W", "H", "FPS", "ASSET", "PARAMS_JSON", "MATTE", "MATTE_AT"} | {f"TRACK{i}" for i in range(10)}
ABS_PATH = re.compile(r"(/Users/|/home/|[A-Za-z]:\\\\|file://)")
FRAME_REF = re.compile(r"\bf\d{1,6}\b")


def lib_dir(arg: str | None) -> Path:
    ws = C.workspace()
    for cand in (arg, os.environ.get("EFFECT_LIBRARY"), "effect-library", str(ws / "effect-library") if ws else None):
        if cand and Path(cand).is_dir():
            return Path(cand).resolve()
    sys.exit("[library] no effect library found. Run /effects-setup first, or pass --lib <folder>")


def effects(lib: Path) -> list[Path]:
    return sorted(p.parent for p in lib.glob("*/effect.json"))


def load(folder: Path) -> dict:
    return json.loads((folder / "effect.json").read_text())


# ---------- validate ----------
def refs_ok(node, path="", covered=False) -> list[str]:
    """Every object that states something must carry non-empty frame refs (its own or a parent's)."""
    errs = []
    if isinstance(node, dict):
        leafy = any(not isinstance(v, (dict, list)) for k, v in node.items() if k != "refs")
        if leafy and "refs" not in node and not covered and path.count(".") >= 1:
            errs.append(f"spec.json {path}: claim has no frame refs")
        if "refs" in node and not node["refs"]:
            errs.append(f"spec.json {path}: refs is empty")
        here = covered or bool(node.get("refs"))
        for k, v in node.items():
            if k != "refs":
                errs += refs_ok(v, f"{path}.{k}" if path else k, here)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            errs += refs_ok(v, f"{path}[{i}]", covered)
    return errs


def validate(folder: Path) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    if not (folder / "effect.json").exists():
        return [f"{folder.name}: no effect.json"], []
    try:
        m = load(folder)
    except json.JSONDecodeError as e:
        return [f"effect.json does not parse: {e}"], []
    for k in REQUIRED:
        if k not in m or m[k] in (None, "", []) and k not in ("needs", "brand_slots"):
            errs.append(f"effect.json: missing {k}")
    if m.get("id") != folder.name:
        errs.append(f"effect.json id '{m.get('id')}' does not match folder '{folder.name}'")
    for name, p in (m.get("params") or {}).items():
        if "default" not in p:
            errs.append(f"param {name}: no default")
    if m.get("status") not in ("draft", "verified"):
        errs.append("status must be draft or verified")
    if not (m.get("source") or {}).get("credit_only"):
        warns.append("source.credit_only is not true")
    frag = folder / "fragment.html"
    if not frag.exists():
        errs.append("no fragment.html")
    else:
        t = frag.read_text()
        if "FX.effect('{{UID}}'" not in t:
            errs.append("fragment.html does not call FX.effect('{{UID}}', ...)")
        for ph in set(re.findall(r"\{\{([A-Z0-9_.a-z]+)\}\}", t)):
            if ph not in PLACEHOLDERS and not (ph.startswith("P.") and ph[2:] in (m.get("params") or {})):
                errs.append(f"fragment.html: unknown placeholder {{{{{ph}}}}}")
        for bad in ("Math.random", "Date.now", "setTimeout", "setInterval", ".play()"):
            if bad in t:
                errs.append(f"fragment.html uses {bad} (renders must be deterministic)")
    for p in folder.rglob("*"):
        if p.is_file() and p.suffix in (".html", ".json", ".md", ".js", ".css") and ABS_PATH.search(p.read_text(errors="ignore")):
            errs.append(f"{p.relative_to(folder)}: contains an absolute path")
        if p.is_file() and re.fullmatch(r"f\d{5}\.(jpg|png)", p.name):
            errs.append(f"{p.relative_to(folder)}: looks like a source frame. Frames never go in the library")
    # spec
    if not (folder / "spec.md").exists():
        errs.append("no spec.md")
    elif len(FRAME_REF.findall((folder / "spec.md").read_text())) < 5:
        errs.append("spec.md cites fewer than 5 frames")
    if not (folder / "spec.json").exists():
        errs.append("no spec.json")
    else:
        s = json.loads((folder / "spec.json").read_text())
        for k in SPEC_REQUIRED:
            if k not in s or s[k] in (None, "", [], {}):
                errs.append(f"spec.json: missing {k}")
        errs += refs_ok({k: v for k, v in s.items() if k not in ("effect", "fps")})
    # match
    if not (folder / "match.json").exists():
        (errs if m.get("status") == "verified" else warns).append("no match.json")
    else:
        mt = json.loads((folder / "match.json").read_text())
        if m.get("status") == "verified" and not mt.get("pass"):
            errs.append("status is verified but match.json did not pass")
    if not (folder / "preview.mp4").exists():
        warns.append("no preview.mp4")
    return errs, warns


# ---------- preview ----------
def preview(lib: Path, folder: Path, plate: str | None = None, start: float | None = None) -> Path:
    cfg = json.loads((lib / "library.json").read_text()) if (lib / "library.json").exists() else {}
    pv = cfg.get("preview", {})
    m = load(folder)
    plate_src = Path(plate).resolve() if plate else (lib / pv["plate"]).resolve() if pv.get("plate") else None
    if plate_src and not plate_src.exists():
        print(f"[library] preview clip not found ({plate_src.name}), using a plain test background")
        plate_src = None
    start = float(start if start is not None else pv.get("start", 0))
    pad = 0.4
    dur = float(m["duration_s"]) + 2 * pad
    work = lib / ".cache" / m["id"]
    work.mkdir(parents=True, exist_ok=True)
    if plate_src:
        plate_spec = {"src": os.path.relpath(plate_src, work), "start": start, "duration": dur, "audio": False}
    else:
        plate_spec = {"test": "split", "duration": dur}
    job = {"out": "preview-full.mp4", "width": pv.get("width", 540), "height": pv.get("height", 960),
           "fps": m.get("fps", 30), "plate": plate_spec, "quality": "draft",
           "effects": [{"effect": os.path.relpath(folder, work), "at": pad}]}
    (work / "job.json").write_text(json.dumps(job, indent=1))
    C.run([sys.executable, str(C.SCRIPTS / "render.py"), str(work / "job.json")])
    full = work / "preview-full.mp4"
    out = folder / "preview.mp4"
    C.run([C.tool("ffmpeg"), "-v", "error", "-y", "-i", str(full), "-an", "-vf", "scale=360:-2:flags=lanczos,format=yuv420p",
           "-c:v", "libx264", "-crf", "28", "-preset", "slow", "-movflags", "+faststart", str(out)])
    C.run([C.tool("ffmpeg"), "-v", "error", "-y", "-ss", f"{pad + float(m['duration_s']) * 0.45:.3f}", "-i", str(full),
           "-frames:v", "1", "-vf", "scale=360:-2", "-q:v", "4", str(folder / "poster.jpg")])
    return out


# ---------- near duplicates ----------
def similarity(a: dict, b: dict) -> float:
    ta, tb = set(a.get("tags", [])), set(b.get("tags", []))
    tag = len(ta & tb) / max(1, len(ta | tb))
    wa = set(re.findall(r"[a-z]+", (a["name"] + " " + a.get("what", "")).lower()))
    wb = set(re.findall(r"[a-z]+", (b["name"] + " " + b.get("what", "")).lower()))
    words = len(wa & wb) / max(1, len(wa | wb))
    return round(0.6 * tag + 0.4 * words + (0.2 if a.get("recipe") == b.get("recipe") else 0), 3)


# ---------- commands ----------
def cmd_add(lib: Path, a):
    src = Path(a.folder).resolve()
    m = load(src)
    dest = lib / m["id"]
    if src != dest:
        if dest.exists():
            sys.exit(f"[library] {m['id']} already exists. Bump its version or pick a new id")
        shutil.copytree(src, dest)
    if a.match:
        mt = json.loads(Path(a.match).read_text())
        keep = {k: mt[k] for k in ("effect", "pass", "round", "orig_frames", "timing", "summary") if k in mt}
        keep["metrics"] = [{k: x[k] for k in ("name", "unit", "tol", "method", "pass", "worst", "mean", "frames", "note") if k in x}
                           for x in mt["metrics"]]
        (dest / "match.json").write_text(json.dumps(keep, indent=1))
        m = load(dest)
        m["match"] = {"pass": mt["pass"], "passed": mt["summary"]["passed"], "metrics": mt["summary"]["metrics"],
                      "failed": mt["summary"]["failed"]}
        (dest / "effect.json").write_text(json.dumps(m, indent=1))
    others = [load(p) for p in effects(lib) if p.name != m["id"]]
    close = sorted(((similarity(m, o), o["id"]) for o in others), reverse=True)[:3]
    close = [c for c in close if c[0] >= 0.55]
    if close:
        print(f"[library] looks close to: {', '.join(f'{i} ({s})' for s, i in close)}. "
              f"If it's the same effect, list it under that effect's 'variants' instead.")
    if not a.no_preview:
        print("[library] preview:", preview(lib, dest))
    errs, warns = validate(dest)
    for w in warns:
        print("  warn:", w)
    for e in errs:
        print("  ERROR:", e)
    print(f"[library] {m['id']}: {'OK' if not errs else 'has errors'}")
    return 1 if errs else 0


def cmd_validate(lib: Path, a):
    folders = [lib / i for i in a.ids] if a.ids else effects(lib)
    bad = 0
    for f in folders:
        errs, warns = validate(f)
        print(f"{'ok  ' if not errs else 'FAIL'} {f.name}" + (f"  ({len(warns)} warnings)" if warns else ""))
        for e in errs:
            print("     ", e)
        if a.verbose:
            for w in warns:
                print("      warn:", w)
        bad += bool(errs)
    print(f"{len(folders)} effects, {bad} with errors")
    return 1 if bad else 0


def cmd_list(lib: Path, a, words=None):
    rows = []
    for f in effects(lib):
        m = load(f)
        hay = " ".join([m["id"], m["name"], m.get("what", ""), " ".join(m.get("tags", [])), m.get("recipe", "")]).lower()
        if words and not all(w.lower() in hay for w in words):
            continue
        mt = m.get("match") or {}
        rows.append(f"{m['id']:<22} {m['status']:<9} {m.get('recipe',''):<10} {m['duration_s']:>5.2f}s  "
                    f"{('pass ' + str(mt.get('passed')) + '/' + str(mt.get('metrics'))) if mt else 'unchecked':<11} {m['name']}")
    print("\n".join(rows) or "(none)")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lib")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add"); p.add_argument("folder"); p.add_argument("--match"); p.add_argument("--no-preview", action="store_true")
    sub.add_parser("list")
    p = sub.add_parser("search"); p.add_argument("words", nargs="+")
    p = sub.add_parser("validate"); p.add_argument("ids", nargs="*"); p.add_argument("-v", "--verbose", action="store_true")
    p = sub.add_parser("preview"); p.add_argument("id"); p.add_argument("--plate"); p.add_argument("--start", type=float)
    p = sub.add_parser("status"); p.add_argument("id"); p.add_argument("value", choices=["draft", "verified"])
    a = ap.parse_args()
    lib = lib_dir(a.lib)
    if a.cmd == "add":
        return cmd_add(lib, a)
    if a.cmd == "list":
        return cmd_list(lib, a)
    if a.cmd == "search":
        return cmd_list(lib, a, a.words)
    if a.cmd == "validate":
        return cmd_validate(lib, a)
    if a.cmd == "preview":
        print(preview(lib, lib / a.id, a.plate, a.start))
        return 0
    if a.cmd == "status":
        f = lib / a.id
        m = load(f)
        if a.value == "verified":
            errs, _ = validate(f)
            mt = json.loads((f / "match.json").read_text()) if (f / "match.json").exists() else {}
            if errs or not mt.get("pass"):
                sys.exit(f"[library] can't verify {a.id}: " + "; ".join(errs or ["match.json did not pass"]))
        m["status"] = a.value
        (f / "effect.json").write_text(json.dumps(m, indent=1))
        print(f"{a.id}: {a.value}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
