#!/usr/bin/env python3
"""Put library effects on your own clip.

One effect:
  apply.py --clip talk.mov --effect grade-slider --word profit [--nth 2] [--brand mybrand.json]
  apply.py --clip talk.mov --effect grade-slider --at 7.4 --params '{"label_after":"AI"}'
Several at once:
  apply.py --clip talk.mov --plan plan.json [--brand mybrand.json]
     plan.json: {"effects": [{"effect": "grade-slider", "word": "profit"}, {"effect": "title-card", "at": 3.0}]}

Options: --span (render just around the effects, quicker), --out file.mp4, --lib effect-library, --runs apply-runs.
The clip gets a standard-color constant-frame-rate working copy first (HDR phone video is converted). Words come
from whisper. A word trigger lands at the word's start + 0.10 s + the effect's own trigger offset.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402
import library as L  # noqa: E402


def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9']", "", w.lower())


def find_word(words: list, phrase: str, nth: int) -> dict:
    parts = [norm(p) for p in phrase.split() if norm(p)]
    hits = []
    for i in range(len(words) - len(parts) + 1):
        if all(norm(words[i + j]["w"]) == parts[j] for j in range(len(parts))):
            hits.append(words[i])
    if not hits:
        near = sorted({w["w"] for w in words if parts and parts[0][:3] in norm(w["w"])})[:8]
        sys.exit(f"[apply] '{phrase}' isn't in the transcript." + (f" Close: {', '.join(near)}" if near else ""))
    if nth > len(hits):
        sys.exit(f"[apply] '{phrase}' is said {len(hits)} time(s), not {nth}")
    return hits[nth - 1]


def prepare(clip: Path, runs: Path, need_words: bool) -> Path:
    run = runs / re.sub(r"[^A-Za-z0-9._-]+", "-", clip.stem).strip("-")
    work = run / "work" / "clip.mp4"
    stamp = run / ".source"
    sig = f"{clip.resolve()}|{clip.stat().st_size}|{clip.stat().st_mtime_ns}"
    if not work.exists() or not stamp.exists() or stamp.read_text() != sig:
        run.mkdir(parents=True, exist_ok=True)
        C.run([sys.executable, str(C.SCRIPTS / "fetch.py"), str(run), "--input", str(clip), "--name", "clip"],
              capture_output=False)
        stamp.write_text(sig)
        (run / "words.json").unlink(missing_ok=True)
    if need_words and not (run / "words.json").exists():
        C.run([sys.executable, str(C.SCRIPTS / "transcribe.py"), str(run), "--name", "clip"], capture_output=False)
    return run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", required=True)
    ap.add_argument("--effect")
    ap.add_argument("--at", type=float)
    ap.add_argument("--word")
    ap.add_argument("--nth", type=int, default=1)
    ap.add_argument("--params", default="{}")
    ap.add_argument("--plan")
    ap.add_argument("--brand")
    ap.add_argument("--span", action="store_true", help="render only around the effects (1 s each side)")
    ap.add_argument("--out")
    ap.add_argument("--lib")
    ap.add_argument("--runs", help="where renders go (default: <workspace>/apply-runs)")
    ap.add_argument("--quality", default="standard", choices=["draft", "standard", "high"])
    a = ap.parse_args()

    lib = L.lib_dir(a.lib)
    if a.plan:
        items = json.loads(Path(a.plan).read_text())["effects"]
    elif a.effect:
        items = [{"effect": a.effect, "at": a.at, "word": a.word, "nth": a.nth, "params": json.loads(a.params)}]
    else:
        sys.exit("[apply] give --effect (with --at or --word) or --plan")
    for it in items:
        if it.get("at") is None and not it.get("word"):
            sys.exit(f"[apply] {it['effect']}: say when, with --at seconds or --word")
        if not (lib / it["effect"] / "effect.json").exists():
            sys.exit(f"[apply] no effect '{it['effect']}' in {lib}. Try: library.py search <words>")

    clip = Path(a.clip).resolve()
    ws = C.workspace()
    runs = Path(a.runs).resolve() if a.runs else ((ws / "apply-runs") if ws else Path("apply-runs").resolve())
    run = prepare(clip, runs, any(it.get("word") for it in items))
    src = C.read_json(run / "source.json")["work"]
    W, H, fps, total = src["width"], src["height"], int(round(src["fps"])), float(src["duration"])
    words = C.read_json(run / "words.json") if (run / "words.json").exists() else []
    if isinstance(words, dict):
        words = words.get("words", [])

    placed = []
    for it in items:
        meta = L.load(lib / it["effect"])
        params = {k: v.get("default") for k, v in (meta.get("params") or {}).items()}
        params.update(it.get("params") or {})
        if it.get("word"):
            w = find_word(words, it["word"], int(it.get("nth") or 1))
            at = w["start"] + 0.10 + float((meta.get("trigger") or {}).get("offset_s") or 0)
            why = f"word '{w['w']}' at {w['start']:.2f}s"
        else:
            at, why = float(it["at"]), "time"
        import render as R
        dur = R.effect_duration(meta, params, it)
        at = max(0.0, min(at, total - dur))
        placed.append({"effect": it["effect"], "at": at, "dur": dur, "params": it.get("params") or {}, "why": why})
        print(f"[apply] {it['effect']}: {at:.2f}s to {at + dur:.2f}s ({why})")

    if a.span:
        t0 = max(0.0, min(p["at"] for p in placed) - 1.0)
        t1 = min(total, max(p["at"] + p["dur"] for p in placed) + 1.0)
    else:
        t0, t1 = 0.0, total
    tag = "+".join(p["effect"] for p in placed)
    if a.brand:
        tag += "_" + Path(a.brand).stem.replace(".brand", "")
    out = Path(a.out).resolve() if a.out else run / f"{run.name}_{tag}{'_span' if a.span else ''}.mp4"
    job = {
        "out": str(out), "width": W, "height": H, "fps": fps, "quality": a.quality,
        "plate": {"src": str(run / "work" / "clip.mp4"), "start": t0, "duration": round(t1 - t0, 4), "audio": True},
        "effects": [{"effect": str(lib / p["effect"]), "at": round(p["at"] - t0, 4), "params": p["params"]} for p in placed],
    }
    if a.brand:
        job["brand"] = str(Path(a.brand).resolve())
    jp = run / f"job_{tag}.json"
    jp.write_text(json.dumps(job, indent=1))
    C.run([sys.executable, str(C.SCRIPTS / "render.py"), str(jp)], capture_output=False)
    print(f"[apply] done: {out}")


if __name__ == "__main__":
    main()
