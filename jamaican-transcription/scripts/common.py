#!/usr/bin/env python3
"""Shared types and helpers for the Jamaican multi-pass transcription pipeline."""

from __future__ import annotations

import json
import math
import os
import re
import subprocess
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Optional
from zoneinfo import ZoneInfo

import numpy as np

SAMPLE_RATE = 16000
LOW_PROB = 0.40
VERY_LOW_PROB = 0.15
WEAK_LOGPROB = -0.50
GAP_SECONDS = 0.80
LOW_CLUSTER_MIN = 2
PAUSE_FOR_SEGMENT = 0.70
def transcribe_home() -> Path:
    """User-writable data dir for outputs, voiceprints and optional local models."""
    raw = os.environ.get("JA_TRANSCRIBE_HOME") or str(Path.home() / ".moostack" / "jamaican-transcription")
    return Path(raw).expanduser().resolve()


def transcribe_tz_name() -> str:
    return os.environ.get("JA_TRANSCRIBE_TZ") or "America/Jamaica"


TRANSCRIBE_TZ = ZoneInfo(transcribe_tz_name())
WORKFLOW_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = Path(
    os.environ.get("JA_TRANSCRIBE_OUTPUT") or str(transcribe_home() / "output")
).expanduser()
SPEAKERS_DIR = Path(
    os.environ.get("JA_TRANSCRIBE_SPEAKERS") or str(transcribe_home() / "speakers")
).expanduser()

DEFAULT_PROMPT = (
    "Jamaican English and Patois conversation. "
    "Common words: wah gwaan, mi, yuh, nuh, deh, gyal, bredda, unu, fi, dem, a go, "
    "nuh true, suh, likkle, dun, cyan, fi real. "
    "Names and places: Kingston, St. Andrew, Stony Hill, Constant Spring, "
    "Montego Bay, Hanover, Spanish Town, Portmore, Ocho Rios, Negril, "
    "Mandeville, May Pen, Edna Manley, PEP, JMD, US dollars."
)

AMOUNT_RE = re.compile(
    r"(\d|\$|j\$|dollar|dollars|thousand|million|hundred|percent|jmd|usd|cent)",
    re.IGNORECASE,
)


def configure_threads(n: int) -> int:
    n = max(1, int(n))
    for key in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "NUMBA_NUM_THREADS",
    ):
        os.environ[key] = str(n)
    return n


def now_local() -> datetime:
    return datetime.now(TRANSCRIBE_TZ)


def format_generated_at(dt: datetime | None = None) -> str:
    """Portable timestamp (avoids GNU-only %-I) with the configured zone name."""
    dt = dt or now_local()
    hour = dt.strftime("%I").lstrip("0") or "12"
    return f"{dt.strftime('%Y-%m-%d')} {hour}:{dt.strftime('%M %p')} ({transcribe_tz_name()})"


def format_clock(seconds: float) -> str:
    if seconds < 0:
        seconds = 0.0
    total = int(round(seconds))
    m, s = divmod(total, 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h:d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def build_prompt(extra: str = "") -> str:
    extra = (extra or "").strip()
    if extra:
        return f"{DEFAULT_PROMPT} Additional terms: {extra}"
    return DEFAULT_PROMPT


def to_wav16(src: Path, dst: Path) -> Path:
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(src),
        "-ar",
        str(SAMPLE_RATE),
        "-ac",
        "1",
        "-c:a",
        "pcm_s16le",
        str(dst),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on {src}: {proc.stderr.strip()}")
    return dst


def load_wav_f32(path: Path) -> tuple[np.ndarray, int]:
    import wave

    with wave.open(str(path), "rb") as handle:
        sr = handle.getframerate()
        nch = handle.getnchannels()
        sampwidth = handle.getsampwidth()
        frames = handle.readframes(handle.getnframes())
    if sampwidth != 2:
        raise RuntimeError(f"expected 16-bit PCM, got sampwidth={sampwidth} in {path}")
    audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    if nch > 1:
        audio = audio.reshape(-1, nch).mean(axis=1)
    return audio, sr


def rms(audio: np.ndarray) -> float:
    if audio.size == 0:
        return 0.0
    return float(np.sqrt(np.mean(np.square(audio), dtype=np.float64)))


def slice_audio(audio: np.ndarray, sr: int, start: float, end: float) -> np.ndarray:
    i0 = max(0, int(round(start * sr)))
    i1 = min(len(audio), int(round(end * sr)))
    if i1 <= i0:
        return np.zeros(0, dtype=np.float32)
    return audio[i0:i1]


def has_speech_energy(
    audio: np.ndarray,
    sr: int,
    start: float,
    end: float,
    thresh: float = 0.010,
    min_voiced_frac: float = 0.15,
) -> bool:
    clip = slice_audio(audio, sr, start, end)
    if clip.size < int(0.05 * sr):
        return False
    if rms(clip) < thresh:
        return False
    frame = max(1, int(0.03 * sr))
    hop = max(1, frame // 2)
    voiced = 0
    total = 0
    for i in range(0, max(1, len(clip) - frame + 1), hop):
        total += 1
        if rms(clip[i : i + frame]) >= thresh:
            voiced += 1
    return (voiced / max(total, 1)) >= min_voiced_frac


@dataclass
class Word:
    start: float
    end: float
    word: str
    probability: float
    low: bool = False
    source: str = "pass1"

    def __post_init__(self) -> None:
        self.start = float(self.start)
        self.end = float(self.end)
        self.word = str(self.word)
        self.probability = float(self.probability)
        self.low = bool(self.probability < LOW_PROB if self.low is False else self.low or self.probability < LOW_PROB)
        if self.end < self.start:
            self.end = self.start

    @property
    def mid(self) -> float:
        return 0.5 * (self.start + self.end)

    def to_dict(self) -> dict[str, Any]:
        return {
            "start": round(self.start, 3),
            "end": round(self.end, 3),
            "word": self.word,
            "probability": round(self.probability, 4),
            "low": bool(self.low or self.probability < LOW_PROB),
            "source": self.source,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Word":
        return cls(
            start=float(data["start"]),
            end=float(data["end"]),
            word=str(data["word"]),
            probability=float(data.get("probability", 1.0)),
            low=bool(data.get("low", False)),
            source=str(data.get("source", "pass1")),
        )


@dataclass
class Segment:
    start: float
    end: float
    text: str
    avg_logprob: float
    words: list[Word] = field(default_factory=list)
    no_speech_prob: float = 0.0
    source: str = "pass1"
    alt_text: Optional[str] = None
    speaker: Optional[str] = None
    speaker_label: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "start": round(self.start, 3),
            "end": round(self.end, 3),
            "text": self.text,
            "display_text": display_text(self),
            "avg_logprob": round(float(self.avg_logprob), 4),
            "no_speech_prob": round(float(self.no_speech_prob), 4),
            "source": self.source,
            "alt_text": self.alt_text,
            "speaker": self.speaker,
            "speaker_label": self.speaker_label,
            "words": [w.to_dict() for w in self.words],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Segment":
        return cls(
            start=float(data["start"]),
            end=float(data["end"]),
            text=str(data.get("text") or ""),
            avg_logprob=float(data.get("avg_logprob") or 0.0),
            words=[Word.from_dict(w) for w in data.get("words") or []],
            no_speech_prob=float(data.get("no_speech_prob") or 0.0),
            source=str(data.get("source") or "pass1"),
            alt_text=data.get("alt_text"),
            speaker=data.get("speaker"),
            speaker_label=data.get("speaker_label"),
        )


def segments_to_jsonable(segments: Iterable[Segment]) -> list[dict[str, Any]]:
    return [s.to_dict() for s in segments]


def segments_from_jsonable(items: Iterable[dict[str, Any]]) -> list[Segment]:
    return [Segment.from_dict(x) for x in items]


def dump_json(path: Path, payload: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_json(path: Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def whisper_segment_to_ours(seg: Any, source: str, time_offset: float = 0.0) -> Segment:
    words: list[Word] = []
    for item in seg.words or []:
        token = (item.word or "").strip()
        if not token:
            continue
        words.append(
            Word(
                start=float(item.start) + time_offset,
                end=float(item.end) + time_offset,
                word=token,
                probability=float(getattr(item, "probability", 1.0) or 0.0),
                source=source,
            )
        )
    text = (seg.text or "").strip()
    if not text and words:
        text = join_words(words)
    start = float(seg.start) + time_offset
    end = float(seg.end) + time_offset
    if words:
        start = min(start, words[0].start)
        end = max(end, words[-1].end)
    return Segment(
        start=start,
        end=end,
        text=text,
        avg_logprob=float(getattr(seg, "avg_logprob", 0.0) or 0.0),
        words=words,
        no_speech_prob=float(getattr(seg, "no_speech_prob", 0.0) or 0.0),
        source=source,
    )


def transcribe_array(
    model: Any,
    audio: np.ndarray,
    *,
    prompt: str,
    source: str,
    vad: bool,
    temperature: float | tuple[float, ...] | None = None,
    time_offset: float = 0.0,
    beam_size: int = 5,
) -> list[Segment]:
    if audio.size < 400:  # < 25 ms at 16 kHz
        return []
    kwargs: dict[str, Any] = dict(
        language="en",
        beam_size=beam_size,
        condition_on_previous_text=False,
        word_timestamps=True,
        vad_filter=vad,
        initial_prompt=prompt or None,
    )
    if vad:
        kwargs["vad_parameters"] = dict(
            threshold=0.2,
            min_silence_duration_ms=1500,
            speech_pad_ms=600,
        )
    if temperature is not None:
        kwargs["temperature"] = temperature
    raw, _info = model.transcribe(audio, **kwargs)
    return [whisper_segment_to_ours(seg, source=source, time_offset=time_offset) for seg in raw]



def _model_dir_candidates(name: str) -> list[Path]:
    env_key = f"JA_WHISPER_{name.upper().replace('-', '_')}"
    env_path = os.environ.get(env_key)
    models_root = os.environ.get("JA_WHISPER_MODELS")
    candidates: list[Path] = []
    if env_path:
        candidates.append(Path(env_path).expanduser())
    if models_root:
        root = Path(models_root).expanduser()
        candidates.append(root / f"faster-whisper-{name}")
        candidates.append(root / name)
    home_models = transcribe_home() / "models"
    candidates.append(home_models / f"faster-whisper-{name}")
    candidates.append(home_models / name)
    return candidates


def resolve_model_source(name: str) -> tuple[str, dict[str, Any]]:
    """Prefer a local model directory or an already-cached Hub snapshot.

    Hugging Face API rate limits should not block transcription when the
    weights are already on disk. Official faster-whisper size names still
    work. Look in JA_WHISPER_<NAME>, JA_WHISPER_MODELS and
    $JA_TRANSCRIBE_HOME/models before falling back to the Hub cache.
    """
    extra: dict[str, Any] = {}
    given = Path(name).expanduser()
    if given.is_dir() and (given / "model.bin").is_file():
        return str(given.resolve()), extra
    for local in _model_dir_candidates(name):
        if local.is_dir() and (local / "model.bin").is_file():
            return str(local.resolve()), extra
    cache = Path.home() / ".cache/huggingface/hub" / f"models--Systran--faster-whisper-{name}"
    if any(cache.glob("snapshots/*/model.bin")):
        extra["local_files_only"] = True
        return name, extra
    return name, extra


class ModelBank:
    def __init__(self, threads: int = 8) -> None:
        self.threads = configure_threads(threads)
        self._models: dict[str, Any] = {}

    def get(self, name: str) -> Any:
        if name not in self._models:
            from faster_whisper import WhisperModel

            path, extra = resolve_model_source(name)
            print(
                f"[models] loading {name} from {path} (int8, cpu, threads={self.threads}"
                + (", local_files_only" if extra.get("local_files_only") else "")
                + ")",
                flush=True,
            )
            self._models[name] = WhisperModel(
                path,
                device="cpu",
                compute_type="int8",
                cpu_threads=self.threads,
                **extra,
            )
        return self._models[name]

    def drop(self, name: Optional[str] = None) -> None:
        if name is None:
            self._models.clear()
        else:
            self._models.pop(name, None)
        try:
            import gc

            gc.collect()
        except Exception:
            pass


def join_words(words: Iterable[Word]) -> str:
    parts: list[str] = []
    for word in words:
        token = word.word.strip()
        if not token:
            continue
        if parts and not re.match(r"^[.,!?;:%)\]]", token) and not parts[-1].endswith(("'", "-")):
            if token.startswith("'") or token in {",", ".", "!", "?", ";", ":", "%"}:
                parts.append(token)
            else:
                parts.append(" " + token)
        else:
            if parts and token.startswith("'"):
                parts.append(token)
            elif parts and re.match(r"^[.,!?;:%)\]]", token):
                parts.append(token)
            else:
                if parts:
                    parts.append(" " + token if not token.startswith(" ") else token)
                else:
                    parts.append(token.lstrip())
    return re.sub(r" +", " ", "".join(parts)).strip()


def logprob_from_words(words: Iterable[Word]) -> float:
    probs = [max(min(w.probability, 1.0 - 1e-6), 1e-6) for w in words]
    if not probs:
        return -1.0
    return float(sum(math.log(p) for p in probs) / len(probs))


def segments_from_words(
    words: list[Word],
    *,
    source: str,
    pause: float = PAUSE_FOR_SEGMENT,
    alt_text: Optional[str] = None,
) -> list[Segment]:
    words = sorted(words, key=lambda w: (w.start, w.end))
    if not words:
        return []
    groups: list[list[Word]] = [[words[0]]]
    for word in words[1:]:
        if word.start - groups[-1][-1].end >= pause:
            groups.append([word])
        else:
            groups[-1].append(word)
    segments: list[Segment] = []
    for group in groups:
        segments.append(
            Segment(
                start=group[0].start,
                end=group[-1].end,
                text=join_words(group),
                avg_logprob=logprob_from_words(group),
                words=group,
                source=source,
                alt_text=alt_text,
            )
        )
    return segments


def all_words(segments: Iterable[Segment]) -> list[Word]:
    words: list[Word] = []
    for seg in segments:
        if seg.words:
            words.extend(seg.words)
        elif seg.text.strip():
            words.append(
                Word(
                    start=seg.start,
                    end=seg.end,
                    word=seg.text.strip(),
                    probability=math.exp(min(seg.avg_logprob, 0.0)),
                    source=seg.source,
                )
            )
    return sorted(words, key=lambda w: (w.start, w.end))


def merge_intervals(spans: list[tuple[float, float]], join_gap: float = 2.0) -> list[tuple[float, float]]:
    if not spans:
        return []
    ordered = sorted((min(a, b), max(a, b)) for a, b in spans if b > a)
    out = [ordered[0]]
    for start, end in ordered[1:]:
        prev_s, prev_e = out[-1]
        if start <= prev_e + join_gap:
            out[-1] = (prev_s, max(prev_e, end))
        else:
            out.append((start, end))
    return out


def pad_intervals(
    spans: list[tuple[float, float]],
    duration: float,
    pad: float = 1.5,
) -> list[tuple[float, float]]:
    padded = [(max(0.0, a - pad), min(duration, b + pad)) for a, b in spans]
    return merge_intervals(padded, join_gap=0.2)


def windows_for_regions(
    regions: list[tuple[float, float]],
    duration: float,
    win: float,
    hop: float,
) -> list[tuple[float, float]]:
    windows: list[tuple[float, float]] = []
    for start, end in regions:
        start = max(0.0, start)
        end = min(duration, end)
        if end - start <= 0.05:
            continue
        if end - start <= win:
            mid = 0.5 * (start + end)
            a = max(0.0, min(start, mid - win / 2.0))
            b = min(duration, a + win)
            a = max(0.0, b - win)
            windows.append((round(a, 3), round(b, 3)))
            continue
        t = start
        while t < end:
            a = t
            b = min(duration, t + win)
            if b - a < win * 0.6:
                a = max(0.0, b - win)
            windows.append((round(a, 3), round(b, 3)))
            if b >= end or b >= duration:
                break
            t += hop
    # Drop near-duplicates.
    unique: list[tuple[float, float]] = []
    for win_span in windows:
        if not unique or abs(win_span[0] - unique[-1][0]) > 0.2 or abs(win_span[1] - unique[-1][1]) > 0.2:
            unique.append(win_span)
    return unique


def stitch_words(word_lists: Iterable[list[Word]]) -> list[Word]:
    """Keep the higher-probability word when two words heavily overlap or duplicate."""
    items = sorted((w for group in word_lists for w in group), key=lambda w: (w.start, -w.probability))
    kept: list[Word] = []
    for word in items:
        replaced = False
        for i, existing in enumerate(kept):
            overlap = min(word.end, existing.end) - max(word.start, existing.start)
            shorter = min(max(word.end - word.start, 1e-3), max(existing.end - existing.start, 1e-3))
            same = bool(normalize_text(word.word)) and normalize_text(word.word) == normalize_text(existing.word)
            close = abs(word.mid - existing.mid) <= 0.35
            if (overlap > 0.5 * shorter) or (close and same):
                if word.probability > existing.probability:
                    kept[i] = word
                replaced = True
                break
        if not replaced:
            kept.append(word)
    return sorted(kept, key=lambda w: (w.start, w.end))


def coverage_seconds(spans: list[tuple[float, float]]) -> float:
    """Unique covered duration; overlapping windows are not double-counted."""
    return float(sum(b - a for a, b in merge_intervals(spans, join_gap=0.0)))


def words_in_span(words: Iterable[Word], start: float, end: float) -> list[Word]:
    return [w for w in words if start <= w.mid < end]


def replace_span_words(base: list[Word], incoming: list[Word], start: float, end: float) -> list[Word]:
    kept = [w for w in base if not (start <= w.mid < end)]
    kept.extend(words_in_span(incoming, start, end))
    return sorted(kept, key=lambda w: (w.start, w.end))


def mean_prob(words: Iterable[Word]) -> float:
    items = list(words)
    if not items:
        return 0.0
    return float(sum(w.probability for w in items) / len(items))


def normalize_text(text: str) -> str:
    text = (text or "").lower()
    text = re.sub(r"[^\w\s']+", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def display_word(word: Word) -> str:
    token = word.word.strip()
    if not token:
        return ""
    if word.probability < VERY_LOW_PROB or (word.low and word.probability < 0.22):
        return "[unclear]"
    if word.low or word.probability < LOW_PROB:
        bare = token.strip(".,!?;:")
        punct = token[len(bare):]
        return f"[{bare}?]" + punct
    return token


def format_disagreement(left: str, right: str) -> str:
    """Show both readings. Keep the bracket short; align tokens on longer spans."""
    left = (left or "").strip()
    right = (right or "").strip()
    if not left:
        return right
    if not right or normalize_text(left) == normalize_text(right):
        return left
    if len(left.split()) <= 12 and len(right.split()) <= 12:
        return f'[{left}? or "{right}"]'
    from difflib import SequenceMatcher

    ltoks = left.split()
    rtoks = right.split()
    sm = SequenceMatcher(a=[normalize_text(t) for t in ltoks], b=[normalize_text(t) for t in rtoks])
    parts: list[str] = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            parts.append(" ".join(ltoks[i1:i2]))
        elif tag == "replace":
            parts.append(f'[{" ".join(ltoks[i1:i2])}? or "{" ".join(rtoks[j1:j2])}"]')
        elif tag == "delete":
            parts.append(f'[{" ".join(ltoks[i1:i2])}?]')
        elif tag == "insert":
            parts.append(f'[{" ".join(rtoks[j1:j2])}?]')
    return re.sub(r" +", " ", " ".join(p for p in parts if p)).strip()


def display_text(segment: Segment) -> str:
    if segment.alt_text and str(segment.source).endswith("disagree"):
        left = (segment.text or "").strip()
        right = (segment.alt_text or "").strip()
        if left and right and normalize_text(left) != normalize_text(right):
            return format_disagreement(left, right)
    if not segment.words:
        return segment.text.strip()
    parts: list[str] = []
    for word in segment.words:
        token = display_word(word)
        if not token:
            continue
        if not parts:
            parts.append(token)
            continue
        if re.match(r"^[.,!?;:%)\]]", token):
            parts.append(token)
        else:
            parts.append(" " + token)
    return re.sub(r" +", " ", "".join(parts)).strip()


def find_weak_regions(
    segments: list[Segment],
    audio: np.ndarray,
    sr: int,
    duration: float,
    force: bool = False,
) -> list[tuple[float, float]]:
    if force:
        return [(0.0, duration)]
    spans: list[tuple[float, float]] = []
    words = all_words(segments)
    # Low-confidence segments.
    for seg in segments:
        if seg.avg_logprob < WEAK_LOGPROB:
            spans.append((seg.start, seg.end))
    # Clusters of LOW words.
    run: list[Word] = []
    def flush_run() -> None:
        nonlocal run
        if len(run) >= LOW_CLUSTER_MIN:
            spans.append((run[0].start, run[-1].end))
        run = []

    for word in words:
        if word.low or word.probability < LOW_PROB:
            if run and word.start - run[-1].end > 1.0:
                flush_run()
            run.append(word)
        else:
            flush_run()
    flush_run()
    # Dense LOW words in a 2 s window.
    lows = [w for w in words if w.low or w.probability < LOW_PROB]
    for i, word in enumerate(lows):
        j = i
        while j + 1 < len(lows) and lows[j + 1].end - word.start <= 2.0:
            j += 1
        if j - i + 1 >= 3:
            spans.append((word.start, lows[j].end))
    # Coverage gaps that still have energy (likely dropped speech).
    cursor = 0.0
    points = [(w.start, w.end) for w in words]
    points.append((duration, duration))
    for start, end in points:
        if start - cursor >= GAP_SECONDS and has_speech_energy(audio, sr, cursor, start):
            spans.append((cursor, start))
        cursor = max(cursor, end)
    return pad_intervals(merge_intervals(spans), duration, pad=1.5)


def find_stubborn_spans(
    segments: list[Segment],
    audio: np.ndarray,
    sr: int,
    duration: float,
    force: bool = False,
) -> list[tuple[float, float]]:
    if force:
        return [(0.0, duration)]
    spans: list[tuple[float, float]] = []
    for seg in segments:
        if seg.avg_logprob < WEAK_LOGPROB:
            spans.append((seg.start, seg.end))
        if AMOUNT_RE.search(seg.text or ""):
            # Only push amounts to pass 3 when the span is shaky or numeric tokens are low.
            shaky = seg.avg_logprob < -0.35 or any(
                (w.low or AMOUNT_RE.search(w.word)) and w.probability < 0.65 for w in seg.words
            )
            if shaky:
                spans.append((seg.start, seg.end))
    words = all_words(segments)
    run: list[Word] = []
    for word in words:
        if word.low or word.probability < LOW_PROB:
            if run and word.start - run[-1].end > 0.8:
                if len(run) >= 2:
                    spans.append((run[0].start, run[-1].end))
                run = []
            run.append(word)
        else:
            if len(run) >= 2:
                spans.append((run[0].start, run[-1].end))
            run = []
    if len(run) >= 2:
        spans.append((run[0].start, run[-1].end))
    return pad_intervals(merge_intervals(spans), duration, pad=1.0)


def is_complete_transcript(md_path: Path, json_path: Path) -> bool:
    if not md_path.is_file() or not json_path.is_file():
        return False
    if md_path.stat().st_size == 0 or json_path.stat().st_size == 0:
        return False
    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except Exception:
        return False
    if not isinstance(data, dict):
        return False
    segments = data.get("segments")
    return isinstance(segments, list) and any(
        (seg.get("text") or seg.get("display_text") or "").strip() for seg in segments if isinstance(seg, dict)
    )


def existing_transcript_paths(source: Path, output_dir: Path) -> Optional[tuple[Path, Path]]:
    stem = source.stem
    candidates = [
        (output_dir / f"{stem}.transcript.md", output_dir / f"{stem}.transcript.json"),
        (source.with_name(f"{stem}.transcript.md"), source.with_name(f"{stem}.transcript.json")),
    ]
    for md_path, json_path in candidates:
        if is_complete_transcript(md_path, json_path):
            return md_path, json_path
    return None


def log(msg: str) -> None:
    stamp = now_local().strftime("%H:%M:%S")
    print(f"[{stamp}] {msg}", flush=True)
