#!/usr/bin/env python3
"""Speaker diarization with Resemblyzer d-vectors, librosa pyin pitch, and mid-segment splits."""

from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path
from typing import Any, Optional

import numpy as np

from common import (
    SPEAKERS_DIR,
    Segment,
    all_words,
    dump_json,
    load_json,
    load_wav_f32,
    log,
    rms,
    segments_from_jsonable,
    segments_from_words,
    segments_to_jsonable,
    to_wav16,
)

ENERGY_THRESH = 0.010
ENROLL_MATCH_MIN = 0.72
TURN_MIN = 0.60


def safe_name(name: str) -> str:
    cleaned = re.sub(r"[^\w.\-]+", "_", name.strip(), flags=re.UNICODE)
    return cleaned.strip("._") or "speaker"


def speakers_dir(path: Optional[Path] = None) -> Path:
    target = Path(path) if path else SPEAKERS_DIR
    target.mkdir(parents=True, exist_ok=True)
    return target


def _encoder(device: str = "cpu"):
    from resemblyzer import VoiceEncoder

    return VoiceEncoder(device=device)


def _normalize_wav(audio: np.ndarray) -> np.ndarray:
    from resemblyzer.audio import normalize_volume
    from resemblyzer.hparams import audio_norm_target_dBFS

    wav = np.asarray(audio, dtype=np.float32)
    return normalize_volume(wav, audio_norm_target_dBFS, increase_only=True)


def embed_wav(encoder, audio: np.ndarray) -> np.ndarray:
    from resemblyzer import preprocess_wav

    # Enrollment can use VAD trimming; timeline alignment is not required.
    wav = preprocess_wav(np.asarray(audio, dtype=np.float32), source_sr=16000)
    if wav.size == 0:
        wav = _normalize_wav(audio)
    emb = encoder.embed_utterance(wav)
    return emb / max(np.linalg.norm(emb), 1e-8)


def enroll_speaker(name: str, wav_path: Path, directory: Optional[Path] = None) -> Path:
    directory = speakers_dir(directory)
    src = Path(wav_path)
    if not src.is_file():
        raise FileNotFoundError(f"enrollment wav not found: {src}")
    if src.suffix.lower() != ".wav":
        tmp = directory / f".enroll_{safe_name(name)}.wav"
        to_wav16(src, tmp)
        audio, sr = load_wav_f32(tmp)
        tmp.unlink(missing_ok=True)
    else:
        audio, sr = load_wav_f32(src)
        if sr != 16000:
            tmp = directory / f".enroll_{safe_name(name)}.wav"
            to_wav16(src, tmp)
            audio, sr = load_wav_f32(tmp)
            tmp.unlink(missing_ok=True)
    encoder = _encoder()
    emb = embed_wav(encoder, audio)
    out = directory / f"{safe_name(name)}.npy"
    meta = directory / f"{safe_name(name)}.json"
    np.save(out, emb.astype(np.float32))
    meta.write_text(
        json.dumps({"name": name, "source": str(src), "vector": str(out.name)}, indent=2) + "\n",
        encoding="utf-8",
    )
    log(f"enrolled voiceprint {name!r} -> {out}")
    return out


def load_enrollments(directory: Optional[Path] = None) -> list[dict[str, Any]]:
    directory = speakers_dir(directory)
    found: list[dict[str, Any]] = []
    for npy in sorted(directory.glob("*.npy")):
        if npy.name.startswith("."):
            continue
        vector = np.load(npy)
        vector = vector / max(np.linalg.norm(vector), 1e-8)
        name = npy.stem
        meta = npy.with_suffix(".json")
        if meta.is_file():
            try:
                name = json.loads(meta.read_text(encoding="utf-8")).get("name") or name
            except Exception:
                pass
        found.append({"name": name, "path": str(npy), "embedding": vector.astype(np.float32)})
    return found


def parse_enroll_flag(value: str) -> tuple[str, Path]:
    if "=" not in value:
        raise ValueError(f"--enroll must be Name=/path/to.wav, got {value!r}")
    name, path = value.split("=", 1)
    name = name.strip()
    path = path.strip()
    if not name or not path:
        raise ValueError(f"--enroll must be Name=/path/to.wav, got {value!r}")
    return name, Path(path)


def _partial_windows(audio: np.ndarray, sr: int, encoder) -> list[dict[str, Any]]:
    wav = _normalize_wav(audio)
    _utt, partials, slices = encoder.embed_utterance(wav, return_partials=True, rate=1.3)
    windows: list[dict[str, Any]] = []
    for emb, sl in zip(partials, slices):
        start = sl.start / sr
        end = sl.stop / sr
        clip = wav[sl]
        if clip.size < int(0.40 * sr):
            continue
        if rms(clip) < ENERGY_THRESH:
            continue
        vector = emb / max(np.linalg.norm(emb), 1e-8)
        windows.append(
            {
                "start": float(start),
                "end": float(min(end, len(audio) / sr)),
                "embedding": vector.astype(np.float32),
                "rms": rms(clip),
            }
        )
    return windows


def _cluster_embeddings(
    windows: list[dict[str, Any]],
    num_speakers: Optional[int],
    max_speakers: int,
) -> tuple[np.ndarray, dict[str, Any]]:
    from sklearn.cluster import AgglomerativeClustering
    from sklearn.metrics import silhouette_score
    from sklearn.metrics.pairwise import cosine_similarity

    info: dict[str, Any] = {}
    n = len(windows)
    if n == 0:
        return np.zeros(0, dtype=int), {"method": "none", "reason": "no voiced windows"}
    X = np.stack([w["embedding"] for w in windows]).astype(np.float64)
    if n == 1:
        return np.zeros(1, dtype=int), {"method": "single-window", "num_speakers": 1}

    sim = cosine_similarity(X)
    off = (sim.sum() - np.trace(sim)) / max(n * (n - 1), 1)
    info["mean_pairwise_cosine"] = round(float(off), 4)

    if num_speakers == 1 or (num_speakers is None and off >= 0.65):
        return np.zeros(n, dtype=int), {**info, "method": "cosine-threshold-one", "num_speakers": 1}

    def fit(k: int) -> np.ndarray:
        k = max(1, min(k, n))
        if k == 1:
            return np.zeros(n, dtype=int)
        model = AgglomerativeClustering(n_clusters=k, metric="cosine", linkage="average")
        return model.fit_predict(X)

    if num_speakers is not None:
        labels = fit(num_speakers)
        return labels, {**info, "method": "fixed-k", "num_speakers": int(len(set(labels)))}

    max_k = max(1, min(int(max_speakers), n))
    best_labels = np.zeros(n, dtype=int)
    best_score = -1.0
    scored = []
    for k in range(2, max_k + 1):
        labels = fit(k)
        n_found = len(set(labels))
        if n_found < 2:
            continue
        try:
            score = float(silhouette_score(X, labels, metric="cosine"))
        except Exception:
            continue
        scored.append({"k": k, "silhouette": round(score, 4)})
        better = score > best_score + 0.02
        close_fewer = abs(score - best_score) <= 0.02 and n_found < len(set(best_labels))
        if best_score < 0 or better or close_fewer:
            best_score = score
            best_labels = labels
    if best_score < 0.12 and off >= 0.55:
        # Weak structure: treat as one speaker.
        return np.zeros(n, dtype=int), {
            **info,
            "method": "silhouette-fallback-one",
            "tried": scored,
            "num_speakers": 1,
        }
    return best_labels, {
        **info,
        "method": "silhouette",
        "silhouette": round(best_score, 4),
        "tried": scored,
        "num_speakers": int(len(set(best_labels))),
    }


def _smooth_labels(labels: np.ndarray, width: int = 3) -> np.ndarray:
    if len(labels) < 3 or width < 3:
        return labels
    half = width // 2
    out = labels.copy()
    for i in range(len(labels)):
        a = max(0, i - half)
        b = min(len(labels), i + half + 1)
        window = list(labels[a:b])
        # Majority vote; ties keep the original label.
        values, counts = np.unique(window, return_counts=True)
        winner = values[int(np.argmax(counts))]
        if counts.max() > 1:
            out[i] = winner
    return out


def _pitch_track(audio: np.ndarray, sr: int) -> tuple[np.ndarray, np.ndarray]:
    import librosa

    f0, voiced_flag, _voiced_prob = librosa.pyin(
        audio,
        fmin=50,
        fmax=400,
        sr=sr,
    )
    times = librosa.times_like(f0, sr=sr)
    f0 = np.asarray(f0)
    voiced = np.asarray(voiced_flag, dtype=bool) & np.isfinite(f0)
    return times, np.where(voiced, f0, np.nan)


def _median_pitch(times: np.ndarray, f0: np.ndarray, spans: list[tuple[float, float]]) -> Optional[float]:
    values: list[float] = []
    for start, end in spans:
        mask = (times >= start) & (times < end) & np.isfinite(f0)
        values.extend(float(x) for x in f0[mask])
    if not values:
        return None
    return float(np.median(np.array(values)))


def _match_enrollments(
    centroid: np.ndarray,
    enrollments: list[dict[str, Any]],
) -> tuple[Optional[str], Optional[float], list[dict[str, Any]]]:
    scores = []
    for item in enrollments:
        score = float(np.dot(centroid, item["embedding"]))
        scores.append({"name": item["name"], "score": round(score, 4)})
    if not scores:
        return None, None, []
    best = max(scores, key=lambda x: x["score"])
    if best["score"] >= ENROLL_MATCH_MIN:
        return best["name"], best["score"], scores
    return None, best["score"], scores


def _centroid(windows: list[dict[str, Any]]) -> np.ndarray:
    X = np.stack([w["embedding"] for w in windows]).astype(np.float64)
    c = X.mean(axis=0)
    return (c / max(np.linalg.norm(c), 1e-8)).astype(np.float32)


def speaker_at_time(t: float, windows: list[dict[str, Any]], default: str = "S1") -> str:
    if not windows:
        return default
    mid_hits = [w for w in windows if w["start"] <= t < w["end"]]
    if mid_hits:
        # Prefer the closest window centre.
        mid_hits.sort(key=lambda w: abs(t - 0.5 * (w["start"] + w["end"])))
        return mid_hits[0]["speaker"]
    windows = sorted(windows, key=lambda w: min(abs(t - w["start"]), abs(t - w["end"])))
    return windows[0]["speaker"]


def split_mid_segment_turns(segments: list[Segment], windows: list[dict[str, Any]]) -> list[Segment]:
    if not segments:
        return []
    if not windows:
        return segments
    new_segments: list[Segment] = []
    for seg in segments:
        words = list(seg.words) if seg.words else all_words([seg])
        if len(words) <= 1:
            label = speaker_at_time(0.5 * (seg.start + seg.end), windows)
            seg.speaker = label
            new_segments.append(seg)
            continue
        labels = [speaker_at_time(w.mid, windows) for w in words]
        # Collapse flicker: a single different-label word does not start a turn
        # unless the following run lasts TURN_MIN seconds.
        groups: list[tuple[str, list]] = []
        for word, label in zip(words, labels):
            if not groups:
                groups.append((label, [word]))
                continue
            prev_label, prev_words = groups[-1]
            if label == prev_label:
                prev_words.append(word)
            else:
                groups.append((label, [word]))
        # Merge short rogue groups into neighbours.
        merged_groups: list[tuple[str, list]] = []
        for label, group_words in groups:
            dur = group_words[-1].end - group_words[0].start
            if merged_groups and dur < TURN_MIN:
                prev_label, prev_words = merged_groups[-1]
                prev_words.extend(group_words)
            else:
                merged_groups.append((label, list(group_words)))
        # After merging, a trailing short group should join the previous turn.
        if len(merged_groups) >= 2:
            label, group_words = merged_groups[-1]
            dur = group_words[-1].end - group_words[0].start
            if dur < TURN_MIN:
                merged_groups[-2][1].extend(group_words)
                merged_groups.pop()
        if len(merged_groups) == 1:
            seg.speaker = merged_groups[0][0]
            new_segments.append(seg)
            continue
        for label, group_words in merged_groups:
            piece = segments_from_words(group_words, source=seg.source)[0]
            piece.alt_text = seg.alt_text
            piece.source = seg.source
            piece.speaker = label
            new_segments.append(piece)
    return new_segments


def diarize(
    audio: np.ndarray,
    sr: int,
    segments: list[Segment],
    *,
    num_speakers: Optional[int] = None,
    max_speakers: int = 6,
    enrollments: Optional[list[dict[str, Any]]] = None,
    speaker_hint: str = "",
) -> tuple[list[Segment], dict[str, Any]]:
    enrollments = enrollments or []
    encoder = _encoder(device="cpu")
    windows = _partial_windows(audio, sr, encoder)
    labels, cluster_info = _cluster_embeddings(windows, num_speakers, max_speakers)
    for window, label in zip(windows, labels):
        window["cluster"] = int(label)
        window["speaker"] = f"S{int(label) + 1}"

    if windows:
        labels = _smooth_labels(np.array([w["cluster"] for w in windows], dtype=int))
        for window, label in zip(windows, labels):
            window["cluster"] = int(label)
            window["speaker"] = f"S{int(label) + 1}"

    times, f0 = _pitch_track(audio, sr)
    speakers_meta: list[dict[str, Any]] = []
    cluster_ids = sorted({w["cluster"] for w in windows}) or [0]
    rename: dict[str, str] = {}
    for cluster in cluster_ids:
        sid = f"S{cluster + 1}"
        cluster_windows = [w for w in windows if w["cluster"] == cluster]
        if not cluster_windows and not windows:
            cluster_windows = []
        spans = [(w["start"], w["end"]) for w in cluster_windows]
        from common import coverage_seconds
        duration = coverage_seconds(spans)
        pitch = _median_pitch(times, f0, spans) if spans else None
        centroid = _centroid(cluster_windows) if cluster_windows else None
        match_name, match_score, scores = (
            _match_enrollments(centroid, enrollments) if centroid is not None else (None, None, [])
        )
        label = sid
        label_source = "cluster"
        if match_name:
            label = match_name
            label_source = "enrolled"
        elif speaker_hint and len(cluster_ids) == 1:
            label = speaker_hint.strip()
            label_source = "hint"
        rename[sid] = label
        speakers_meta.append(
            {
                "id": sid,
                "label": label,
                "label_source": label_source,
                "median_pitch_hz": None if pitch is None else round(pitch, 1),
                "duration_sec": round(duration, 2),
                "windows": len(cluster_windows),
                "enrolled_match": match_name,
                "enrolled_score": match_score,
                "enrollment_scores": scores,
            }
        )

    # Apply names onto windows.
    for window in windows:
        window["speaker"] = window["speaker"]  # id
        window["speaker_label"] = rename.get(window["speaker"], window["speaker"])

    labeled = split_mid_segment_turns(segments, windows)
    for seg in labeled:
        sid = seg.speaker or (speakers_meta[0]["id"] if speakers_meta else "S1")
        seg.speaker = sid
        seg.speaker_label = rename.get(sid, sid)

    summary = {
        "num_speakers": len(speakers_meta) or 1,
        "method": "resemblyzer-dvector + agglomerative + librosa-pyin",
        "clustering": cluster_info,
        "speakers": speakers_meta,
        "windows": [
            {
                "start": round(w["start"], 3),
                "end": round(w["end"], 3),
                "speaker": w["speaker"],
                "speaker_label": w.get("speaker_label"),
                "rms": round(w["rms"], 4),
            }
            for w in windows
        ],
    }
    return labeled, summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Resemblyzer + pitch speaker diarization")
    parser.add_argument("--wav", required=True, type=Path)
    parser.add_argument("--transcript", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--num-speakers", type=int, default=None)
    parser.add_argument("--max-speakers", type=int, default=6)
    parser.add_argument("--enroll", action="append", default=[])
    parser.add_argument("--speaker-hint", default="")
    parser.add_argument("--speakers-dir", type=Path, default=SPEAKERS_DIR)
    args = parser.parse_args()

    for item in args.enroll:
        name, path = parse_enroll_flag(item)
        enroll_speaker(name, path, args.speakers_dir)

    audio, sr = load_wav_f32(args.wav)
    payload = load_json(args.transcript)
    segments = segments_from_jsonable(payload["segments"] if isinstance(payload, dict) else payload)
    t0 = time.time()
    labeled, summary = diarize(
        audio,
        sr,
        segments,
        num_speakers=args.num_speakers,
        max_speakers=args.max_speakers,
        enrollments=load_enrollments(args.speakers_dir),
        speaker_hint=args.speaker_hint,
    )
    summary["elapsed_sec"] = time.time() - t0
    dump_json(
        args.output,
        {
            "source_wav": str(args.wav),
            "diarization": summary,
            "segments": segments_to_jsonable(labeled),
        },
    )
    log(f"diarize: {summary['num_speakers']} speaker(s) in {summary['elapsed_sec']:.1f}s")


if __name__ == "__main__":
    main()
