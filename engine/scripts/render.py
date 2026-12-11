#!/usr/bin/env python3
"""Build a HyperFrames project from a placement file and render it.

    render.py <job.json>            build + render
    render.py <job.json> --build    build only (prints the project folder)

job.json
{
  "out": "path/out.mp4",                      required
  "width": 1080, "height": 1920, "fps": 30,   frame size (default 1080x1920 @30)
  "plate": {"src": "clip.mp4", "start": 0, "duration": 8, "audio": true}   the footage under the effects
        or {"color": "#808080", "duration": 3}                             a flat plate
  "brand": "brand.json" | null,               fills the effects' brand slots (none = the original look)
  "effects": [{"effect": "path/to/effect-folder", "at": 1.2, "params": {...}, "duration": null}],
  "quality": "draft" | "standard" | "high"    (default standard)
}

Paths in job.json are relative to the job file. Effects are HTML fragments (effect folder: fragment.html +
effect.json + assets/), filled in with placeholders:
  {{UID}} {{AT}} {{DUR}} {{SRC}} {{SRC_AT}} {{W}} {{H}} {{FPS}} {{ASSET}} {{TRACK0}}..{{TRACK9}}
  {{PARAMS_JSON}} and {{P.name}} for each param.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

HF_VERSION = "0.10.33"
GSAP_URL = "https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"
BRAND_KEYS = {
    "colors": {"primary": "--brand-primary", "secondary": "--brand-secondary", "accent": "--brand-accent",
               "surface": "--brand-surface", "text": "--brand-text", "text_inverse": "--brand-text-inverse",
               "muted": "--brand-muted", "alert": "--brand-alert"},
    "fonts": {"heading": "--brand-font-heading", "display": "--brand-font-display", "serif": "--brand-font-serif",
              "body": "--brand-font-body", "mono": "--brand-font-mono"},
}


def brand_css(brand: dict, base: Path, assets: Path) -> str:
    """CSS variables for brand slots, plus @font-face rules for any font files the brand ships."""
    out, faces = [], []
    for group, keys in BRAND_KEYS.items():
        for k, var in keys.items():
            g = brand.get(group) or {}
            v = g.get(k) or g.get(k.replace("_", "-"))
            if v:
                out.append(f"{var}: {v if group == 'colors' else repr(v).replace(chr(39), chr(34))};")
    if brand.get("logo"):
        src = (base / brand["logo"]).resolve()
        if src.exists():
            (assets / "brand").mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, assets / "brand" / src.name)
            out.append(f'--brand-logo: url("assets/brand/{src.name}");')
    for ff in brand.get("font_files", []):
        src = (base / ff["src"]).resolve()
        (assets / "brand").mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, assets / "brand" / src.name)
        faces.append(f"@font-face {{ font-family: '{ff['family']}'; src: url('assets/brand/{src.name}'); "
                     f"font-weight: {ff.get('weight', 400)}; font-style: {ff.get('style', 'normal')}; }}")
    return "\n".join(faces) + "\n#root { " + " ".join(out) + " }"


def fill(fragment: str, values: dict) -> str:
    for _ in range(2):  # twice: a param default may itself hold {{ASSET}}
        for k, v in values.items():
            fragment = fragment.replace("{{" + k + "}}", str(v))
    return fragment


def safe_eval(expr: str, names: dict) -> float:
    """Arithmetic only (numbers, param names, + - * / parentheses, min, max). Effect files may come from other people."""
    import ast
    tree = ast.parse(expr, mode="eval")

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return float(n.value)
        if isinstance(n, ast.Name) and n.id in names and isinstance(names[n.id], (int, float)):
            return float(names[n.id])
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            a, b = ev(n.left), ev(n.right)
            return {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b, ast.Div: a / b if b else 0.0}[type(n.op)]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -ev(n.operand)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("min", "max"):
            return {"min": min, "max": max}[n.func.id](ev(a) for a in n.args)
        raise ValueError(f"not allowed in duration_from_params: {ast.dump(n)}")
    return ev(tree)


def effect_duration(meta: dict, params: dict, place: dict) -> float:
    if place.get("duration"):
        return float(place["duration"])
    if isinstance(params.get("duration"), (int, float)):
        return float(params["duration"])
    if meta.get("duration_from_params"):
        return safe_eval(meta["duration_from_params"], params)
    return float(meta["duration_s"])


TEST_PLATES = {
    # top half dark (lines and light shapes measure cleanly), bottom half light (dark tags and panels measure cleanly)
    "split": "color=c=0x2e3a30:s={W}x{h2}:r={fps}[a];color=c=0xd9d3c1:s={W}x{h2}:r={fps}[b];[a][b]vstack",
    "gray": "color=c=0x3c3c3c:s={W}x{H}:r={fps}",
    "light": "color=c=0xd9d3c1:s={W}x{H}:r={fps}",
    "dark": "color=c=0x16181a:s={W}x{H}:r={fps}",
}


def make_plate(plate: dict, W: int, H: int, fps: int, assets: Path) -> Path:
    """A test plate as a real video: {"test": "split"|"gray"|"light"|"dark"} or {"still": "frame.jpg"}."""
    dur = float(plate["duration"])
    out = assets.parent / "_plate.mp4"
    ff = C.tool("ffmpeg")
    if "still" in plate:
        C.run([ff, "-v", "error", "-y", "-loop", "1", "-framerate", str(fps), "-i", str(plate["still_path"]),
               "-t", f"{dur}", "-vf", f"scale={W}:{H}:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "10",
               "-g", "1", str(out)])
    else:
        graph = TEST_PLATES[plate["test"]].format(W=W, H=H, h2=H // 2, fps=fps)
        C.run([ff, "-v", "error", "-y", "-filter_complex", graph + ",format=yuv420p", "-t", f"{dur}",
               "-c:v", "libx264", "-crf", "10", "-g", "1", str(out)])
    return out


MEDIA_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".mp4", ".mov", ".webm", ".m4v", ".mp3", ".wav", ".m4a"}


def bring_media(params: dict, base: Path, assets: Path, tag: str) -> dict:
    """HyperFrames only loads files inside the project. Any param value that names a local media file
    (relative to the job file, the current folder, or absolute) is copied into assets/_media/ and rewritten."""
    out_dir = assets / "_media"
    n = [0]

    def fix(v):
        if isinstance(v, list):
            return [fix(x) for x in v]
        if not isinstance(v, str) or "://" in v or v.startswith(("assets/", "{{")) or Path(v).suffix.lower() not in MEDIA_EXT:
            return v
        for cand in (Path(v), base / v, Path.cwd() / v):
            if cand.is_file():
                out_dir.mkdir(exist_ok=True)
                n[0] += 1
                dst = out_dir / f"{tag}-{n[0]}{cand.suffix.lower()}"
                try:
                    os.link(cand.resolve(), dst)
                except OSError:
                    shutil.copy2(cand.resolve(), dst)
                return f"assets/_media/{dst.name}"
        return v
    return {k: fix(v) for k, v in params.items()}


def make_matte(src: Path, start: float, dur: float, W: int, fps: int, cache: Path, assets: Path) -> str:
    """Person-only see-through video for the plate's span (cached). Returns its path inside the project."""
    import hashlib
    st = src.stat()
    key = hashlib.sha1(f"{src.resolve()}|{st.st_size}|{st.st_mtime_ns}|{start:.4f}|{dur:.4f}|{W}|{fps}".encode()).hexdigest()[:16]
    cache.mkdir(parents=True, exist_ok=True)
    cached = cache / f"person-{key}.webm"
    if not cached.exists():
        C.run([C.venv_python(), str(C.SCRIPTS / "matte.py"), str(src), str(cached),
               "--start", f"{start}", "--duration", f"{dur}", "--width", str(W), "--fps", str(fps)])
    dst = assets / "person.webm"
    try:
        os.link(cached, dst)
    except OSError:
        shutil.copy2(cached, dst)
    return "assets/person.webm"


def load_effect(folder: Path) -> tuple[dict, str]:
    meta = json.loads((folder / "effect.json").read_text())
    frag = (folder / "fragment.html").read_text()
    return meta, frag


def build(job_path: Path) -> tuple[Path, dict]:
    job = json.loads(job_path.read_text())
    base = job_path.parent
    out = (base / job["out"]).resolve()
    proj = out.parent / (out.stem + ".hf")
    if proj.exists():
        shutil.rmtree(proj)
    assets = proj / "assets"
    assets.mkdir(parents=True)
    W, H, fps = job.get("width", 1080), job.get("height", 1920), job.get("fps", 30)
    plate = dict(job["plate"])
    if "still" in plate:
        plate["still_path"] = str((base / plate["still"]).resolve())
    dur = float(plate["duration"])
    head, body = [], []

    # plate
    if "test" in plate or "still" in plate:
        plate = dict(plate, src=str(make_plate(plate, W, H, fps, assets)), start=0, audio=False)
    if "src" in plate:
        src = (base / plate["src"]).resolve()
        dst = assets / ("plate" + src.suffix.lower())
        try:
            os.link(src, dst)
        except OSError:
            shutil.copy2(src, dst)
        p_start = float(plate.get("start", 0))
        body.append(f'<video id="plate" src="assets/{dst.name}" data-start="0" data-media-start="{p_start}" '
                    f'data-duration="{dur}" data-track-index="0" muted playsinline></video>')
        if plate.get("audio", True):
            body.append(f'<audio id="plate-audio" src="assets/{dst.name}" data-start="0" data-media-start="{p_start}" '
                        f'data-duration="{dur}" data-track-index="1"></audio>')
        plate_src = f"assets/{dst.name}"
    else:
        body.append(f'<div id="plate" class="clip" data-start="0" data-duration="{dur}" data-track-index="0" '
                    f'style="position:absolute;inset:0;background:{plate.get("color", "#808080")}"></div>')
        plate_src, p_start = "", 0.0

    # brand
    bcss = ""
    if job.get("brand"):
        bp = (base / job["brand"]).resolve()
        bcss = brand_css(json.loads(bp.read_text()), bp.parent, assets)

    # person cutout, made once per render if any effect needs it
    matte_src = ""
    wants_matte = any("matte" in (load_effect((base / p["effect"]).resolve())[0].get("needs") or [])
                      for p in job.get("effects", []))
    if wants_matte:
        if not plate_src:
            raise SystemExit("an effect needs a person cutout (matte), so the plate must be a real video")
        matte_src = make_matte(Path(proj / plate_src).resolve(), p_start, dur, W, fps, out.parent / ".matte-cache", assets)

    scripts = []
    for i, place in enumerate(job.get("effects", [])):
        folder = (base / place["effect"]).resolve()
        meta, frag = load_effect(folder)
        eid = meta["id"]
        uid = f"fx{i + 1}"
        params = {k: v.get("default") for k, v in (meta.get("params") or {}).items()}
        params.update(place.get("params") or {})
        params = bring_media(params, base, assets, f"m{i + 1}")
        at = float(place["at"])
        edur = effect_duration(meta, params, place)
        if "video" in (meta.get("needs") or []) and not plate_src:
            raise SystemExit(f"{eid} changes the video itself, so it needs a video plate, not a flat color")
        if (folder / "assets").exists():
            shutil.copytree(folder / "assets", assets / eid, dirs_exist_ok=True)
        vals = {"UID": uid, "AT": f"{at:.6f}", "DUR": f"{edur:.6f}", "SRC": plate_src,
                "SRC_AT": f"{p_start + at:.6f}", "W": W, "H": H, "FPS": fps, "ASSET": f"assets/{eid}",
                "PARAMS_JSON": json.dumps(params), "MATTE": matte_src, "MATTE_AT": f"{at:.6f}"}
        for t in range(10):
            vals[f"TRACK{t}"] = 10 + i * 10 + t
        for k, v in params.items():
            vals[f"P.{k}"] = html.escape(str(v)) if isinstance(v, str) else (json.dumps(v) if isinstance(v, (dict, list, bool)) else v)
        filled = fill(frag, vals)
        if "{{" in filled:
            left = sorted(set(x.split("}}")[0] for x in filled.split("{{")[1:]))
            raise SystemExit(f"{eid}: unfilled placeholders {left}")
        # scripts go after all markup so every element exists
        parts = filled.split("<script>")
        body.append(parts[0])
        for s in parts[1:]:
            code, rest = s.split("</script>", 1)
            scripts.append(code)
            if rest.strip():
                body.append(rest)

    runtime = (C.TEMPLATES / "fx-runtime.js").read_text()
    doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<script src="{GSAP_URL}"></script>
<style>
html, body {{ margin: 0; background: #000; }}
#root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; }}
#root > video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
{bcss}
</style></head>
<body>
<div id="root" data-composition-id="main" data-width="{W}" data-height="{H}" data-duration="{dur}" data-fps="{fps}">
{chr(10).join(body)}
</div>
<script>{runtime}</script>
{"".join(f"<script>{s}</script>" + chr(10) for s in scripts)}<script>FX.done();</script>
</body></html>
"""
    (proj / "index.html").write_text(doc)
    return proj, job


def render(proj: Path, job: dict, out: Path) -> None:
    env = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1", HYPERFRAMES_SKIP_SKILLS="1")
    npx = C.tool("npx")
    q = job.get("quality", "standard")
    r = C.run([npx, "-y", f"hyperframes@{HF_VERSION}", "render", "--quality", q, "--output", str(out)], cwd=str(proj),
              env=env, check=False)
    if r.returncode != 0 or not out.exists():
        sys.stderr.write((r.stdout or "") + (r.stderr or ""))
        raise SystemExit(f"render failed: {proj}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("--build", action="store_true", help="build the project only")
    a = ap.parse_args()
    jp = Path(a.job).resolve()
    proj, job = build(jp)
    if a.build:
        print(proj)
        return
    out = (jp.parent / job["out"]).resolve()
    render(proj, job, out)
    print(f"[render] {out}")


if __name__ == "__main__":
    main()
