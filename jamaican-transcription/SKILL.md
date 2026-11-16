---
name: jamaican-transcription
description: >-
  Use when transcribing Jamaican English or Patois audio or video, including
  WhatsApp voice notes (.ogg) and common media formats (.mp4, .mov, .m4a,
  .wav), especially when the clip needs multi-pass Whisper accuracy and
  speaker detection or diarization.
---

# Jamaican transcription

Works with: either an agent with its own computer or an agent driving your desktop. Needs a local shell, Python and ffmpeg.

Transcribe Jamaican English and Patois audio or video (WhatsApp `.ogg` voice notes, `.mp4`, `.mov`, `.m4a`, `.wav`, `.aifc` and similar) with a three-pass `faster-whisper` pipeline (`large-v3` plus a `medium` cross-check) and neural speaker detection (Resemblyzer d-vectors, pitch/F0 analysis and mid-segment turn splitting).

A simpler one-pass CLI (`ja-transcribe`) is included for quick notes. Use `ja-transcribe-multi` for meetings, group chats or any clip where speaker labels or careful recovery of weak Patois matter.

## Setup

Run `install.sh` in this bundle once. It creates its own venv (`.venv` in the bundle, or `$MOOSTACK_VENV`) and does not touch any other Python environment. You need Python 3.12+ and ffmpeg.

The CLIs live in `scripts/`. Add that folder to `PATH`, or call them by full path. They look for a venv in this order: `$MOOSTACK_VENV`, `$JA_TRANSCRIBE_HOME/.venv`, then the bundle `.venv`.

Default data directory is `~/.moostack/jamaican-transcription` (`$JA_TRANSCRIBE_HOME`). Outputs, voiceprints and optional local model folders go there, not into the skill folder. Override with `$JA_TRANSCRIBE_OUTPUT`, `$JA_TRANSCRIBE_SPEAKERS`, `$JA_WHISPER_MODELS` or `$JA_WHISPER_LARGE_V3` / `$JA_WHISPER_MEDIUM`. Default timezone for transcript headers is `America/Jamaica` (`$JA_TRANSCRIBE_TZ`).

The pipeline runs on CPU (int8). On Apple Silicon that still works, but it does not use MPS or the Neural Engine.

## Steps

1. **Collect the files and their context.**
   - WhatsApp notes typically save as `WhatsApp Ptt YYYY-MM-DD at H.MM.SS AM|PM.ogg`. Record the chat, the bubble side (right/outgoing is the account holder, left/incoming is the other person) and, in groups, the sender header above the bubble. Bubble colours can vary with the chat theme.
   - When two notes were sent in the same minute, check the order in the chat; alphabetical filename sorting can put a follow-up clip first.
   - Download media from cloud storage to a local path before running the CLI.
2. **Check for an existing transcript** next to the file or in the output directory (`<stem>.transcript.md` and `.json`) before running anything. Do not retranscribe complete ones unless asked to force a rerun.
3. **Run the pipeline.**

   ```bash
   ja-transcribe-multi \
     --chat "Chat or project name" \
     --prompt "Extra proper nouns, names or project terms" \
     --speaker-hint "Sender from the bubble header" \
     --output-dir /path/to/output \
     /path/to/file1.ogg /path/to/video2.mp4
   ```

   Other flags: `--num-speakers N` (lock the speaker count), `--max-speakers N` (default 6), `--enroll "Name=/path/sample.wav"` (save a voiceprint), `--force-multipass` (Pass 2 and 3 over the whole file), `--skip-multipass` (Pass 1 plus diarization only), `--threads N` (default 8), `--force` (retranscribe even if a complete transcript already exists).

   For a quick one-pass read with no speaker labels:

   ```bash
   ja-transcribe /path/to/note.ogg
   ja-transcribe /path/to/note.ogg large-v3
   ```

4. **What the passes do** (for judging the output or running a pass by hand):
   - Pass 1: full file, `large-v3` int8, `language="en"`, `beam_size=5`, `condition_on_previous_text=False`, `word_timestamps=True`, light VAD (`threshold=0.2`, `min_silence_duration_ms=1500`, `speech_pad_ms=600`). Words under 0.40 probability are flagged `LOW:`. The prompt is seeded with Jamaican place names and common Patois words, plus whatever you pass in `--prompt`.
   - Pass 2: where Pass 1 has gaps, `avg_logprob < -0.50` or clusters of `LOW:` words, 15 s windows every 12 s with no VAD, to recover boundary words and soft Patois endings.
   - Pass 3: on stubborn spans (amounts, names, rapid Patois, phone noise), 9 s windows every 5 s at `temperature=0.0`, run with both `large-v3` and `medium`. Where they agree, use that reading; where they differ, show both.
   - If you ever need to run Whisper by hand, first convert to 16 kHz mono PCM: `ffmpeg -y -i in.ogg -ar 16000 -ac 1 -c:a pcm_s16le out.wav`.
5. **Reconcile and format honestly.**
   - Read `<stem>.transcript.md` and `.json`. Mark unrecoverable words `[unclear]`, low-confidence guesses `[word?]` (or `[word? or "other"]` when the models disagree) and non-speech gaps `[...]`.
   - Watch for common Whisper traps: "Edna Manley" heard as "Enna Mandi", "PEP classes" as "PE/prep classes", "Claude" as "cloud" and Patois particles (mi, fi, dem, unu, a go, nuh).
   - Check speaker labels against the diarization summary (clusters, median pitch, enrolled match score) and against content (self-introductions, or the speaker naming the group admin in the third person, which means someone else recorded it).
   - When relaying, quote with sender, chat and the note's date and time.
