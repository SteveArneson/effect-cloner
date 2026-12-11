#!/usr/bin/env python3
"""Shared measuring code. The SAME functions run on the original frames and on the rebuild's frames, so a match
is a measured match, not a looks-right match. Import it from a check script (run with the skill's venv python):

    import sys; sys.path.insert(0, "<skill>/scripts"); import measure as M

All positions are fractions of frame width (x) and height (y), so a 720x1280 original and a 1080x1920 rebuild compare
directly. Frames are RGB float32 arrays (0-255).

Main pieces
    frames_from_session(session, f0, f1)        original frames (session/frames/fNNNNN.jpg)
    frames_from_video(video, f0, f1, fps)        rebuild frames, extracted once into a cache folder
    vline_x / hline_y                           thin bright line position
    color_mask, mask_box, centroid, coverage    find a flat-colored shape (panel, handle, card)
    luma, region_mean, opacity_over             region brightness and overlay opacity
    delta_e                                     CIEDE2000 color difference
    ease / fit_motion                           fit a named GSAP ease to a measured path
    onset / offset                              first and last frame a signal is present
    Metric + Match                              per-frame comparison with tolerance -> match.json
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

# ---------------------------------------------------------------- frames

def frames_from_session(session: str | Path, f0: int, f1: int) -> dict[int, np.ndarray]:
    d = Path(session) / "frames"
    out = {}
    for f in range(f0, f1 + 1):
        im = cv2.imread(str(d / f"f{f:05d}.jpg"))
        if im is not None:
            out[f] = im[..., ::-1].astype(np.float32)
    return out


def frames_from_video(video: str | Path, f0: int = 0, f1: int | None = None, fps: float = 30.0,
                      width: int | None = None) -> dict[int, np.ndarray]:
    """Extract frames f0..f1 of a video (0-based, at fps) to <video>.frames/ once, then load them."""
    video = Path(video)
    cache = video.with_suffix(video.suffix + ".frames")
    stamp = cache / ".src"
    sig = f"{video.stat().st_mtime_ns}:{video.stat().st_size}:{fps}:{width}"
    if not stamp.exists() or stamp.read_text() != sig:
        cache.mkdir(exist_ok=True)
        for old in cache.glob("*.png"):
            old.unlink()
        vf = f"fps={fps}" + (f",scale={width}:-2:flags=lanczos" if width else "")
        C.run([C.tool("ffmpeg"), "-v", "error", "-y", "-i", str(video), "-vf", vf, "-start_number", "0",
               str(cache / "f%05d.png")])
        stamp.write_text(sig)
    out = {}
    f1 = f1 if f1 is not None else 10 ** 9
    for p in sorted(cache.glob("f*.png")):
        f = int(p.stem[1:])
        if f0 <= f <= f1:
            out[f] = cv2.imread(str(p))[..., ::-1].astype(np.float32)
    return out


def crop(img: np.ndarray, box) -> np.ndarray:
    H, W = img.shape[:2]
    x0, y0, x1, y1 = box
    return img[int(y0 * H):max(int(y0 * H) + 1, int(y1 * H)), int(x0 * W):max(int(x0 * W) + 1, int(x1 * W))]


# ---------------------------------------------------------------- shapes and lines

def luma(img: np.ndarray) -> np.ndarray:
    return img[..., 0] * 0.2126 + img[..., 1] * 0.7152 + img[..., 2] * 0.0722


def vline_x(img: np.ndarray, y0: float = 0.02, y1: float = 0.30, min_contrast: float = 25, min_rows: float = 0.6,
            gap_px: int | None = None) -> float | None:
    """x of a thin bright vertical line: the column brighter than both neighbours (gap_px away) on most rows."""
    H, W = img.shape[:2]
    g = luma(img[int(y0 * H):int(y1 * H)])
    gap = gap_px or max(3, round(W / 180))
    peak = ((g - np.maximum(np.roll(g, gap, 1), np.roll(g, -gap, 1))) > min_contrast).mean(0)
    peak[:gap + 2] = 0
    peak[-gap - 2:] = 0
    x = int(np.argmax(peak))
    return x / W if peak[x] >= min_rows else None


def hline_y(img: np.ndarray, x0: float = 0.02, x1: float = 0.98, min_contrast: float = 25, min_cols: float = 0.6) -> float | None:
    t = np.ascontiguousarray(np.transpose(img, (1, 0, 2)))
    return vline_x(t, x0, x1, min_contrast, min_cols)


def color_mask(img: np.ndarray, rgb, tol: float = 30, box=None) -> np.ndarray:
    """Pixels within tol (max channel distance) of rgb; outside box set False."""
    m = np.abs(img - np.array(rgb, np.float32)).max(2) <= tol
    if box is not None:
        H, W = m.shape
        keep = np.zeros_like(m)
        x0, y0, x1, y1 = box
        keep[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = True
        m &= keep
    return m


def clean(mask: np.ndarray, k: int = 3) -> np.ndarray:
    return cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8)).astype(bool)


def mask_box(mask: np.ndarray, min_px: int = 30, pct: float = 1.0):
    """[x0, y0, x1, y1] fractions around the mask (pct trims outliers: 1 means 1st..99th percentile)."""
    ys, xs = np.nonzero(mask)
    if len(xs) < min_px:
        return None
    H, W = mask.shape
    x0, x1 = np.percentile(xs, [pct, 100 - pct])
    y0, y1 = np.percentile(ys, [pct, 100 - pct])
    return [round(x0 / W, 4), round(y0 / H, 4), round((x1 + 1) / W, 4), round((y1 + 1) / H, 4)]


def centroid(mask: np.ndarray, min_px: int = 30):
    ys, xs = np.nonzero(mask)
    if len(xs) < min_px:
        return None
    H, W = mask.shape
    return (round(float(np.median(xs)) / W, 4), round(float(np.median(ys)) / H, 4))


def coverage(mask: np.ndarray) -> float:
    return float(mask.mean())


def region_mean(img: np.ndarray, box) -> np.ndarray:
    return crop(img, box).reshape(-1, 3).mean(0)


def opacity_over(img: np.ndarray, box, ref_box, overlay_rgb) -> float:
    """Estimate the opacity of a flat overlay in box, using ref_box (same background, no overlay) as the backdrop."""
    a = luma(crop(img, box)).mean()
    b = luma(crop(img, ref_box)).mean()
    c = float(np.dot(overlay_rgb, [0.2126, 0.7152, 0.0722]))
    if abs(b - c) < 1:
        return float("nan")
    return float(np.clip((b - a) / (b - c), 0, 1))


# ---------------------------------------------------------------- color

def delta_e(a, b) -> np.ndarray:
    """CIEDE2000 between RGB arrays (..., 3) in 0-255."""
    from skimage.color import deltaE_ciede2000, rgb2lab
    a = np.asarray(a, np.float32).reshape(-1, 1, 3) / 255
    b = np.asarray(b, np.float32).reshape(-1, 1, 3) / 255
    return deltaE_ciede2000(rgb2lab(a), rgb2lab(b)).ravel()


def hex_of(rgb) -> str:
    return "#" + "".join(f"{int(round(max(0, min(255, v)))):02x}" for v in rgb)


# ---------------------------------------------------------------- eases (GSAP names)

def _back_out(t, s=1.70158):
    t = t - 1
    return t * t * ((s + 1) * t + s) + 1


def _elastic_out(t, a=1.0, p=0.3):
    if t in (0, 1):
        return t
    s = p / (2 * math.pi) * math.asin(1 / a)
    return a * 2 ** (-10 * t) * math.sin((t - s) * (2 * math.pi) / p) + 1


EASES = {
    "none": lambda t: t,
    "power1.in": lambda t: t ** 2, "power1.out": lambda t: 1 - (1 - t) ** 2,
    "power1.inOut": lambda t: 2 * t * t if t < .5 else 1 - (-2 * t + 2) ** 2 / 2,
    "power2.in": lambda t: t ** 3, "power2.out": lambda t: 1 - (1 - t) ** 3,
    "power2.inOut": lambda t: 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2,
    "power3.in": lambda t: t ** 4, "power3.out": lambda t: 1 - (1 - t) ** 4,
    "power3.inOut": lambda t: 8 * t ** 4 if t < .5 else 1 - (-2 * t + 2) ** 4 / 2,
    "power4.in": lambda t: t ** 5, "power4.out": lambda t: 1 - (1 - t) ** 5,
    "expo.in": lambda t: 0 if t == 0 else 2 ** (10 * t - 10), "expo.out": lambda t: 1 if t == 1 else 1 - 2 ** (-10 * t),
    "expo.inOut": lambda t: 0 if t == 0 else 1 if t == 1 else (2 ** (20 * t - 10) / 2 if t < .5 else (2 - 2 ** (-20 * t + 10)) / 2),
    "sine.in": lambda t: 1 - math.cos(t * math.pi / 2), "sine.out": lambda t: math.sin(t * math.pi / 2),
    "sine.inOut": lambda t: -(math.cos(math.pi * t) - 1) / 2,
    "circ.out": lambda t: math.sqrt(1 - (t - 1) ** 2), "circ.in": lambda t: 1 - math.sqrt(1 - t * t),
    "back.out(1.2)": lambda t: _back_out(t, 1.2), "back.out(1.7)": lambda t: _back_out(t, 1.70158),
    "back.out(2.5)": lambda t: _back_out(t, 2.5), "back.out(3.5)": lambda t: _back_out(t, 3.5),
    "back.in(1.7)": lambda t: t * t * (2.70158 * t - 1.70158),
    "elastic.out(1,0.3)": lambda t: _elastic_out(t, 1, .3), "elastic.out(1,0.5)": lambda t: _elastic_out(t, 1, .5),
}


def ease(name: str, t: float) -> float:
    return EASES[name](min(1.0, max(0.0, t)))


def tween_value(f: float, f0: float, f1: float, v0: float, v1: float, name: str) -> float:
    if f <= f0:
        return v0
    if f >= f1:
        return v1
    return v0 + (v1 - v0) * ease(name, (f - f0) / (f1 - f0))


def fit_motion(series: dict[int, float], v0=None, v1=None, f0_range=None, f1_range=None, eases=None, step: float = 0.25):
    """Fit one tween to a measured per-frame path. series: {frame: value}. Start/end frames are searched in quarter
    frames (a tween can start between frames). Returns best {ease, f0, f1, v0, v1, rmse} and the runners-up."""
    fs = sorted(k for k, v in series.items() if v is not None)
    ys = np.array([series[f] for f in fs], float)
    v0 = ys[0] if v0 is None else v0
    v1 = ys[-1] if v1 is None else v1
    f0_range = f0_range or (fs[0] - 2, fs[0] + 1)
    f1_range = f1_range or (fs[-1] - 1, fs[-1] + 2)
    res = []
    for name in (eases or EASES):
        for a in np.arange(f0_range[0], f0_range[1] + 1e-9, step):
            for b in np.arange(max(a + 1, f1_range[0]), f1_range[1] + 1e-9, step):
                pred = np.array([tween_value(f, a, b, v0, v1, name) for f in fs])
                res.append((float(np.sqrt(((pred - ys) ** 2).mean())), name, float(a), float(b)))
    res.sort()
    best = res[0]
    return {"ease": best[1], "f0": best[2], "f1": best[3], "v0": float(v0), "v1": float(v1), "rmse": round(best[0], 5),
            "runners_up": [{"ease": r[1], "f0": r[2], "f1": r[3], "rmse": round(r[0], 5)} for r in res[1:4]]}


def onset(series: dict[int, bool | float | None], present=lambda v: bool(v)) -> int | None:
    for f in sorted(series):
        if series[f] is not None and present(series[f]):
            return f
    return None


def offset(series: dict[int, bool | float | None], present=lambda v: bool(v)) -> int | None:
    last = None
    for f in sorted(series):
        if series[f] is not None and present(series[f]):
            last = f
    return last


# ---------------------------------------------------------------- comparison -> match.json

@dataclass
class Metric:
    name: str
    unit: str                    # "frac W", "frac H", "deg", "frames", "dE", "ratio"
    tol: float
    method: str                  # "feature" (measured on both) or "pixel" (direct pixel compare on flat/static areas)
    orig: dict = field(default_factory=dict)      # frame -> value (original timeline frames)
    rebuild: dict = field(default_factory=dict)   # frame -> value (mapped onto the same frames)
    note: str = ""
    errors: dict = field(default_factory=dict)

    def score(self, err_fn=None):
        err_fn = err_fn or (lambda a, b: abs(a - b))
        self.errors = {}
        for f, a in self.orig.items():
            b = self.rebuild.get(f)
            if a is None and b is None:
                continue
            if a is None or b is None:
                self.errors[f] = float("inf")
            else:
                self.errors[f] = float(err_fn(a, b))
        return self

    @property
    def worst(self):
        return max(self.errors.values()) if self.errors else 0.0

    @property
    def passed(self):
        return bool(self.errors) and self.worst <= self.tol

    def as_dict(self):
        bad = sorted(self.errors, key=lambda f: -self.errors[f])[:5]
        fin = [v for v in self.errors.values() if math.isfinite(v)]
        return {"name": self.name, "unit": self.unit, "tol": self.tol, "method": self.method, "note": self.note,
                "pass": self.passed, "worst": None if not math.isfinite(self.worst) else round(self.worst, 4),
                "mean": round(float(np.mean(fin)), 4) if fin else None, "frames": len(self.errors),
                "failing_frames": [f for f in sorted(self.errors) if self.errors[f] > self.tol],
                "worst_frames": bad,
                "per_frame": {str(f): [None if self.orig.get(f) is None else _r(self.orig.get(f)),
                                       None if self.rebuild.get(f) is None else _r(self.rebuild.get(f)),
                                       None if not math.isfinite(self.errors[f]) else round(self.errors[f], 4)]
                              for f in sorted(self.errors)}}


def _r(v):
    if isinstance(v, (list, tuple)):
        return [_r(x) for x in v]
    if v is None:
        return None
    v = float(v)
    return round(v, 4) if math.isfinite(v) else None


@dataclass
class Match:
    effect: str
    orig_frames: tuple            # (f0, f1) in the original reel
    rebuild_video: str            # path to the rebuild render used for the check
    rebuild_f0: int = 0           # rebuild frame that lines up with orig f0
    metrics: list = field(default_factory=list)
    timing: dict = field(default_factory=dict)
    notes: list = field(default_factory=list)
    round: int = 1

    def add(self, m: Metric, err_fn=None):
        self.metrics.append(m.score(err_fn))
        return m

    @property
    def passed(self):
        return all(m.passed for m in self.metrics)

    def write(self, path: str | Path):
        d = {"effect": self.effect, "pass": self.passed, "round": self.round, "orig_frames": list(self.orig_frames),
             "rebuild_video": self.rebuild_video, "rebuild_f0": self.rebuild_f0, "timing": self.timing,
             "notes": self.notes, "metrics": [m.as_dict() for m in self.metrics],
             "summary": {"metrics": len(self.metrics), "passed": sum(m.passed for m in self.metrics),
                         "failed": [m.name for m in self.metrics if not m.passed]}}
        Path(path).write_text(json.dumps(d, indent=1))
        return d

    def report(self) -> str:
        lines = [f"{self.effect}: {'PASS' if self.passed else 'FAIL'} ({sum(m.passed for m in self.metrics)}/{len(self.metrics)})"]
        for m in self.metrics:
            w = "inf" if not math.isfinite(m.worst) else f"{m.worst:.4f}"
            lines.append(f"  {'ok  ' if m.passed else 'FAIL'} {m.name:<34} worst {w:>8} {m.unit:<7} tol {m.tol}  [{m.method}]")
        return "\n".join(lines)
