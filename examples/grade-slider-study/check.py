"""Worked example: a strict check for the Grade slider effect. Copy it as a pattern for your own study.
Not meant to run as-is: the source frames it measures against are not shipped.
It compares the same measuring code on the reference frames (f302-f334) and on the rebuild.
Run a copy of it with `fx py check.py` (fx sets EFFECT_CLONER_ENGINE to the plugin's engine/ folder).
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SES = HERE.parent.parent
ENGINE = Path(os.environ["EFFECT_CLONER_ENGINE"])   # the plugin's engine/ folder
sys.path.insert(0, str(ENGINE / "scripts"))
import measure as M  # noqa: E402

F0, F1 = 302, 334          # original window
RB0 = 15                   # rebuild frame that lines up with F0 (effect placed at 0.5 s)
PY = sys.executable

if "--no-render" not in sys.argv:
    for job in ("job-geo.json", "job-color.json"):
        subprocess.run([PY, str(ENGINE / "scripts/render.py"), str(HERE / job)], check=True)

orig = M.frames_from_session(SES, F0, F1)
reb_all = M.frames_from_video(HERE / "rebuild-geo.mp4", width=720)
reb = {F0 + (n - RB0): im for n, im in reb_all.items() if F0 <= F0 + (n - RB0) <= F1}

match = M.Match("grade-slider", (F0, F1), "rebuild-geo.mp4", RB0)

# 1. split line x, every frame (feature)
def line_x(im):
    x = M.vline_x(im, 0.02, 0.30)
    return None if x is None or x > 0.9 else x        # 0.967 = the reference's own panel edge, not the line
m = M.Metric("split line x", "frac W", 0.02, "feature", note="thin bright column in the top 30% of the frame")
m.orig = {f: line_x(im) for f, im in orig.items()}
m.rebuild = {f: line_x(im) for f, im in reb.items()}
# where the original line runs under the reference's own side panel (x > 0.62) it can't be seen there, so skip those frames
for f in list(m.rebuild):
    if m.orig.get(f) is None and m.rebuild[f] is not None and m.rebuild[f] > 0.62:
        m.rebuild[f] = None
match.add(m)
LINE_O, LINE_R = dict(m.orig), dict(m.rebuild)

# 2. handle centre x, centre y, and size (feature: dark-green disc in the handle band)
def handle(im):
    msk = M.color_mask(im, (28, 52, 35), 30, box=(0.0, 0.60, 0.62, 0.68))
    msk &= (im[..., 1] > im[..., 0] + 5)
    msk = M.clean(msk)
    if msk.sum() < 300:
        return None
    b = M.mask_box(msk, pct=0.5)
    # diameter from the disc's area (steadier than its edge pixels), as a fraction of frame height
    import cv2
    n, lab, stats, _ = cv2.connectedComponentsWithStats(msk.astype(np.uint8))
    area = stats[1:, cv2.CC_STAT_AREA].max() if n > 1 else msk.sum()
    d = 2 * np.sqrt(area / np.pi) / im.shape[0]
    cy = (b[1] + b[3]) / 2
    return [b[0], cy - d / 2, b[2], cy + d / 2]
H = {f: handle(im) for f, im in orig.items()}, {f: handle(im) for f, im in reb.items()}
for name, fn, tol, unit in [("handle centre x", lambda b: (b[0] + b[2]) / 2, 0.02, "frac W"),
                            ("handle centre y", lambda b: (b[1] + b[3]) / 2, 0.02, "frac H"),
                            ("handle diameter (scale)", lambda b: (b[3] - b[1]), 0.03, "ratio")]:
    m = M.Metric(name, unit, tol, "feature")
    # only frames where the disc is fully inside the frame (edge frames clip it)
    full = lambda b: b is not None and b[0] > 0.005 and b[2] < 0.615
    m.orig = {f: (fn(b) if full(b) else None) for f, b in H[0].items()}
    m.rebuild = {f: (fn(H[1][f]) if full(H[1].get(f)) else None) for f in H[0]}
    if unit == "ratio":
        match.add(m, lambda a, b: abs(b / a - 1))
    else:
        match.add(m)

# 3. tag (pill) boxes on a hold frame and tag opacity over time
def pill_box(im, x0, x1, dark):
    msk = M.luma(M.crop(im, (0, 0.625, 1, 0.66))) < dark
    msk[:, :int(x0 * im.shape[1])] = False
    msk[:, int(x1 * im.shape[1]):] = False
    b = M.mask_box(M.clean(msk), pct=2)
    return None if b is None else [b[0], 0.625 + b[1] * 0.035, b[2], 0.625 + b[3] * 0.035]
for tag, (x0, x1) in {"BEFORE": (0.2, 0.435), "AFTER": (0.515, 0.70)}.items():
    for i, side in ((0, "left"), (2, "right")):
        m = M.Metric(f"{tag} tag {side} edge (f314)", "frac W", 0.02, "feature")
        m.orig = {314: (pill_box(orig[314], x0, x1, 160) or [None] * 4)[i]}
        m.rebuild = {314: (pill_box(reb[314], x0, x1, 175) or [None] * 4)[i]}
        match.add(m)

def tag_alpha(frames, box, ref):
    r = {f: np.percentile(M.luma(M.crop(im, box)), 30) / np.percentile(M.luma(M.crop(im, ref)), 30) for f, im in frames.items()}
    full = np.median([r[f] for f in range(311, 320)])
    return {f: float(np.clip((1 - v) / (1 - full), 0, 1)) for f, v in r.items()}
for tag, box in {"BEFORE": (0.30, 0.634, 0.40, 0.650), "AFTER": (0.55, 0.634, 0.64, 0.650)}.items():
    ref = (box[0], 0.660, box[2], 0.672)
    ao, ar = tag_alpha(orig, box, ref), tag_alpha(reb, box, ref)
    if tag == "BEFORE":   # the handle and line cover this tag from f321 on; compare only before that
        ao = {f: v for f, v in ao.items() if f <= 320}
        ar = {f: v for f, v in ar.items() if f <= 320}
    m = M.Metric(f"{tag} tag opacity", "opacity", 0.35, "feature", note="per-frame opacity; timing checked below")
    m.orig, m.rebuild = ao, ar
    match.add(m)
    for kind, fn in (("appears", M.onset), ("disappears", M.offset)):
        if tag == "BEFORE" and kind == "disappears":
            continue
        t = M.Metric(f"{tag} tag {kind} (frame)", "frames", 1, "feature")
        t.orig = {0: fn(ao, lambda v: v > 0.5)}
        t.rebuild = {0: fn(ar, lambda v: v > 0.5)}
        match.add(t)

# 4. line present: first and last frame
for kind, fn in (("appears", M.onset), ("disappears", M.offset)):
    t = M.Metric(f"split line {kind} (frame)", "frames", 1, "feature")
    t.orig, t.rebuild = {0: fn(LINE_O, lambda v: v is not None)}, {0: fn(LINE_R, lambda v: v is not None)}
    match.add(t)

# 5. the grade itself (pixel: static background + across-the-line pairs), from the colour render on frame f310
col = M.frames_from_video(HERE / "rebuild-color.mp4", width=720)
graded = col[27]                                                 # t = 0.9 s: full-frame grade phase
o310 = M.frames_from_session(SES, 310, 310)[310]
o330 = np.mean([M.frames_from_session(SES, f, f)[f] for f in (328, 329, 330, 331)], 0)
Hh, Ww = graded.shape[:2]
bg = np.zeros((Hh, Ww), bool); bg[:, :int(.20 * Ww)] = True; bg[:int(.18 * Hh), int(.20 * Ww):int(.44 * Ww)] = True
de_bg = M.delta_e(graded[bg], o330[bg])
c = int(0.4722 * Ww)
de_line = M.delta_e(graded[:, c - 9:c - 5].reshape(-1, 3), o310[:, c + 6:c + 10].reshape(-1, 3))
de_none = M.delta_e(o310[bg], o330[bg])
for name, de, tol in (("grade dE, static background (median)", de_bg, 4.0),
                      ("grade dE, across the split (median)", de_line, 4.0)):
    m = M.Metric(name, "dE", tol, "pixel", note=f"p90 {np.percentile(de, 90):.1f}; ungraded would be {np.median(de_none):.1f}")
    m.orig, m.rebuild = {0: 0.0}, {0: float(np.median(de))}
    match.add(m)
m = M.Metric("grade dE, static background (p90)", "dE", 8.0, "pixel")
m.orig, m.rebuild = {0: 0.0}, {0: float(np.percentile(de_bg, 90))}
match.add(m)

match.timing = {"fit": "entry back.out(1.7) f302->f307.5 | creep none f308->f319.5 | exit sine.in f320.75->f324.25 | grade hard-cuts off after f334"}
d = match.write(HERE / "match.json")
print(match.report())
