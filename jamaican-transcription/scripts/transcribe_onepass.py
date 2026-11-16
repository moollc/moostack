#!/usr/bin/env python3
"""One-pass faster-whisper transcription for Jamaican English and Patois."""

from __future__ import annotations

import sys

from common import ModelBank, build_prompt, format_clock, transcribe_array, load_wav_f32


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in {"-h", "--help"}:
        print("Usage: transcribe_onepass.py <16k-mono-wav> [model]")
        print("Default model: medium. Input should already be 16 kHz mono PCM.")
        return 0 if argv and argv[0] in {"-h", "--help"} else 2
    wav_path = argv[0]
    model_name = argv[1] if len(argv) > 1 else "medium"
    audio, sr = load_wav_f32(wav_path)
    if sr != 16000:
        print(f"expected 16 kHz wav, got {sr}", file=sys.stderr)
        return 2
    bank = ModelBank(threads=8)
    model = bank.get(model_name)
    segments = transcribe_array(
        model,
        audio,
        prompt=build_prompt(),
        source="onepass",
        vad=True,
        beam_size=5,
    )
    for seg in segments:
        text = (seg.text or "").strip()
        if text:
            print(f"[{format_clock(seg.start)}-{format_clock(seg.end)}] {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
