#!/usr/bin/env python3
"""Get a reference reel (or your own clip) into a session folder as a clean working copy.

    fetch.py <session_dir> --link <reel page url> [--frames] [--name reel]     tries every download route in order
    fetch.py <session_dir> --input <file|url> [--input <file|url> ...] [--frames] [--name clip]

--link tries, in order: (1) Apify, if you added your own Apify key, (2) yt-dlp, if installed,
(3) stops and asks you to download the video and drop the .mp4 in. Your Apify key is read from the
APIFY_TOKEN environment variable or from ~/.effect-cloner/config.json ("apify_token"). Never from this folder.

Inputs, any mix (the best resolution wins):
  - a local video file
  - a direct media URL (for example Apify's `downloadedVideo` and the reel's `videoUrl` CDN link;
    pass both, the CDN copy is often sharper but expires within hours, so fetch right away)
  - an instagram.com/reel/... page URL (falls back to yt-dlp)

Writes in <session_dir>:
  source/            the untouched downloads
  work/<name>.mp4    constant frame rate, standard color (Rec.709 SDR), yuv420p, H.264 CRF 12
  work/<name>-16k.wav mono 16 kHz audio for transcription and audio analysis
  frames/f00000.jpg  every frame, 0-based index = round(t * fps)   (only with --frames)
  source.json        probe of every input, which one was chosen, and the working copy's numbers
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

HLG_TO_SDR = (
    "zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,"
    "zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
)
PQ_TO_SDR = HLG_TO_SDR.replace("tin=arib-std-b67", "tin=smpte2084")


def download(url: str, dest_dir: Path, idx: int) -> Path:
    host = urllib.parse.urlparse(url).netloc
    if "instagram.com" in host:
        clean = url.split("?")[0]
        out = dest_dir / f"input{idx}-ytdlp.%(ext)s"
        C.run([C.tool("yt-dlp"), "-f", "bv*+ba/b", "--merge-output-format", "mp4", "-o", str(out), clean], capture_output=False)
        got = sorted(dest_dir.glob(f"input{idx}-ytdlp.*"))
        if not got:
            sys.exit("[fetch] yt-dlp gave no file. Use the Apify route or drop the .mp4 in.")
        return got[0]
    ext = Path(urllib.parse.urlparse(url).path).suffix or ".mp4"
    ext = ext if re.fullmatch(r"\.[A-Za-z0-9]{2,4}", ext) else ".mp4"
    dest = dest_dir / f"input{idx}{ext}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    return dest


APIFY_ACTOR = "apify~instagram-reel-scraper"


def apify_token() -> str | None:
    for k in ("APIFY_TOKEN", "CLAUDE_PLUGIN_OPTION_APIFY_TOKEN", "CLAUDE_PLUGIN_OPTION_apify_token"):
        if os.environ.get(k, "").strip():
            return os.environ[k].strip()
    return (C.config().get("apify_token") or "").strip() or None


def apify_urls(link: str, token: str) -> list[str]:
    """Run Apify's Instagram Reel Scraper on one reel and return its video links (best first)."""
    body = json.dumps({"username": [link], "resultsLimit": 1, "includeDownloadedVideo": True}).encode()
    req = urllib.request.Request(
        f"https://api.apify.com/v2/acts/{APIFY_ACTOR}/run-sync-get-dataset-items?timeout=240",
        data=body, method="POST",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=300) as r:
        items = json.loads(r.read().decode() or "[]")
    urls = []
    for it in items if isinstance(items, list) else []:
        for k in ("downloadedVideo", "videoUrl"):
            if isinstance(it.get(k), str) and it[k].startswith("http"):
                urls.append(it[k])
    return urls


def resolve_link(link: str, src_dir: Path) -> tuple[list[str], str]:
    """Turn a reel page link into inputs. Returns (inputs, route used)."""
    clean = link.split("?")[0]
    tok = apify_token()
    if tok:
        try:
            urls = apify_urls(clean, tok)
            if urls:
                return urls, "Apify (your key)"
            print("[fetch] Apify returned no video for that link. Trying the next route.")
        except Exception as e:  # noqa: BLE001
            msg = str(e).replace(tok, "***")
            print(f"[fetch] Apify didn't work ({msg}). Trying the next route.")
    else:
        print("[fetch] No Apify key added (that's fine). Trying a direct download.")
    has_ytdlp = shutil.which("yt-dlp") or any(Path(d, "yt-dlp").exists() for d in ("/opt/homebrew/bin", "/usr/local/bin"))
    if has_ytdlp:
        try:
            return [str(download(clean, src_dir, 0))], "direct download (yt-dlp)"
        except (SystemExit, Exception) as e:  # noqa: BLE001
            print(f"[fetch] Direct download didn't work: {e}")
    sys.exit("[fetch] I couldn't download that reel by myself. Download the video yourself "
             "(save it as an .mp4), drag it into this chat, and I'll use that file instead.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--input", action="append", default=[])
    ap.add_argument("--link", help="a reel page link: tries Apify (if you added a key), then yt-dlp")
    ap.add_argument("--name", default="clip")
    ap.add_argument("--frames", action="store_true", help="also dump every frame as JPEG")
    ap.add_argument("--fps", type=float, help="force the working frame rate (default: source rate, rounded)")
    a = ap.parse_args()

    ses = Path(a.session)
    (ses / "source").mkdir(parents=True, exist_ok=True)
    (ses / "work").mkdir(exist_ok=True)
    if a.link:
        got, route = resolve_link(a.link, ses / "source")
        print(f"[fetch] got the video by: {route}")
        a.input = got + a.input
    if not a.input:
        sys.exit("[fetch] give --link <reel link> or --input <file>")

    probes = []
    for i, inp in enumerate(a.input):
        p = Path(inp)
        if inp.startswith(("http://", "https://")):
            p = download(inp, ses / "source", i)
        elif not p.exists():
            sys.exit(f"[fetch] not found: {inp}")
        info = C.probe(p)
        info["input"] = inp.split("?")[0] if inp.startswith("http") else inp
        probes.append(info)
        print(f"[fetch] {Path(info['path']).name}: {info['width']}x{info['height']} {info['codec']} "
              f"{info['fps']:.3f} fps {info['frames']} frames {info['duration']:.2f}s "
              f"{'HDR ' + info['transfer'] if info['hdr'] else 'SDR'}{' VFR' if info['vfr'] else ''}")

    best = max(probes, key=lambda x: (x["width"] * x["height"], x["bytes"]))
    fps = a.fps or round(best["fps"]) or 30
    out = ses / "work" / f"{a.name}.mp4"

    vf = []
    if best["hdr"]:
        vf.append(HLG_TO_SDR if best["transfer"] == "arib-std-b67" else PQ_TO_SDR)
    else:
        vf.append("format=yuv420p")
    cmd = [C.tool("ffmpeg"), "-v", "error", "-y", "-i", best["path"], "-map", "0:v:0"]
    if best["audio"]:
        cmd += ["-map", "0:a:0", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-vf", ",".join(vf), "-fps_mode", "cfr", "-r", str(fps),
            "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-movflags", "+faststart", str(out)]
    C.run(cmd)
    work = C.probe(out)

    wav = ses / "work" / f"{a.name}-16k.wav"
    if best["audio"]:
        C.run([C.tool("ffmpeg"), "-v", "error", "-y", "-i", str(out), "-vn", "-ac", "1", "-ar", "16000", str(wav)])

    if a.frames:
        fdir = ses / "frames"
        fdir.mkdir(exist_ok=True)
        for old in fdir.glob("f*.jpg"):
            old.unlink()
        C.run([C.tool("ffmpeg"), "-v", "error", "-y", "-i", str(out), "-start_number", "0", "-q:v", "2",
               str(fdir / "f%05d.jpg")])
        work["frames_dumped"] = len(list(fdir.glob("f*.jpg")))

    C.write_json(ses / "source.json", {"inputs": probes, "chosen": best["path"], "work": work,
                                       "audio16k": str(wav) if best["audio"] else None})
    print(f"[fetch] working copy {out.name}: {work['width']}x{work['height']} {work['fps']:.0f} fps "
          f"{work['frames']} frames {work['duration']:.2f}s"
          + (f", {work.get('frames_dumped')} frames dumped" if a.frames else ""))


if __name__ == "__main__":
    main()
