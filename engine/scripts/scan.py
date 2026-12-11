#!/usr/bin/env python3
"""Find effects in a reel at three zoom levels. Run with the skill's venv python.

    scan.py signals <session>                       Level 1: every frame, numbers only -> scan/signals.json, scan/activity.png
    scan.py sheets  <session> [--every 0.25]        Level 2: labelled contact sheets for your eyes -> scan/sheets/*.jpg
    scan.py tiles   <session> --from F --to F       Level 3: every frame in a window, with a coordinate grid -> scan/tiles/*.jpg
    scan.py clips   <session>                       per-candidate window clips + frame strips from candidates.json
    scan.py page    <session>                       candidates.html (the pick page) from candidates.json + signals

Frame index everywhere is 0-based: frame f is shown at t = f / fps. Tiles print 'f212 · 7.07s'.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

GRID = 8


def font(size: int):
    for p in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc",
              "/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def session_info(ses: Path) -> dict:
    src = C.read_json(ses / "source.json")
    w = src["work"]
    return {"fps": w["fps"], "n": w.get("frames_dumped") or w["frames"], "w": w["width"], "h": w["height"],
            "video": w["path"]}


def frame_path(ses: Path, f: int) -> Path:
    return ses / "frames" / f"f{f:05d}.jpg"


def load(ses: Path, f: int, scale: float = 1.0) -> np.ndarray:
    img = cv2.imread(str(frame_path(ses, f)))
    if img is None:
        raise FileNotFoundError(frame_path(ses, f))
    if scale != 1.0:
        img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return img


# ---------------------------------------------------------------- Level 1: signals

def audio_envelope(wav: str | None, fps: float, n: int) -> dict:
    if not wav or not Path(wav).exists():
        return {"rms_db": [], "hits": [], "per_frame_db": [None] * n}
    import wave
    with wave.open(wav) as wf:
        sr = wf.getframerate()
        x = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    hop = sr // 100  # 10 ms
    k = len(x) // hop
    fr = x[: k * hop].reshape(k, hop)
    rms = np.sqrt((fr ** 2).mean(1)) + 1e-9
    db = 20 * np.log10(rms)
    # onset strength: positive spectral flux on 10 ms frames (20 ms windows)
    win = np.hanning(hop * 2)
    spec = []
    for i in range(k - 1):
        seg = x[i * hop: i * hop + hop * 2]
        if len(seg) < hop * 2:
            break
        spec.append(np.abs(np.fft.rfft(seg * win)))
    spec = np.log1p(np.array(spec))
    flux = np.r_[0, np.maximum(spec[1:] - spec[:-1], 0).sum(1)]
    thr = np.median(flux) + 3 * np.median(np.abs(flux - np.median(flux))) * 1.4826
    hits = []
    for i in range(1, len(flux) - 1):
        if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]:
            t = i * 0.01
            if not hits or t - hits[-1]["t"] > 0.06:
                hits.append({"t": round(t, 2), "f": C.frame_of(t, fps), "strength": round(float(flux[i] / thr), 2)})
    per_frame = []
    for f in range(n):
        a, b = int(f / fps * 100), int((f + 1) / fps * 100)
        per_frame.append(round(float(db[a:max(b, a + 1)].max()), 1) if a < len(db) else None)
    return {"rms_db": [round(float(v), 1) for v in db], "hits": hits, "per_frame_db": per_frame}


def global_motion(prev_g: np.ndarray, cur_g: np.ndarray, orb) -> dict | None:
    k1, d1 = orb.detectAndCompute(prev_g, None)
    k2, d2 = orb.detectAndCompute(cur_g, None)
    if d1 is None or d2 is None or len(k1) < 12 or len(k2) < 12:
        return None
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    if len(m) < 12:
        return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m])
    p2 = np.float32([k2[x.trainIdx].pt for x in m])
    A, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    if A is None:
        return None
    s = math.hypot(A[0, 0], A[1, 0])
    r = math.degrees(math.atan2(A[1, 0], A[0, 0]))
    return {"scale": round(s, 4), "rot": round(r, 2), "dx": round(float(A[0, 2]), 1), "dy": round(float(A[1, 2]), 1),
            "inliers": int(inl.sum()) if inl is not None else 0}


def cmd_signals(ses: Path) -> None:
    info = session_info(ses)
    fps, n = info["fps"], info["n"]
    src = C.read_json(ses / "source.json")
    words = C.read_json(ses / "words.json") if (ses / "words.json").exists() else []
    orb = cv2.ORB_create(800)
    rows = []
    prev = prev_g = prev_small = None
    sc = 360 / info["w"]  # analyse at 360 px wide; boxes reported in frame fractions
    for f in range(n):
        img = load(ses, f, sc)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        H, W = g.shape
        luma = float(g.mean()) / 255
        sat = float(hsv[..., 1].mean()) / 255
        gl = [[round(float(g[r * H // GRID:(r + 1) * H // GRID, c * W // GRID:(c + 1) * W // GRID].mean()) / 255, 3)
               for c in range(GRID)] for r in range(GRID)]
        gs = [[round(float(hsv[r * H // GRID:(r + 1) * H // GRID, c * W // GRID:(c + 1) * W // GRID, 1].mean()) / 255, 3)
               for c in range(GRID)] for r in range(GRID)]
        row = {"f": f, "t": round(f / fps, 3), "luma": round(luma, 4), "sat": round(sat, 4), "grid_luma": gl, "grid_sat": gs,
               "diff": 0.0, "box": None, "held": False, "inv_corr": None, "motion": None}
        if prev is not None:
            d = cv2.absdiff(img, prev).max(axis=2)
            row["diff"] = round(float(d.mean()) / 255, 4)
            row["held"] = row["diff"] < 0.002
            mask = (d > 40).astype(np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            ys, xs = np.nonzero(mask)
            if len(xs) > 30:
                x0, x1 = np.percentile(xs, [2, 98])
                y0, y1 = np.percentile(ys, [2, 98])
                row["box"] = [round(x0 / W, 3), round(y0 / H, 3), round(x1 / W, 3), round(y1 / H, 3)]
                row["changed_frac"] = round(len(xs) / (W * H), 4)
            # inversion: does this frame look like the inverse of the last one?
            a = prev_small.astype(np.float32).ravel()
            b = cv2.resize(g, (48, 85)).astype(np.float32).ravel()
            if a.std() > 1 and b.std() > 1:
                row["inv_corr"] = round(float(np.corrcoef(a, b)[0, 1]), 3)
            row["motion"] = global_motion(prev_g, g, orb)
        prev, prev_g, prev_small = img, g, cv2.resize(g, (48, 85))
        rows.append(row)
        if f % 100 == 0:
            print(f"[signals] {f}/{n}", flush=True)

    # word per frame
    for w in words:
        for f in range(max(0, w["f0"]), min(n, w["f1"] + 1)):
            rows[f].setdefault("words", []).append(w["w"])
    audio = audio_envelope(src.get("audio16k"), fps, n)
    for f in range(n):
        rows[f]["audio_db"] = audio["per_frame_db"][f]

    # events: spikes that usually mark an effect boundary or a fast effect
    diffs = np.array([r["diff"] for r in rows])
    med = float(np.median(diffs[1:])) if n > 1 else 0
    mad = float(np.median(np.abs(diffs[1:] - med))) * 1.4826 + 1e-6
    events = []
    for r in rows[1:]:
        z = (r["diff"] - med) / mad
        kinds = []
        if z > 8:
            kinds.append("big-change")
        if r["inv_corr"] is not None and r["inv_corr"] < -0.5:
            kinds.append("inversion")
        p = rows[r["f"] - 1]
        if p["sat"] - r["sat"] > 0.08:
            kinds.append("desaturate")
        if r["sat"] - p["sat"] > 0.08:
            kinds.append("resaturate")
        m = r.get("motion")
        if m and m["inliers"] > 40 and abs(m["scale"] - 1) > 0.02:
            kinds.append("zoom")
        if m and m["inliers"] > 40 and abs(m["rot"]) > 1.5:
            kinds.append("rotate")
        if kinds:
            events.append({"f": r["f"], "t": r["t"], "kinds": kinds, "z": round(z, 1), "box": r["box"]})
    out = {"fps": fps, "frames": n, "width": info["w"], "height": info["h"], "diff_median": med, "rows": rows,
           "events": events, "audio_hits": audio["hits"], "words": words}
    (ses / "scan").mkdir(exist_ok=True)
    C.write_json(ses / "scan" / "signals.json", out)
    draw_activity(ses, out)
    print(f"[signals] {n} frames, {len(events)} spike events, {len(audio['hits'])} audio hits -> scan/signals.json")


def draw_activity(ses: Path, s: dict) -> None:
    n, fps = s["frames"], s["fps"]
    W, H = max(1200, n * 2), 260
    im = Image.new("RGB", (W, H), (18, 20, 24))
    d = ImageDraw.Draw(im)
    fx = lambda f: int(f / max(1, n - 1) * (W - 1))  # noqa: E731
    diffs = [r["diff"] for r in s["rows"]]
    mx = max(diffs) or 1
    for r in s["rows"]:
        x = fx(r["f"])
        d.line([(x, 120), (x, 120 - int(r["diff"] / mx * 100))], fill=(120, 200, 255))
        d.line([(x, 150), (x, 150 - int(r["sat"] * 30))], fill=(255, 170, 60))
    for h in s["audio_hits"]:
        x = fx(h["f"])
        d.line([(x, 160), (x, 180)], fill=(255, 80, 120))
    for e in s["events"]:
        x = fx(e["f"])
        d.ellipse([x - 2, 122, x + 2, 126], fill=(255, 255, 255))
    ft = font(12)
    for w in s["words"]:
        x = fx(w["f0"])
        d.text((x, 190), w["w"], fill=(200, 200, 200), font=ft)
    for sec in range(int(n / fps) + 1):
        x = fx(int(sec * fps))
        d.line([(x, 230), (x, 240)], fill=(150, 150, 150))
        d.text((x + 2, 242), f"{sec}s", fill=(150, 150, 150), font=ft)
    d.text((6, 4), "blue: frame change · orange: saturation · pink: audio hits · white dots: spike events", fill=(220, 220, 220), font=ft)
    im.save(ses / "scan" / "activity.png")


# ---------------------------------------------------------------- Level 2 / 3: sheets and tiles

def label_tile(img: Image.Image, f: int, fps: float, extra: str = "") -> Image.Image:
    d = ImageDraw.Draw(img)
    ft = font(max(14, img.width // 14))
    txt = f"f{f} · {f / fps:.2f}s" + (f"  {extra}" if extra else "")
    tw = d.textlength(txt, font=ft)
    d.rectangle([0, 0, tw + 10, ft.size + 8], fill=(0, 0, 0))
    d.text((5, 3), txt, fill=(255, 255, 0), font=ft)
    return img


def grid_overlay(img: Image.Image) -> Image.Image:
    d = ImageDraw.Draw(img, "RGBA")
    ft = font(max(10, img.width // 28))
    for i in range(1, 10):
        x = img.width * i // 10
        y = img.height * i // 10
        d.line([(x, 0), (x, img.height)], fill=(0, 255, 255, 90), width=1)
        d.line([(0, y), (img.width, y)], fill=(0, 255, 255, 90), width=1)
        d.text((x + 2, img.height - ft.size - 2), f".{i}", fill=(0, 255, 255, 220), font=ft)
        d.text((2, y + 1), f".{i}", fill=(0, 255, 255, 220), font=ft)
    return img


def make_sheet(ses: Path, frames: list[int], out: Path, cols: int, tile_w: int, grid: bool, fps: float) -> None:
    tiles = []
    for f in frames:
        im = Image.open(frame_path(ses, f)).convert("RGB")
        im = im.resize((tile_w, int(im.height * tile_w / im.width)), Image.LANCZOS)
        if grid:
            im = grid_overlay(im)
        tiles.append(label_tile(im, f, fps))
    rows = math.ceil(len(tiles) / cols)
    th = tiles[0].height
    pad = 4
    sheet = Image.new("RGB", (cols * (tile_w + pad) + pad, rows * (th + pad) + pad), (40, 40, 40))
    for i, t in enumerate(tiles):
        sheet.paste(t, (pad + (i % cols) * (tile_w + pad), pad + (i // cols) * (th + pad)))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)


def cmd_sheets(ses: Path, every: float, cols: int, rows: int, tile_w: int) -> None:
    info = session_info(ses)
    fps, n = info["fps"], info["n"]
    step = max(1, round(every * fps))
    frames = list(range(0, n, step))
    per = cols * rows
    outdir = ses / "scan" / "sheets"
    for old in outdir.glob("*.jpg") if outdir.exists() else []:
        old.unlink()
    for i in range(0, len(frames), per):
        chunk = frames[i:i + per]
        make_sheet(ses, chunk, outdir / f"sheet-f{chunk[0]:05d}-f{chunk[-1]:05d}.jpg", cols, tile_w, False, fps)
    print(f"[sheets] {len(frames)} tiles every {step} frames -> {outdir} ({math.ceil(len(frames) / per)} sheets)")


def cmd_tiles(ses: Path, f0: int, f1: int, cols: int, tile_w: int, grid: bool, tag: str) -> Path:
    info = session_info(ses)
    f0, f1 = max(0, f0), min(info["n"] - 1, f1)
    out = ses / "scan" / "tiles" / f"{tag or 'tiles'}-f{f0:05d}-f{f1:05d}.jpg"
    make_sheet(ses, list(range(f0, f1 + 1)), out, cols, tile_w, grid, info["fps"])
    print(f"[tiles] f{f0}..f{f1} -> {out}")
    return out


# ---------------------------------------------------------------- candidate clips and the pick page

def cmd_clips(ses: Path) -> None:
    info = session_info(ses)
    fps = info["fps"]
    cands = C.read_json(ses / "candidates.json")
    cdir = ses / "scan" / "cands"
    cdir.mkdir(parents=True, exist_ok=True)
    for c in cands["candidates"]:
        f0, f1 = c["f0"], c["f1"]
        a, b = max(0, f0 - 3), min(info["n"] - 1, f1 + 3)
        clip = cdir / f"{c['id']}.mp4"
        C.run([C.tool("ffmpeg"), "-v", "error", "-y", "-ss", f"{a / fps:.4f}", "-i", info["video"], "-frames:v", str(b - a + 1),
               "-vf", "scale=360:-2", "-an", "-c:v", "libx264", "-crf", "18", "-g", "1", "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", str(clip)])
        c["clip"] = f"scan/cands/{clip.name}"
        c["clip_f0"] = a
        strip = cdir / f"{c['id']}-strip.jpg"
        frames = list(range(f0, f1 + 1))
        if len(frames) > 24:  # keep strips readable: every frame up to 24, else evenly spaced 24
            frames = sorted(set(int(round(x)) for x in np.linspace(f0, f1, 24)))
        make_sheet(ses, frames, strip, min(12, len(frames)), 120, False, fps)
        c["strip"] = f"scan/cands/{strip.name}"
    C.write_json(ses / "candidates.json", cands)
    print(f"[clips] {len(cands['candidates'])} candidate clips + strips -> {cdir}")


def cmd_page(ses: Path) -> None:
    info = session_info(ses)
    cands = C.read_json(ses / "candidates.json")
    sig = C.read_json(ses / "scan" / "signals.json")
    data = {"fps": info["fps"], "frames": info["n"], "source": cands.get("source", {}), "candidates": cands["candidates"],
            "diff": [r["diff"] for r in sig["rows"]], "sat": [r["sat"] for r in sig["rows"]],
            "hits": [h["f"] for h in sig["audio_hits"]], "words": [{"w": w["w"], "f": w["f0"]} for w in sig["words"]],
            "video": "work/" + Path(info["video"]).name}
    tpl = (C.TEMPLATES / "candidates.html").read_text()
    (ses / "candidates.html").write_text(tpl.replace("/*__DATA__*/null", json.dumps(data)))
    print(f"[page] {ses / 'candidates.html'}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("signals"); s.add_argument("session")
    s = sub.add_parser("sheets"); s.add_argument("session"); s.add_argument("--every", type=float, default=0.25)
    s.add_argument("--cols", type=int, default=4); s.add_argument("--rows", type=int, default=2); s.add_argument("--tile-w", type=int, default=270)
    s = sub.add_parser("tiles"); s.add_argument("session"); s.add_argument("--from", dest="f0", type=int, required=True)
    s.add_argument("--to", dest="f1", type=int, required=True); s.add_argument("--cols", type=int, default=6)
    s.add_argument("--tile-w", type=int, default=200); s.add_argument("--grid", action="store_true"); s.add_argument("--tag", default="")
    s = sub.add_parser("clips"); s.add_argument("session")
    s = sub.add_parser("page"); s.add_argument("session")
    a = ap.parse_args()
    ses = Path(a.session)
    if a.cmd == "signals":
        cmd_signals(ses)
    elif a.cmd == "sheets":
        cmd_sheets(ses, a.every, a.cols, a.rows, a.tile_w)
    elif a.cmd == "tiles":
        cmd_tiles(ses, a.f0, a.f1, a.cols, a.tile_w, a.grid, a.tag)
    elif a.cmd == "clips":
        cmd_clips(ses)
    elif a.cmd == "page":
        cmd_page(ses)


if __name__ == "__main__":
    main()
