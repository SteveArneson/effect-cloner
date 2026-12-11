"""Shared helpers for effect-cloner scripts. Standard library only, so every script can import it."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent          # the engine folder inside the plugin (code only)
SCRIPTS = SKILL_DIR / "scripts"
TEMPLATES = SKILL_DIR / "templates"
# Tools home: the private Python, downloaded models and settings. Lives outside the plugin so updates keep it.
HOME = Path(os.environ.get("EFFECT_CLONER_HOME") or Path.home() / ".effect-cloner").expanduser()
VENV = HOME / "venv"
MODELS = HOME / "models"
CONFIG = HOME / "config.json"


def config() -> dict:
    try:
        return json.loads(CONFIG.read_text())
    except (OSError, ValueError):
        return {}


def save_config(**kw) -> dict:
    cfg = config()
    cfg.update({k: v for k, v in kw.items() if v is not None})
    HOME.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(cfg, indent=1))
    try:
        CONFIG.chmod(0o600)
    except OSError:
        pass
    return cfg


def workspace() -> Path | None:
    """The user's workspace folder: the current folder if it holds effect-library/, else the one setup saved."""
    if Path("effect-library").is_dir():
        return Path.cwd()
    w = os.environ.get("EFFECT_WORKSPACE") or config().get("workspace")
    return Path(w).expanduser() if w and Path(w).expanduser().is_dir() else None


def tool(name: str) -> str:
    """Find a CLI tool, checking ~/.local/bin and Homebrew too (non-login shells often miss them)."""
    extra = [Path.home() / ".local/bin", Path("/opt/homebrew/bin"), Path("/usr/local/bin")]
    found = shutil.which(name)
    if found:
        return found
    for d in extra:
        p = d / name
        if p.exists():
            return str(p)
    sys.exit(f"[effect-cloner] missing tool: {name}. Run /effects-setup to see how to install it.")


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    kw.setdefault("check", True)
    kw.setdefault("capture_output", True)
    kw.setdefault("text", True)
    return subprocess.run(cmd, **kw)


def probe(path: str | Path) -> dict:
    """Return a compact description of a media file: size, fps, frames, color, duration, audio."""
    out = run([tool("ffprobe"), "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)]).stdout
    j = json.loads(out)
    v = next((s for s in j["streams"] if s.get("codec_type") == "video"), None)
    a = next((s for s in j["streams"] if s.get("codec_type") == "audio"), None)
    if v is None:
        sys.exit(f"[effect-cloner] no video stream in {path}")
    rate = Fraction(v.get("r_frame_rate", "30/1"))
    avg = Fraction(v.get("avg_frame_rate", "0/1")) if v.get("avg_frame_rate", "0/0") != "0/0" else rate
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    w, h = int(v["width"]), int(v["height"])
    if abs(rot) in (90, 270):
        w, h = h, w
    dur = float(j["format"].get("duration", v.get("duration", 0)))
    return {
        "path": str(path),
        "codec": v.get("codec_name"),
        "width": w,
        "height": h,
        "rotation": rot,
        "fps": float(rate),
        "avg_fps": float(avg),
        "vfr": abs(float(rate) - float(avg)) > 0.01,
        "frames": int(v.get("nb_frames") or round(dur * float(rate))),
        "pix_fmt": v.get("pix_fmt"),
        "transfer": v.get("color_transfer"),
        "primaries": v.get("color_primaries"),
        "hdr": v.get("color_transfer") in ("arib-std-b67", "smpte2084"),
        "duration": dur,
        "audio": bool(a),
        "bytes": int(j["format"].get("size", 0)),
    }


def venv_python() -> str:
    """The private Python (made by doctor.sh in the tools home)."""
    p = VENV / "bin/python"
    if not p.exists():
        sys.exit("[effect-cloner] the private Python isn't set up yet. Run /effects-setup")
    return str(p)


def use_venv() -> None:
    """Re-run the calling script inside the private venv if we're not already in it."""
    if Path(sys.prefix).resolve() != VENV.resolve():
        py = venv_python()
        os.execv(py, [py, *sys.argv])


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1))


def read_json(path: Path):
    return json.loads(Path(path).read_text())


def frame_of(t: float, fps: float) -> int:
    """Frame index (0-based) shown at time t. Always compare whole frames, never rounded seconds."""
    return int(round(t * fps))


def tc(frame: int, fps: float) -> str:
    """'f212 · 7.07s' style label."""
    return f"f{frame} · {frame / fps:.2f}s"


def whisper_model() -> str | None:
    cands = [os.environ.get("WHISPER_MODEL", "")]
    for base in [MODELS, Path.home() / ".cache/hyperframes/whisper/models", Path.home() / ".cache/whisper"]:
        for name in ["ggml-small.en.bin", "ggml-base.en.bin", "ggml-small.bin", "ggml-medium.en.bin"]:
            cands.append(str(base / name))
    return next((c for c in cands if c and Path(c).exists()), None)
