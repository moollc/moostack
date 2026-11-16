#!/usr/bin/env python3
"""Pass 3: 9 s windows every 5 s at temperature=0, large-v3 and medium cross-check."""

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
    find_stubborn_spans,
    join_words,
    load_json,
    load_wav_f32,
    log,
    normalize_text,
    replace_span_words,
    segments_from_jsonable,
    segments_from_words,
    segments_to_jsonable,
    stitch_words,
    windows_for_regions,
    mean_prob,
    words_in_span,
)
from pass2_windows import transcribe_windows

WIN = 9.0
HOP = 5.0


def _span_text(words: list[Word]) -> str:
    return join_words(words).strip()


def merge_pass3(
    base_segments: list[Segment],
    large_words: list[Word],
    medium_words: list[Word],
    spans: list[tuple[float, float]],
) -> tuple[list[Segment], list[dict]]:
    """Reconcile Pass 3 without letting a long window-stitch overwrite good text.

    Where large-v3 and medium agree on a span, take that reading if it is at
    least as strong as what Pass 1/2 already had. Where they disagree, keep the
    stronger existing or large-v3 reading and attach the other as alt_text on
    the local segment only (not the whole stubborn region).
    """
    merged = all_words(base_segments)
    for start, end in spans:
        old = words_in_span(merged, start, end)
        large = words_in_span(large_words, start, end)
        medium = words_in_span(medium_words, start, end)
        if not large and not medium:
            continue
        large_text = _span_text(large)
        medium_text = _span_text(medium)
        agreed = bool(large and medium and normalize_text(large_text) == normalize_text(medium_text))
        if agreed:
            if not old or mean_prob(large) >= mean_prob(old) - 0.05:
                merged = replace_span_words(merged, large_words, start, end)
            continue
        # Disagreement or a single-model reading: only fill a hole, or replace
        # when the current words are clearly weaker.
        if not old and large:
            merged = replace_span_words(merged, large_words, start, end)
        elif not old and medium:
            merged = replace_span_words(merged, medium_words, start, end)
        elif old and large and mean_prob(old) < 0.35 and mean_prob(large) >= mean_prob(old) + 0.08:
            merged = replace_span_words(merged, large_words, start, end)

    segments = segments_from_words(merged, source="pass3")
    disagreements: list[dict] = []

    def _nwords(text: str) -> int:
        return len(normalize_text(text).split())

    for seg in segments:
        overlaps = [span for span in spans if seg.end > span[0] and seg.start < span[1]]
        if not overlaps:
            continue
        start = max(seg.start, min(s for s, _ in overlaps))
        end = min(seg.end, max(e for _, e in overlaps))
        overlap_dur = max(0.0, end - start)
        seg_dur = max(seg.end - seg.start, 1e-3)
        large = words_in_span(large_words, start, end)
        medium = words_in_span(medium_words, start, end)
        large_text = _span_text(large)
        medium_text = _span_text(medium)
        if not large_text or not medium_text:
            if overlap_dur >= 0.5 * seg_dur:
                if large_text and not medium_text:
                    seg.source = "pass3-large"
                elif medium_text and not large_text:
                    seg.source = "pass3-medium"
            continue
        if normalize_text(large_text) == normalize_text(medium_text):
            if overlap_dur >= 0.5 * seg_dur:
                seg.source = "pass3-agree"
            continue
        entry = {
            "start": round(start, 3),
            "end": round(end, 3),
            "large_v3": large_text,
            "medium": medium_text,
            "kept": seg.text,
        }
        # Only change the segment display when Pass 3 actually covers
        # this segment and both readings are substantial. A 3-word
        # window fragment must not wrap a 40-second paragraph.
        covers = overlap_dur >= min(4.0, 0.4 * seg_dur) and overlap_dur >= 0.35 * seg_dur
        both_long = _nwords(large_text) >= 4 and _nwords(medium_text) >= 4
        if covers and both_long:
            primary_norm = normalize_text(seg.text)
            if primary_norm == normalize_text(medium_text):
                alt = large_text
            else:
                alt = medium_text
                if primary_norm != normalize_text(large_text) and mean_prob(large) > mean_prob(seg.words) + 0.1:
                    seg.text = large_text
                    alt = medium_text
                    entry["kept"] = seg.text
            seg.source = "pass3-disagree"
            seg.alt_text = alt
        disagreements.append(entry)
    return segments, disagreements


def run_pass3(
    audio,
    sr: int,
    large_model,
    medium_model,
    prompt: str,
    segments: list[Segment],
    *,
    force: bool = False,
) -> tuple[list[Segment], list[tuple[float, float]], list[tuple[float, float]], list[dict]]:
    duration = len(audio) / sr
    spans = find_stubborn_spans(segments, audio, sr, duration, force=force)
    windows = windows_for_regions(spans, duration, WIN, HOP) if spans else []
    log(f"pass3: {len(spans)} stubborn span(s), {len(windows)} window(s)")
    if not windows:
        return segments, spans, windows, []
    large_lists = transcribe_windows(
        audio, sr, large_model, prompt, windows, source="pass3-large", temperature=0.0
    )
    medium_lists = transcribe_windows(
        audio, sr, medium_model, prompt, windows, source="pass3-medium", temperature=0.0
    )
    large_words = stitch_words(large_lists)
    medium_words = stitch_words(medium_lists)
    merged, disagreements = merge_pass3(segments, large_words, medium_words, spans)
    log(f"pass3: {len(disagreements)} disagreement(s)")
    return merged, spans, windows, disagreements


def main() -> None:
    parser = argparse.ArgumentParser(description="Pass 3 large-v3 + medium stubborn-span check")
    parser.add_argument("--wav", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--prompt", default="")
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--force-multipass", action="store_true")
    args = parser.parse_args()

    audio, sr = load_wav_f32(args.wav)
    payload = load_json(args.input)
    incoming = segments_from_jsonable(payload["segments"] if isinstance(payload, dict) else payload)
    bank = ModelBank(args.threads)
    prompt = build_prompt(args.prompt)
    t0 = time.time()
    merged, spans, windows, disagreements = run_pass3(
        audio,
        sr,
        bank.get("large-v3"),
        bank.get("medium"),
        prompt,
        incoming,
        force=args.force_multipass,
    )
    dump_json(
        args.output,
        {
            "source_wav": str(args.wav),
            "elapsed_sec": time.time() - t0,
            "stubborn_spans": spans,
            "windows": windows,
            "disagreements": disagreements,
            "segments": segments_to_jsonable(merged),
        },
    )


if __name__ == "__main__":
    main()
