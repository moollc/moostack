# Jamaican transcription

Works with: either an agent with its own computer or an agent driving your desktop. Needs a local shell, Python and ffmpeg.

Three-pass `faster-whisper` transcription for Jamaican English and Patois, plus Resemblyzer d-vector speaker diarization and librosa pyin pitch. A one-pass CLI is included for quick notes.

This bundle is meant to run on a normal Mac or Linux machine. Paths are configurable. Nothing in the scripts assumes a particular host layout.

## What you get

- `ja-transcribe`: one-pass transcription (default model `medium`). Prints timestamped lines.
- `ja-transcribe-multi`: three passes (`large-v3`, then windowed repair, then a `medium` cross-check) and speaker labels. Writes `<stem>.transcript.md` and `<stem>.transcript.json`.
- `SKILL.md`: the agent-facing workflow (how to collect context, when to rerun, how to mark uncertainty).

## Requirements

- Python 3.12 or newer (the pinned `librosa==1.0.1` requires Python 3.12+)
- ffmpeg on your `PATH` (macOS: `brew install ffmpeg`; Debian/Ubuntu: `sudo apt install ffmpeg`)
- On Windows, install ffmpeg with `winget install FFmpeg` or `choco install ffmpeg`. WSL is recommended; this bundle is not a native Windows port.
- Several gigabytes of disk for the Whisper weights on first run (`large-v3` and `medium`)
- CPU is supported. Runtime varies by CPU, clip length and model; a public performance benchmark is TBC.

### Apple Silicon

The pipeline uses CTranslate2 int8 on CPU. That works on Apple Silicon, but it does not use MPS or the Neural Engine. Install ffmpeg with Homebrew. Let `install.sh` pull torch from PyPI (those wheels are CPU/MPS, not CUDA).

## Install

From this folder:

```bash
./install.sh
export PATH="$PWD/scripts:$PATH"
```

`install.sh` creates a dedicated venv at `./.venv`, or at `$MOOSTACK_VENV` if you set that. It will not install into another project's environment. To keep the venv out of the bundle directory:

```bash
export MOOSTACK_VENV="$HOME/.moostack/venv"
./install.sh
```

Data (transcripts, voiceprints, optional local models) defaults to `~/.moostack/jamaican-transcription`. Override with `$JA_TRANSCRIBE_HOME`.

## Usage

```bash
# Quick one-pass (stdout)
ja-transcribe path/to/note.ogg
ja-transcribe path/to/note.ogg large-v3

# Meetings, group chats, or careful recovery
ja-transcribe-multi \
  --chat "Project standup" \
  --prompt "Extra proper nouns, names or project terms" \
  --speaker-hint "Name from the message header" \
  --output-dir ./transcripts \
  path/to/file1.ogg path/to/video2.mp4
```

Other flags for `ja-transcribe-multi`: `--num-speakers N`, `--max-speakers N` (default 6), `--enroll Name=/path/sample.wav`, `--force-multipass`, `--skip-multipass`, `--threads N` (default 8), `--force` (retranscribe even if a complete transcript already exists).

If `--output-dir` is omitted, files go to `$JA_TRANSCRIBE_OUTPUT` or `$JA_TRANSCRIBE_HOME/output`.

## Passes

1. Full file, `large-v3` int8, light VAD, word timestamps, `LOW:` flag when word probability is under 0.40.
2. 15 s windows every 12 s, no VAD, over gaps, `avg_logprob < -0.5`, or clusters of `LOW:` words.
3. 9 s windows every 5 s at `temperature=0`, `large-v3` and `medium`. Agreement is kept; disagreements are shown as `[large? or "medium"]`.

Audio is converted to 16 kHz mono PCM first.

The default Whisper prompt includes common Patois particles and Jamaican place names. Add project-specific names with `--prompt`. Use the real names and details the transcription needs for local work. If you publish or share the prompt itself, remove someone else's private details first.

## Environment variables

| Variable | Default | Role |
|---|---|---|
| `JA_TRANSCRIBE_HOME` | `~/.moostack/jamaican-transcription` | Data root |
| `JA_TRANSCRIBE_OUTPUT` | `$JA_TRANSCRIBE_HOME/output` | Transcript output |
| `JA_TRANSCRIBE_SPEAKERS` | `$JA_TRANSCRIBE_HOME/speakers` | Voiceprints |
| `JA_TRANSCRIBE_TZ` | `America/Jamaica` | Timestamps in transcript headers |
| `JA_WHISPER_MODELS` | `$JA_TRANSCRIBE_HOME/models` | Local model directories |
| `JA_WHISPER_LARGE_V3` / `JA_WHISPER_MEDIUM` | (unset) | Exact directory for that model (must contain `model.bin`) |
| `MOOSTACK_VENV` | `<bundle>/.venv` | Python environment used by the CLIs |

Place a downloaded model at `$JA_WHISPER_MODELS/faster-whisper-large-v3/` (with `model.bin`) to skip a Hub download.

## Layout

```
jamaican-transcription/
  SKILL.md
  README.md
  install.sh
  requirements.txt
  scripts/
    ja-transcribe
    ja-transcribe-multi
    transcribe_onepass.py
    transcribe_pipeline.py
    pass1_full.py
    pass2_windows.py
    pass3_gaps.py
    speaker_diarize.py
    common.py
```
