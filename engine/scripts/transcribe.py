#!/usr/bin/env python3
"""Word timestamps for a session's working copy, with whisper.cpp (whisper-cli).

    transcribe.py <session_dir> [--name clip]

Writes <session_dir>/words.json: [{"w": "profit", "start": 7.12, "end": 7.48, "f0": 214, "f1": 224}, ...]
Whisper word starts run early by up to ~0.3 s. Effects keyed to a word should use start + 0.10 s,
or snap to the audio onset (scan.py's audio hits). Model: $WHISPER_MODEL or a cached ggml-small.en.bin.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--name", default="clip")
    a = ap.parse_args()
    ses = Path(a.session)
    src = C.read_json(ses / "source.json")
    wav = src.get("audio16k")
    if not wav:
        C.write_json(ses / "words.json", [])
        print("[transcribe] no audio, wrote empty words.json")
        return
    fps = src["work"]["fps"]
    model = C.whisper_model()
    if not model:
        sys.exit("[transcribe] no whisper model found. Set WHISPER_MODEL to a ggml .bin file")
    with tempfile.TemporaryDirectory() as td:
        prefix = Path(td) / "out"
        cmd = [C.tool("whisper-cli"), "-m", model, "-f", wav, "-ojf", "-ml", "1", "-sow", "-of", str(prefix), "-np"]
        if "small.en" in model:
            cmd[1:1] = []  # dtw preset must match the model; add it only for the known preset
            cmd += ["-dtw", "small.en"]
        try:
            C.run(cmd)
        except Exception:
            cmd = [c for c in cmd if c not in ("-dtw", "small.en")]
            C.run(cmd)
        j = json.loads(Path(str(prefix) + ".json").read_text())
    words = []
    for seg in j.get("transcription", []):
        text = seg.get("text", "").strip()
        if not text or text.startswith("[") and text.endswith("]"):
            continue
        t0 = seg["offsets"]["from"] / 1000.0
        t1 = seg["offsets"]["to"] / 1000.0
        words.append({"w": text, "start": round(t0, 3), "end": round(t1, 3),
                      "f0": C.frame_of(t0, fps), "f1": C.frame_of(t1, fps)})
    C.write_json(ses / "words.json", words)
    print(f"[transcribe] {len(words)} words: " + " ".join(w["w"] for w in words)[:400])


if __name__ == "__main__":
    main()
