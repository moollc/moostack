#!/usr/bin/env bash
# Create a dedicated venv for this bundle. Never writes into any other venv.
set -euo pipefail

BUNDLE="$(cd "$(dirname "$0")" && pwd)"

if [[ -n "${MOOSTACK_VENV:-}" ]]; then
  VENV="$MOOSTACK_VENV"
else
  VENV="${BUNDLE}/.venv"
fi

# Refuse to install into a directory that looks like someone else's environment.
case "$VENV" in
  *\.venv-whisper*|*venv-whisper*|*\.venv-ja-multi*|*venv-ja-multi*)
    printf 'install.sh: refusing to use %s (looks like a different project venv).\n' "$VENV" >&2
    printf 'Set MOOSTACK_VENV to a new directory, or run this script as-is so it uses %s/.venv.\n' "$BUNDLE" >&2
    exit 1
    ;;
esac

if ! command -v python3 >/dev/null 2>&1; then
  printf 'install.sh: python3 is required.\n' >&2
  exit 1
fi

if ! command -v ffmpeg >/dev/null 2>&1; then
  printf 'install.sh: ffmpeg is required. On macOS: brew install ffmpeg. On Debian/Ubuntu: sudo apt install ffmpeg.\n' >&2
  exit 1
fi

py_ver="$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' || {
  printf 'install.sh: Python 3.10 or newer is required (found %s).\n' "$py_ver" >&2
  exit 1
}

printf 'Creating venv at %s\n' "$VENV"
python3 -m venv "$VENV"
# shellcheck disable=SC1091
source "$VENV/bin/activate"
python -m pip install --upgrade pip wheel

os="$(uname -s)"
if [[ "$os" == "Linux" ]]; then
  printf 'Installing CPU torch from the official CPU wheel index (avoids a CUDA wheel).\n'
  python -m pip install "torch==2.15.0" --index-url https://download.pytorch.org/whl/cpu
else
  # macOS (Intel and Apple Silicon): default PyPI torch wheels are CPU/MPS, not CUDA.
  printf 'Installing torch from PyPI (CPU / Apple Silicon).\n'
  python -m pip install "torch==2.15.0"
fi

python -m pip install "webrtcvad-wheels==2.0.14.post1"
python -m pip install "faster-whisper==1.2.1" "librosa==1.0.1" "scikit-learn==1.9.1" "soundfile==0.14.0" numpy
# --no-deps: resemblyzer otherwise tries to build the unmaintained webrtcvad package.
python -m pip install --no-deps "resemblyzer==0.1.4"

mkdir -p "${JA_TRANSCRIBE_HOME:-$HOME/.moostack/jamaican-transcription}/output"
mkdir -p "${JA_TRANSCRIBE_HOME:-$HOME/.moostack/jamaican-transcription}/speakers"
mkdir -p "${JA_TRANSCRIBE_HOME:-$HOME/.moostack/jamaican-transcription}/models"

cat <<HINT

Installed. To use the CLIs:

  export PATH="$BUNDLE/scripts:\$PATH"
  ja-transcribe --help
  ja-transcribe-multi --help

Or call them by full path. The wrappers look for a venv in this order:
  \$MOOSTACK_VENV, \$JA_TRANSCRIBE_HOME/.venv, $BUNDLE/.venv

First multi-pass run downloads the large-v3 and medium faster-whisper
weights unless you already have them cached, or you place them under
\$JA_WHISPER_MODELS or \$JA_TRANSCRIBE_HOME/models as
faster-whisper-large-v3 and faster-whisper-medium (each with model.bin).

On Apple Silicon the pipeline still runs on CPU (int8 CTranslate2), not
the Neural Engine or MPS. That is slower than a metal build would be,
but it is the supported path.

HINT
