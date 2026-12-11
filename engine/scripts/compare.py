#!/usr/bin/env python3
"""Build compare.html for one study: original beside rebuild, synced, frame-steppable, with the metric table
and the 5 worst frames side by side.

  compare.py <study-dir>          (reads <study-dir>/match.json; the session is two folders up)
"""
import argparse
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

C.use_venv()

PAD = 6  # frames shown before and after the effect window


def cut(src: Path, out: Path, f0: int, f1: int, fps: float, width: int = 540):
    """All-intra clip so every frame can be stepped to exactly."""
    C.run([C.tool("ffmpeg"), "-v", "error", "-y", "-ss", f"{f0 / fps:.6f}", "-i", str(src),
           "-frames:v", str(f1 - f0 + 1), "-an", "-vf", f"scale={width}:-2:flags=lanczos,format=yuv420p",
           "-c:v", "libx264", "-crf", "16", "-g", "1", "-r", f"{fps:g}", str(out)])


def pair_jpg(a: Path, b: Path, out: Path, label: str):
    from PIL import Image, ImageDraw
    ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
    h = 640
    ia = ia.resize((int(ia.width * h / ia.height), h))
    ib = ib.resize((int(ib.width * h / ib.height), h))
    im = Image.new("RGB", (ia.width + ib.width + 12, h + 30), (20, 20, 20))
    im.paste(ia, (0, 30)); im.paste(ib, (ia.width + 12, 30))
    d = ImageDraw.Draw(im)
    d.text((8, 8), f"ORIGINAL  {label}", fill=(240, 240, 240))
    d.text((ia.width + 20, 8), "REBUILD", fill=(240, 240, 240))
    im.save(out, quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("study")
    a = ap.parse_args()
    study = Path(a.study).resolve()
    ses = study.parent.parent
    root = ses.parent.parent
    match = C.read_json(study / "match.json")
    src = C.read_json(ses / "source.json")
    fps = float(src["work"]["fps"])
    work = root / src["work"]["path"]
    f0, f1 = match["orig_frames"]
    rb0 = int(match["rebuild_f0"])
    rvid = study / match["rebuild_video"]
    out = study / "compare"
    out.mkdir(exist_ok=True)

    lo = max(0, f0 - PAD)
    hi = min(int(src["work"]["frames"]) - 1, f1 + PAD)
    cut(work, out / "orig.mp4", lo, hi, fps)
    rlo = rb0 - (f0 - lo)
    cut(rvid, out / "rebuild.mp4", max(0, rlo), rlo + (hi - lo), fps)

    # the 5 worst frames by error / tolerance, across all per-frame metrics
    score = {}
    for m in match["metrics"]:
        for f, v in (m.get("per_frame") or {}).items():
            try:
                f = int(f)
            except (TypeError, ValueError):
                continue
            if f0 <= f <= f1 and isinstance(v, list) and len(v) > 2 and isinstance(v[2], (int, float)) and m["tol"]:
                s = v[2] / m["tol"]
                if s > score.get(f, (0, ""))[0]:
                    score[f] = (s, m["name"])
    worst = sorted(score.items(), key=lambda kv: -kv[1][0])[:5]
    rframes = Path(str(rvid) + ".frames")
    pairs = []
    for f, (s, name) in worst:
        o = ses / "frames" / f"f{f:05d}.jpg"
        r = rframes / f"f{f - f0 + rb0:05d}.png"
        if o.exists() and r.exists():
            p = out / f"worst-f{f:05d}.jpg"
            pair_jpg(o, r, p, f"f{f}")
            pairs.append({"f": f, "img": p.name, "metric": name, "ratio": round(s, 2)})

    rows = []
    for m in match["metrics"]:
        ok = m["pass"]
        rows.append(f"<tr class={'ok' if ok else 'bad'}><td>{'PASS' if ok else 'FAIL'}</td><td>{html.escape(m['name'])}</td>"
                    f"<td>{m['worst']}</td><td>{m['tol']}</td><td>{html.escape(m['unit'])}</td><td>{m['method']}</td>"
                    f"<td>{', '.join('f%s' % x for x in (m.get('worst_frames') or [])[:3])}</td>"
                    f"<td>{html.escape(m.get('note') or '')}</td></tr>")
    s = match["summary"]
    data = {"fps": fps, "lo": lo, "f0": f0, "f1": f1, "n": hi - lo + 1}
    page = (Path(C.TEMPLATES) / "compare.html").read_text()
    page = (page.replace("{{TITLE}}", html.escape(match["effect"]))
                .replace("{{VERDICT}}", ("PASS" if match["pass"] else "FAIL") + f" ({s['passed']}/{s['metrics']})")
                .replace("{{VCLASS}}", "ok" if match["pass"] else "bad")
                .replace("{{ROWS}}", "\n".join(rows))
                .replace("{{TIMING}}", html.escape(json.dumps(match.get("timing") or {})))
                .replace("{{WORST}}", "\n".join(
                    f"<figure><img src='{p['img']}' loading=lazy><figcaption>f{p['f']}: {html.escape(p['metric'])}, "
                    f"{p['ratio']}x of the limit</figcaption></figure>" for p in pairs))
                .replace("/*__DATA__*/null", json.dumps(data)))
    (out / "compare.html").write_text(page)
    print(out / "compare.html")


if __name__ == "__main__":
    main()
