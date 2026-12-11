#!/usr/bin/env bash
# Effect Cloner setup check. Checks every tool, sets up the private Python, downloads the models,
# and renders a one-second test. Safe to run again and again. Mac (Apple silicon or Intel).
#
#   doctor.sh              check, and set up everything that needs no permission
#   doctor.sh --install    also install missing apps with Homebrew (only if Homebrew is already installed)
#   doctor.sh --quick      skip the test render
#
# Everything it downloads goes in ~/.effect-cloner (or $EFFECT_CLONER_HOME), never in the plugin folder.
set -u
ENGINE="$(cd "$(dirname "$0")" && pwd)"
HOME_DIR="${EFFECT_CLONER_HOME:-$HOME/.effect-cloner}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
HF_VERSION="0.10.33"
CUTOUT_URL="https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite"
WHISPER_URL="https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.en.bin"
INSTALL=0; QUICK=0
for a in "$@"; do
  case "$a" in --install) INSTALL=1 ;; --quick) QUICK=1 ;; esac
done

ok=0; bad=0; todo=()
pass() { echo "  ok       $1"; ok=$((ok+1)); }
fail() { echo "  MISSING  $1"; echo "           fix: $2"; bad=$((bad+1)); todo+=("$2"); }
note() { echo "  note     $1"; }
have() { command -v "$1" >/dev/null 2>&1; }

mkdir -p "$HOME_DIR/models"
echo "Effect Cloner setup check"
echo "  tools home: $HOME_DIR"

# ---- apps ---------------------------------------------------------------
BREW_PKGS=()
have ffmpeg      || BREW_PKGS+=(ffmpeg)
have node        || BREW_PKGS+=(node)
have uv          || BREW_PKGS+=(uv)
have whisper-cli || BREW_PKGS+=(whisper-cpp)
have yt-dlp      || BREW_PKGS+=(yt-dlp)
if [ ${#BREW_PKGS[@]} -gt 0 ] && [ $INSTALL -eq 1 ]; then
  if have brew; then
    echo "Installing with Homebrew: ${BREW_PKGS[*]} (a few minutes the first time)"
    brew install "${BREW_PKGS[@]}" >/dev/null 2>&1 || brew install "${BREW_PKGS[@]}"
    hash -r
  else
    note "Homebrew isn't installed, so I can't install apps for you. See the fix lines below."
  fi
fi

echo "Apps"
if have brew; then pass "Homebrew"; else
  [ ${#BREW_PKGS[@]} -gt 0 ] && fail "Homebrew (installs the other apps)" \
    'open Terminal, paste: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"  then follow its last 2 lines'
fi
have ffmpeg  && pass "ffmpeg $(ffmpeg -version | head -1 | awk '{print $3}')" || fail ffmpeg "brew install ffmpeg"
if have ffmpeg; then
  ffmpeg -hide_banner -encoders 2>/dev/null | grep -q libvpx-vp9 && pass "ffmpeg can make see-through video (VP9)" \
    || fail "ffmpeg VP9 (needed for person cutouts)" "brew reinstall ffmpeg"
fi
if have node; then
  NODE_MAJOR=$(node -v | sed 's/v//' | cut -d. -f1)
  [ "$NODE_MAJOR" -ge 22 ] 2>/dev/null && pass "node $(node -v)" || fail "node 22 or newer (you have $(node -v))" "brew upgrade node"
else
  fail node "brew install node"
fi
have uv          && pass "uv $(uv --version | awk '{print $2}')" || fail "uv (sets up Python for you)" "brew install uv"
have whisper-cli && pass "whisper-cli (finds when each word is said)" || fail whisper-cli "brew install whisper-cpp"
have yt-dlp      && pass "yt-dlp (downloads reels without Apify)" || note "yt-dlp not found. Optional, but without it (and without Apify) you'll drop .mp4 files in by hand. Fix: brew install yt-dlp"

# ---- private Python ---------------------------------------------------------
echo "Private Python"
PY="$HOME_DIR/venv/bin/python"
if have uv; then
  if [ ! -x "$PY" ]; then
    echo "  setting up (1 to 3 minutes the first time)..."
    uv venv --quiet --python 3.12 "$HOME_DIR/venv" >/dev/null 2>&1 || uv venv --quiet --python 3.13 "$HOME_DIR/venv" >/dev/null 2>&1
  fi
  if [ -x "$PY" ]; then
    "$PY" -c "import numpy, cv2, PIL, skimage, scipy, mediapipe" 2>/dev/null \
      || uv pip install --quiet --python "$PY" numpy opencv-python-headless pillow scikit-image scipy mediapipe >/dev/null 2>&1
    "$PY" -c "import numpy, cv2, PIL, skimage, scipy, mediapipe" 2>/dev/null \
      && pass "Python $("$PY" -V | awk '{print $2}') with its picture and video tools" \
      || fail "Python packages" "uv pip install --python \"$PY\" numpy opencv-python-headless pillow scikit-image scipy mediapipe"
  else
    fail "private Python" "uv venv --python 3.12 \"$HOME_DIR/venv\""
  fi
else
  note "private Python waits for uv"
fi

# ---- models -------------------------------------------------------------------
echo "Models (downloaded once)"
M="$HOME_DIR/models/selfie_multiclass_256x256.tflite"
[ -s "$M" ] || curl -sSfL -o "$M" "$CUTOUT_URL" 2>/dev/null
[ -s "$M" ] && pass "person cutout model (MediaPipe, Apache 2.0)" || fail "person cutout model" "curl -L -o \"$M\" $CUTOUT_URL"
W=""
for c in "${WHISPER_MODEL:-}" "$HOME_DIR/models/ggml-small.en.bin" "$HOME_DIR/models/ggml-base.en.bin" \
         "$HOME/.cache/hyperframes/whisper/models/ggml-small.en.bin" "$HOME/.cache/whisper/ggml-small.en.bin" "$HOME/.cache/whisper/ggml-base.en.bin"; do
  [ -n "$c" ] && [ -s "$c" ] && { W="$c"; break; }
done
if [ -z "$W" ]; then
  echo "  downloading the speech model (about 150 MB)..."
  curl -sSfL -o "$HOME_DIR/models/ggml-base.en.bin.part" "$WHISPER_URL" 2>/dev/null \
    && mv "$HOME_DIR/models/ggml-base.en.bin.part" "$HOME_DIR/models/ggml-base.en.bin" && W="$HOME_DIR/models/ggml-base.en.bin"
fi
[ -n "$W" ] && pass "speech model $(basename "$W") (whisper.cpp, MIT)" || fail "speech model" "curl -L -o \"$HOME_DIR/models/ggml-base.en.bin\" $WHISPER_URL"

# ---- renderer -----------------------------------------------------------------
echo "Video renderer"
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1
if have npx; then
  V=$(npx -y "hyperframes@$HF_VERSION" --version 2>/dev/null | tail -1)
  [ -n "$V" ] && pass "HyperFrames $V (Apache 2.0)" || fail "HyperFrames" "npx -y hyperframes@$HF_VERSION --version   (needs internet the first time)"
else
  note "renderer waits for node"
fi

if [ $QUICK -eq 0 ] && [ $bad -eq 0 ]; then
  T="$(mktemp -d)"
  mkdir -p "$T/fx/hello"
  cat > "$T/fx/hello/effect.json" <<'EOF'
{"id":"hello","name":"hello","what":"test","version":1,"status":"draft","recipe":"overlay","tags":[],"fps":30,"duration_s":1,"needs":[],"params":{},"brand_slots":[],"source":{}}
EOF
  cat > "$T/fx/hello/fragment.html" <<'EOF'
<div id="{{UID}}-box" class="clip" data-start="{{AT}}" data-duration="{{DUR}}" data-track-index="{{TRACK0}}" style="position:absolute;left:40%;top:40%;width:20%;height:20%;background:var(--brand-accent,#ff5a36)"></div>
<script>FX.effect('{{UID}}', {{AT}}, {{PARAMS_JSON}}, function (tl, P, U) { tl.fromTo(U.$('box'), {scale: 0}, {scale: 1, duration: 0.5, ease: 'back.out(1.7)'}, 0); });</script>
EOF
  echo '{"out":"hello.mp4","width":360,"height":640,"plate":{"test":"gray","duration":1},"effects":[{"effect":"fx/hello","at":0}],"quality":"draft"}' > "$T/job.json"
  echo "Test render (about 20 seconds)"
  if "$PY" "$ENGINE/scripts/render.py" "$T/job.json" >"$T/render.log" 2>&1 && [ -s "$T/hello.mp4" ]; then
    pass "test render worked"
  else
    fail "test render" "read the error in $T/render.log"
  fi
fi

echo
if [ $bad -eq 0 ]; then
  echo "RESULT: all good ($ok checks)."
else
  echo "RESULT: $bad thing(s) to fix:"
  for t in "${todo[@]}"; do echo "  - $t"; done
  echo "Then run setup again."
fi
[ $bad -eq 0 ]
