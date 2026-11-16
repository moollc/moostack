#!/usr/bin/env python3
"""Pass 2: 15 s windows every 12 s, no VAD, over weak Pass 1 regions."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from common import (
    ModelBank,
    Segment,
    Word,
    all_words,
    build_prompt,
    dump_json,
    find_weak_regions,
    load_json,
    load_wav_f32,
    log,
    mean_prob,
    replace_span_words,
    segments_from_jsonable,
    segments_from_words,
    segments_to_jsonable,
    slice_audio,
    stitch_words,
    transcribe_array,
    windows_for_regions,
    words_in_span,
)

WIN = 15.0
HOP = 12.0


def transcribe_windows(
    audio,
    sr: int,
    model,
    prompt: str,
    windows: list[tuple[float, float]],
    *,
    source: str,
    temperature=None,
) -> list[list[Word]]:
    results: list[list[Word]] = []
    for i, (start, end) in enumerate(windows, 1):
        clip = slice_audio(audio, sr, start, end)
        log(f"{source}: window {i}/{len(windows)} {start:.1f}-{end:.1f}s")
        segs = transcribe_array(
            model,
            clip,
            prompt=prompt,
            source=source,
            vad=False,
            temperature=temperature,
            time_offset=start,
            beam_size=5,
        )
        results.append(all_words(segs))
    return results


def merge_pass2(
    pass1: list[Segment],
    window_words: list[list[Word]],
    regions: list[tuple[float, float]],
) -> list[Segment]:
    base = all_words(pass1)
    incoming = stitch_words(window_words)
    if not incoming:
        return pass1
    merged = list(base)
    for start, end in regions:
        old = words_in_span(merged, start, end)
        new = words_in_span(incoming, start, end)
        if not new:
            continue
        # Always fill an empty/sparse gap; otherwise keep the stronger reading.
        old_is_gap = len(old) == 0 or (len(new) > len(old) + 1 and mean_prob(old) < 0.6)
        if old_is_gap or mean_prob(new) >= mean_prob(old) - 0.03:
            merged = replace_span_words(merged, incoming, start, end)
    return segments_from_words(merged, source="pass2")


def run_pass2(
    audio,
    sr: int,
    model,
    prompt: str,
    pass1: list[Segment],
    *,
    force: bool = False,
) -> tuple[list[Segment], list[tuple[float, float]], list[tuple[float, float]]]:
    duration = len(audio) / sr
    regions = find_weak_regions(pass1, audio, sr, duration, force=force)
    windows = windows_for_regions(regions, duration, WIN, HOP) if regions else []
    log(f"pass2: {len(regions)} weak region(s), {len(windows)} window(s)")
    if not windows:
        return pass1, regions, windows
    window_words = transcribe_windows(audio, sr, model, prompt, windows, source="pass2")
    merged = merge_pass2(pass1, window_words, regions)
    return merged, regions, windows


def main() -> None:
    parser = argparse.ArgumentParser(description="Pass 2 overlapping windows over weak regions")
    parser.add_argument("--wav", required=True, type=Path)
    parser.add_argument("--pass1", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--prompt", default="")
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--model", default="large-v3")
    parser.add_argument("--force-multipass", action="store_true")
    args = parser.parse_args()

    audio, sr = load_wav_f32(args.wav)
    payload = load_json(args.pass1)
    pass1 = segments_from_jsonable(payload["segments"] if isinstance(payload, dict) else payload)
    bank = ModelBank(args.threads)
    t0 = time.time()
    merged, regions, windows = run_pass2(
        audio,
        sr,
        bank.get(args.model),
        build_prompt(args.prompt),
        pass1,
        force=args.force_multipass,
    )
    dump_json(
        args.output,
        {
            "source_wav": str(args.wav),
            "elapsed_sec": time.time() - t0,
            "weak_regions": regions,
            "windows": windows,
            "segments": segments_to_jsonable(merged),
        },
    )


if __name__ == "__main__":
    main()
