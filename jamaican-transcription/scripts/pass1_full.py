#!/usr/bin/env python3
"""Pass 1: full-file large-v3 transcription with light VAD and LOW: word flags."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from common import (
    ModelBank,
    Segment,
    build_prompt,
    dump_json,
    load_wav_f32,
    log,
    segments_to_jsonable,
    transcribe_array,
)


def run_pass1(
    audio,
    sr: int,
    model,
    prompt: str,
) -> list[Segment]:
    if sr != 16000:
        raise ValueError(f"Pass 1 expects 16 kHz audio, got {sr}")
    return transcribe_array(
        model,
        audio,
        prompt=prompt,
        source="pass1",
        vad=True,
        beam_size=5,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Pass 1 full-file large-v3 transcription")
    parser.add_argument("--wav", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--prompt", default="")
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--model", default="large-v3")
    args = parser.parse_args()

    audio, sr = load_wav_f32(args.wav)
    bank = ModelBank(args.threads)
    model = bank.get(args.model)
    prompt = build_prompt(args.prompt)
    t0 = time.time()
    segments = run_pass1(audio, sr, model, prompt)
    log(f"pass1: {len(segments)} segments in {time.time() - t0:.1f}s")
    low = sum(1 for s in segments for w in s.words if w.low)
    dump_json(
        args.output,
        {
            "source_wav": str(args.wav),
            "model": args.model,
            "prompt": prompt,
            "duration": len(audio) / sr,
            "elapsed_sec": time.time() - t0,
            "low_words": low,
            "segments": segments_to_jsonable(segments),
        },
    )


if __name__ == "__main__":
    main()
