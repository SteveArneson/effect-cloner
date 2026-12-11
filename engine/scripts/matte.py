#!/usr/bin/env python3
"""Cut the person out of a clip: writes a see-through video (VP9 with alpha) holding only the person.
Effects that put graphics behind the person stack:  clip  ->  graphics  ->  person video.

  matte.py <clip> <out.webm> [--start s] [--duration s] [--width 1080] [--feather 2] [--hair 1]

Model: MediaPipe selfie multiclass (Apache 2.0), kept in ~/.effect-cloner/models/. doctor.sh fetches it.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

C.use_venv()

import cv2  # noqa: E402
import numpy as np  # noqa: E402

MODEL = C.MODELS / "selfie_multiclass_256x256.tflite"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("out")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--width", type=int, help="output width (default: the clip's)")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--feather", type=float, default=2.0, help="edge softness in px at output size")
    ap.add_argument("--smooth", type=float, default=0.35, help="0..1, how much each frame's mask leans on the last")
    a = ap.parse_args()
    if not MODEL.exists():
        sys.exit(f"[matte] model missing: {MODEL}. Run /effects-setup")

    info = C.probe(a.clip)
    W = a.width or info["width"]
    H = int(round(info["height"] * W / info["width"] / 2) * 2)
    ff = C.tool("ffmpeg")
    cmd_in = [ff, "-v", "error", "-ss", f"{a.start}", "-i", a.clip]
    if a.duration:
        cmd_in += ["-t", f"{a.duration}"]
    cmd_in += ["-an", "-vf", f"fps={a.fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd_out = [ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", f"{a.fps}",
               "-i", "-", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24",
               "-row-mt", "1", "-deadline", "good", "-cpu-used", "4", "-auto-alt-ref", "0", str(out)]

    from mediapipe import Image, ImageFormat
    from mediapipe.tasks.python import BaseOptions
    from mediapipe.tasks.python import vision
    opts = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=str(MODEL)),
                                        running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True)
    src = subprocess.Popen(cmd_in, stdout=subprocess.PIPE)
    dst = subprocess.Popen(cmd_out, stdin=subprocess.PIPE)
    n, prev = 0, None
    k = max(1, int(round(a.feather * 2)) * 2 + 1)
    with vision.ImageSegmenter.create_from_options(opts) as seg:
        while True:
            buf = src.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break
            rgb = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            res = seg.segment_for_video(Image(image_format=ImageFormat.SRGB, data=np.ascontiguousarray(rgb)),
                                        int(n * 1000 / a.fps))
            bg = res.confidence_masks[0].numpy_view()
            if bg.shape[:2] != (H, W):
                bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR)
            alpha = 1.0 - bg.astype(np.float32)
            if prev is not None and a.smooth > 0:
                alpha = (1 - a.smooth) * alpha + a.smooth * prev
            prev = alpha
            # firm up the core, keep a soft edge
            alpha = np.clip((alpha - 0.35) / 0.4, 0, 1)
            if a.feather > 0:
                alpha = cv2.GaussianBlur(alpha, (k, k), a.feather)
            rgba = np.dstack([rgb, (alpha * 255).astype(np.uint8)])
            dst.stdin.write(rgba.tobytes())
            n += 1
    src.stdout.close()
    src.wait()
    dst.stdin.close()
    dst.wait()
    if dst.returncode != 0 or n == 0:
        sys.exit("[matte] failed")
    print(f"[matte] {out}  ({n} frames, {W}x{H})")


if __name__ == "__main__":
    main()
