#!/usr/bin/env python3
"""Orchestrator for the Jamaican multi-pass transcription + speaker diarization pipeline."""

from __future__ import annotations

import argparse
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Any, Optional

from common import (
    DEFAULT_OUTPUT_DIR,
    SPEAKERS_DIR,
    ModelBank,
    build_prompt,
    configure_threads,
    display_text,
    dump_json,
    existing_transcript_paths,
    format_clock,
    load_wav_f32,
    log,
    format_generated_at,
    is_complete_transcript,
    load_json,
    segments_to_jsonable,
    to_wav16,
)
from pass1_full import run_pass1
from pass2_windows import run_pass2
from pass3_gaps import run_pass3
from speaker_diarize import diarize, enroll_speaker, load_enrollments, parse_enroll_flag

AUDIO_EXTS = {".ogg", ".opus", ".mp3", ".mp4", ".mov", ".m4a", ".wav", ".aifc", ".aiff", ".flac", ".webm"}


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="ja-transcribe-multi",
        description=(
            "Multi-pass faster-whisper transcription for Jamaican English and Patois, "
            "with Resemblyzer speaker diarization. Does not replace ja-transcribe."
        ),
    )
    parser.add_argument("files", nargs="+", type=Path, help="Audio or video files to transcribe")
    parser.add_argument("--chat", default="", help="Chat or project name, written into the transcript header")
    parser.add_argument("--prompt", default="", help="Extra proper nouns, names or project terms")
    parser.add_argument("--speaker-hint", default="", dest="speaker_hint", help="Sender name from the bubble header")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Directory for .transcript.md and .transcript.json (default: {DEFAULT_OUTPUT_DIR})",
    )
    parser.add_argument("--num-speakers", type=int, default=None, help="Lock the speaker count")
    parser.add_argument("--max-speakers", type=int, default=6, help="Upper bound when estimating speakers (default: 6)")
    parser.add_argument(
        "--enroll",
        action="append",
        default=[],
        metavar="Name=/path.wav",
        help="Save a voiceprint and use it for labelling. May be repeated.",
    )
    parser.add_argument(
        "--force-multipass",
        action="store_true",
        help="Run Pass 2 and Pass 3 over the whole file, not only weak/stubborn spans",
    )
    parser.add_argument(
        "--skip-multipass",
        action="store_true",
        help="Pass 1 plus diarization only",
    )
    parser.add_argument("--threads", type=int, default=8, help="CPU threads for Whisper (default: 8)")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Retranscribe even if a complete .transcript.md/.json already exists",
    )
    args = parser.parse_args(argv)
    if args.force_multipass and args.skip_multipass:
        parser.error("--force-multipass and --skip-multipass cannot be used together")
    return args


def write_markdown(path: Path, doc: dict[str, Any]) -> None:
    speakers = (doc.get("diarization") or {}).get("speakers") or []
    lines: list[str] = []
    lines.append(f"# Transcript: {doc.get('filename') or Path(doc.get('source', '')).name}")
    lines.append("")
    if doc.get("chat"):
        lines.append(f"- Chat: {doc['chat']}")
    lines.append(f"- Source: `{doc.get('source')}`")
    lines.append(f"- Duration: {format_clock(doc.get('duration_sec') or 0)}")
    if doc.get("speaker_hint"):
        lines.append(f"- Speaker hint: {doc['speaker_hint']}")
    lines.append(f"- Generated: {doc.get('generated_at')}")
    lines.append(
        "- Models: large-v3 int8 (pass 1-3), medium int8 (pass 3 cross-check)"
        if not doc.get("skip_multipass")
        else "- Models: large-v3 int8 (pass 1 only; --skip-multipass)"
    )
    lines.append(f"- Speakers found: {doc.get('num_speakers')}")
    lines.append("")
    lines.append("## Speakers")
    lines.append("")
    if not speakers:
        lines.append("- No speaker clusters were produced.")
    for spk in speakers:
        pitch = spk.get("median_pitch_hz")
        pitch_s = "n/a" if pitch is None else f"{pitch:.0f} Hz"
        bits = [
            f"median pitch {pitch_s}",
            f"{spk.get('windows', 0)} embedding windows",
            f"{spk.get('duration_sec', 0)}s voiced",
        ]
        if spk.get("label_source") == "enrolled" and spk.get("enrolled_score") is not None:
            bits.append(f"enrolled match {spk['label']} ({spk['enrolled_score']:.2f})")
        elif spk.get("label_source") == "hint":
            bits.append("label from speaker hint (no enrolled match)")
        elif spk.get("enrolled_score") is not None:
            bits.append(f"best enrolled score {spk['enrolled_score']:.2f} (below threshold)")
        lines.append(f"- **{spk.get('label') or spk.get('id')}** ({spk.get('id')}): " + "; ".join(bits))
    lines.append("")
    lines.append("## Transcript")
    lines.append("")
    segments = doc.get("segments") or []
    cursor = 0.0
    for seg in segments:
        start = float(seg.get("start") or 0)
        end = float(seg.get("end") or start)
        if start - cursor >= 1.2:
            lines.append(f"**[{format_clock(cursor)}-{format_clock(start)}]** [...]")
            lines.append("")
        label = seg.get("speaker_label") or seg.get("speaker") or ""
        head = f"**[{format_clock(start)}-{format_clock(end)}]"
        if label:
            head += f" {label}"
        head += "**"
        lines.append(head)
        lines.append(seg.get("display_text") or seg.get("text") or "")
        lines.append("")
        cursor = max(cursor, end)
    duration = float(doc.get("duration_sec") or 0)
    if duration - cursor >= 1.2:
        lines.append(f"**[{format_clock(cursor)}-{format_clock(duration)}]** [...]")
        lines.append("")
    notes = doc.get("pass_notes") or {}
    lines.append("## Pass notes")
    lines.append("")
    lines.append(
        f"- Pass 1: {notes.get('pass1_segments', 0)} segments, "
        f"{notes.get('pass1_low_words', 0)} LOW: words, "
        f"{notes.get('weak_regions', 0)} weak regions ({notes.get('pass1_sec', 0):.1f}s)"
    )
    if doc.get("skip_multipass"):
        lines.append("- Pass 2 and 3 skipped (--skip-multipass)")
    else:
        lines.append(
            f"- Pass 2: {notes.get('pass2_windows', 0)} windows over weak regions "
            f"({notes.get('pass2_sec', 0):.1f}s)"
        )
        lines.append(
            f"- Pass 3: {notes.get('pass3_windows', 0)} windows over stubborn spans, "
            f"{notes.get('pass3_disagreements', 0)} disagreement(s) "
            f"({notes.get('pass3_sec', 0):.1f}s)"
        )
    lines.append(f"- Diarization: {notes.get('diarize_sec', 0):.1f}s")
    lines.append(f"- Total: {notes.get('total_sec', 0):.1f}s")
    if doc.get("disagreements"):
        lines.append("")
        lines.append("## Pass 3 disagreements")
        lines.append("")
        for item in doc["disagreements"]:
            lines.append(
                f"- [{format_clock(item['start'])}-{format_clock(item['end'])}] "
                f"large-v3: {item.get('large_v3')!r}; medium: {item.get('medium')!r}"
            )
    lines.append("")
    lines.append("## Diarization summary")
    lines.append("")
    dia = doc.get("diarization") or {}
    lines.append(f"- Method: {dia.get('method') or 'n/a'}")
    clustering = dia.get("clustering") or {}
    if clustering:
        method = clustering.get("method")
        lines.append(f"- Clustering: {method}")
        if clustering.get("mean_pairwise_cosine") is not None:
            lines.append(f"- Mean pairwise cosine: {clustering['mean_pairwise_cosine']}")
        if clustering.get("silhouette") is not None:
            lines.append(f"- Silhouette: {clustering['silhouette']}")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def process_file(
    source: Path,
    args: argparse.Namespace,
    bank: ModelBank,
    enrollments: list[dict],
    workdir: Path,
) -> dict[str, Any]:
    source = source.expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"file not found: {source}")
    output_dir = args.output_dir.expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = source.stem
    md_path = output_dir / f"{stem}.transcript.md"
    json_path = output_dir / f"{stem}.transcript.json"

    if is_complete_transcript(md_path, json_path):
        existing_doc = load_json(json_path)
        existing_source = str(existing_doc.get("source") or "").strip()
        same_source = False
        if existing_source:
            try:
                same_source = Path(existing_source).expanduser().resolve() == source
            except Exception:
                same_source = False
        if not same_source:
            raise FileExistsError(
                f"output collision for {source.name}: {md_path.name} and {json_path.name} "
                "already belong to a different source. Use a separate --output-dir or rename one input."
            )

    if not args.force:
        existing = existing_transcript_paths(source, output_dir)
        if existing:
            log(f"skip {source.name}: complete transcript already at {existing[0]}")
            return {"source": str(source), "skipped": True, "md": str(existing[0]), "json": str(existing[1])}

    wav_path = workdir / f"{stem}.16k.wav"
    log(f"convert {source.name} -> 16 kHz mono wav")
    to_wav16(source, wav_path)
    audio, sr = load_wav_f32(wav_path)
    duration = len(audio) / sr
    prompt = build_prompt(args.prompt)
    timings: dict[str, float] = {}
    t_all = time.time()

    log(f"pass1: large-v3 over {duration:.1f}s audio")
    t0 = time.time()
    pass1 = run_pass1(audio, sr, bank.get("large-v3"), prompt)
    timings["pass1_sec"] = time.time() - t0
    timings["pass1_segments"] = len(pass1)
    timings["pass1_low_words"] = sum(1 for s in pass1 for w in s.words if w.low)
    log(
        f"pass1 done: {len(pass1)} segments, {timings['pass1_low_words']} LOW: words, "
        f"{timings['pass1_sec']:.1f}s"
    )

    disagreements: list[dict] = []
    weak_regions: list = []
    stubborn: list = []
    pass2_windows: list = []
    pass3_windows: list = []
    skip = bool(args.skip_multipass)
    current = pass1
    if skip:
        timings["pass2_sec"] = 0.0
        timings["pass3_sec"] = 0.0
        log("skipping pass 2 and 3 (--skip-multipass)")
    else:
        t0 = time.time()
        current, weak_regions, pass2_windows = run_pass2(
            audio,
            sr,
            bank.get("large-v3"),
            prompt,
            current,
            force=args.force_multipass,
        )
        timings["pass2_sec"] = time.time() - t0
        timings["pass2_windows"] = len(pass2_windows)
        timings["weak_regions"] = len(weak_regions)
        t0 = time.time()
        current, stubborn, pass3_windows, disagreements = run_pass3(
            audio,
            sr,
            bank.get("large-v3"),
            bank.get("medium"),
            prompt,
            current,
            force=args.force_multipass,
        )
        timings["pass3_sec"] = time.time() - t0
        timings["pass3_windows"] = len(pass3_windows)
        timings["pass3_disagreements"] = len(disagreements)

    # Free whisper weights before loading the Resemblyzer encoder.
    bank.drop()
    t0 = time.time()
    log("diarize: Resemblyzer d-vectors + pyin")
    labeled, dia = diarize(
        audio,
        sr,
        current,
        num_speakers=args.num_speakers,
        max_speakers=args.max_speakers,
        enrollments=enrollments,
        speaker_hint=args.speaker_hint,
    )
    timings["diarize_sec"] = time.time() - t0
    timings["total_sec"] = time.time() - t_all

    generated = format_generated_at()
    payload = {
        "source": str(source),
        "filename": source.name,
        "stem": stem,
        "chat": args.chat,
        "speaker_hint": args.speaker_hint,
        "prompt": prompt,
        "duration_sec": duration,
        "generated_at": generated,
        "skip_multipass": skip,
        "force_multipass": bool(args.force_multipass),
        "models": {
            "pass1": "large-v3",
            "pass2": None if skip else "large-v3",
            "pass3_primary": None if skip else "large-v3",
            "pass3_secondary": None if skip else "medium",
            "compute_type": "int8",
        },
        "num_speakers": dia.get("num_speakers"),
        "weak_regions": weak_regions,
        "stubborn_spans": stubborn,
        "disagreements": disagreements,
        "pass_notes": timings,
        "diarization": dia,
        "segments": segments_to_jsonable(labeled),
    }
    # display_text is already in segments_to_jsonable via Segment.to_dict; keep a copy at top level too.
    for item, seg in zip(payload["segments"], labeled):
        item["display_text"] = display_text(seg)
    dump_json(json_path, payload)
    write_markdown(md_path, payload)
    log(f"wrote {md_path}")
    log(f"wrote {json_path}")
    log(
        f"done {source.name}: {timings['total_sec']:.1f}s total "
        f"(p1 {timings['pass1_sec']:.1f}s, p2 {timings.get('pass2_sec', 0):.1f}s, "
        f"p3 {timings.get('pass3_sec', 0):.1f}s, dia {timings['diarize_sec']:.1f}s)"
    )
    return {"source": str(source), "skipped": False, "md": str(md_path), "json": str(json_path), "timings": timings}


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    configure_threads(args.threads)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    SPEAKERS_DIR.mkdir(parents=True, exist_ok=True)

    enrollments_requested = []
    for item in args.enroll:
        enrollments_requested.append(parse_enroll_flag(item))
    for name, path in enrollments_requested:
        enroll_speaker(name, path, SPEAKERS_DIR)
    enrollments = load_enrollments(SPEAKERS_DIR)

    files = []
    for raw in args.files:
        path = Path(raw)
        if path.is_dir():
            files.extend(sorted(p for p in path.iterdir() if p.suffix.lower() in AUDIO_EXTS))
        else:
            files.append(path)
    if not files:
        log("no audio files to transcribe")
        return 2

    bank = ModelBank(args.threads)
    failures = 0
    with tempfile.TemporaryDirectory(prefix="ja-multi-") as tmp:
        workdir = Path(tmp)
        for path in files:
            try:
                process_file(path, args, bank, enrollments, workdir)
            except Exception as exc:
                failures += 1
                log(f"FAILED {path}: {exc}")
                traceback.print_exc()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
