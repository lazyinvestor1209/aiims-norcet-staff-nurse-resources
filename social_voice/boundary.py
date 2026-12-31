"""Boundary validation for a quota-efficient *paired* answer/challenge TTS call.

A long-pause tag alone is NOT a timestamp. Require independently recognized
word timestamps, unique adjacent spoken transition phrases, verified context
on both sides and measured silence. Split without deleting any original PCM.
No network calls or model downloads are performed by this module.
"""
from __future__ import annotations

from array import array
from dataclasses import dataclass
import io
import math
from pathlib import Path
import sys
import tempfile
from typing import Callable, Iterable
import unicodedata
import wave

TRANSITIONS = {
    "en": ("That completes the explanation.", "Now try question two."),
    "hi": ("यह थी पूरी व्याख्या।", "अब दूसरा सवाल हल करें।"),
}
LONG_PAUSE = "<long pause>"


class BoundaryError(RuntimeError):
    """Safe category only; never expose recognizer transcripts or raw errors."""


@dataclass(frozen=True)
class RecognizedWord:
    """Unprompted, independent recognizer output with actual word timestamps."""
    text: str
    start: float
    end: float
    confidence: float


@dataclass(frozen=True)
class PairedSplit:
    answer_wav: bytes
    challenge_wav: bytes
    boundary_seconds: float


def _tokens(s: str) -> tuple[str, ...]:
    if not isinstance(s, str):
        raise BoundaryError("VOICE_BOUNDARY_TEXT_INVALID")
    # Preserve Indic combining marks and all numerals, ignore punctuation only.
    clean = "".join(
        c if unicodedata.category(c)[0] in ("L", "M", "N") else " "
        for c in unicodedata.normalize("NFKC", s).casefold()
    )
    return tuple(clean.split())


def paired_transcripts(answer: str, challenge: str, language: str):
    """Return exact intended segment transcripts and the documented TTS input."""
    if language not in TRANSITIONS:
        raise BoundaryError("VOICE_BOUNDARY_LANGUAGE_INVALID")
    end_marker, start_marker = TRANSITIONS[language]
    for s in (answer, challenge):
        if not isinstance(s, str) or "<" in s or ">" in s:
            raise BoundaryError("VOICE_BOUNDARY_TEXT_INVALID")
        words = _tokens(s)
        if len(words) < 4:
            raise BoundaryError("VOICE_BOUNDARY_CONTEXT_INVALID")
        for marker in (end_marker, start_marker):
            if _matches(words, _tokens(marker)):
                raise BoundaryError("VOICE_BOUNDARY_MARKER_REUSED")
    left = answer + " " + end_marker
    right = start_marker + " " + challenge
    return left, right, left + " " + LONG_PAUSE + " " + right


def _matches(words, phrase):
    return [i for i in range(len(words)-len(phrase)+1)
            if tuple(words[i:i+len(phrase)]) == phrase]


def _read_pcm(wav: bytes):
    try:
        with wave.open(io.BytesIO(wav), "rb") as w:
            channels, rate, nframes = w.getnchannels(), w.getframerate(), w.getnframes()
            if w.getsampwidth() != 2 or w.getcomptype() != "NONE" or channels not in (1,2) or not 16_000 <= rate <= 48_000:
                raise ValueError
            raw = w.readframes(nframes)
            if len(raw) != nframes*channels*2 or not 2 <= nframes/rate <= 90:
                raise ValueError
        samples = array("h")
        samples.frombytes(raw)
        if sys.byteorder != "little":
            samples.byteswap()
        return raw, samples, channels, rate, nframes
    except (ValueError, EOFError, TypeError, ZeroDivisionError, wave.Error):
        raise BoundaryError("VOICE_BOUNDARY_AUDIO_INVALID") from None


def _safe_word_list(words: Iterable[RecognizedWord], seconds):
    normalized = []
    last_end = 0.0
    for word in words:
        if not isinstance(word, RecognizedWord):
            raise BoundaryError("VOICE_BOUNDARY_TIMESTAMPS_INVALID")
        if any(type(v) not in (int, float) or not math.isfinite(v)
               for v in (word.start, word.end, word.confidence)):
            raise BoundaryError("VOICE_BOUNDARY_TIMESTAMPS_INVALID")
        if not 0 <= word.start < word.end <= seconds + .03 or not 0 <= word.confidence <= 1 or word.start < last_end - .035:
            raise BoundaryError("VOICE_BOUNDARY_TIMESTAMPS_INVALID")
        tokens = _tokens(word.text)
        if len(tokens) != 1:
            # We need actual individual word timestamps, not a whole phrase/segment.
            raise BoundaryError("VOICE_BOUNDARY_TIMESTAMPS_INVALID")
        normalized.append((tokens[0], word))
        last_end = word.end
        if len(normalized) > 600:
            raise BoundaryError("VOICE_BOUNDARY_TIMESTAMPS_INVALID")
    if not normalized:
        raise BoundaryError("VOICE_BOUNDARY_TIMESTAMPS_INVALID")
    return normalized


def _quiet_boundary(samples, channels, rate, nframes, lo, hi):
    """Cut the middle of the *only* quiet span inside the recognized word gap.

    Use 10ms windows, measured independently against absolute -45dBFS RMS and
    peak. Require at least 180ms of uninterrupted quiet with 30ms guards on
    both ends within the recognized gap. Do not choose a global longest pause.
    """
    start = max(0, math.ceil((lo+.03)*rate))
    end = min(nframes, math.floor((hi-.03)*rate))
    interval = max(1, round(rate*.01))
    quiet_spans = []
    quiet_start = None
    for frame in range(start, end-interval+1, interval):
        block = samples[frame*channels:(frame+interval)*channels]
        quiet = bool(block) and max(map(abs, block)) < 300 and (
            sum(v*v for v in block) / len(block) < (185**2)
        )
        if quiet:
            if quiet_start is None:
                quiet_start = frame
        elif quiet_start is not None:
            if frame-quiet_start >= math.ceil(.18*rate):
                quiet_spans.append((quiet_start, frame))
            quiet_start = None
    if quiet_start is not None:
        last = start + ((end-start)//interval)*interval
        if last-quiet_start >= math.ceil(.18*rate):
            quiet_spans.append((quiet_start,last))
    if len(quiet_spans) != 1:
        raise BoundaryError("VOICE_BOUNDARY_SILENCE_UNPROVEN")
    a, b = quiet_spans[0]
    cut = (a+b)//2
    if not 0 < cut < nframes:
        raise BoundaryError("VOICE_BOUNDARY_SILENCE_UNPROVEN")
    return cut


def _wav(raw, channels, rate):
    with io.BytesIO() as buf:
        with wave.open(buf, "wb") as writer:
            writer.setnchannels(channels)
            writer.setsampwidth(2)
            writer.setframerate(rate)
            writer.writeframes(raw)
        return buf.getvalue()


def split_paired_wav(
    wav: bytes, *, answer: str, challenge: str, language: str,
    recognize: Callable[[bytes, str], Iterable[RecognizedWord]],
) -> PairedSplit:
    """Require a real independent word recognizer and exact transition evidence.

    Crucially the recognizer receives only audio+language, never the expected
    transcript/phrases. Do not constrain its language model to the expected
    text. A mock is allowed in offline unit tests only.
    """
    paired_transcripts(answer, challenge, language)
    if not callable(recognize):
        raise BoundaryError("VOICE_BOUNDARY_RECOGNIZER_REQUIRED")
    raw, samples, channels, rate, nframes = _read_pcm(wav)
    try:
        words = _safe_word_list(recognize(wav, language), nframes/rate)
    except BoundaryError:
        raise
    except Exception:
        raise BoundaryError("VOICE_BOUNDARY_RECOGNITION_FAILED") from None
    text = [w for w,_ in words]
    marker1, marker2 = (_tokens(m) for m in TRANSITIONS[language])
    a, b = _matches(text, marker1), _matches(text, marker2)
    if len(a) != 1 or len(b) != 1 or a[0]+len(marker1) != b[0]:
        raise BoundaryError("VOICE_BOUNDARY_MARKERS_UNPROVEN")
    first, second = a[0], b[0]
    tail = _tokens(answer)[-3:]
    head = _tokens(challenge)[:3]
    if (
        first < len(tail)
        or tuple(text[first-len(tail):first]) != tail
        or tuple(text[second+len(marker2):second+len(marker2)+len(head)]) != head
    ):
        raise BoundaryError("VOICE_BOUNDARY_CONTEXT_UNPROVEN")
    # Both anchors and surrounding verified context must be recognized confidently.
    probes = words[first-len(tail):second+len(marker2)+len(head)]
    if any(word.confidence < .75 for _,word in probes):
        raise BoundaryError("VOICE_BOUNDARY_LOW_CONFIDENCE")
    lo = words[second-1][1].end
    hi = words[second][1].start
    if not .24 <= hi-lo <= 5:
        raise BoundaryError("VOICE_BOUNDARY_PAUSE_UNPROVEN")
    split = _quiet_boundary(samples, channels, rate, nframes, lo, hi)
    pos = split*channels*2
    # A sample-aligned split retains the entire original wave, including
    # the actual pause. No sample is dropped, duplicated or guessed.
    return PairedSplit(_wav(raw[:pos],channels,rate), _wav(raw[pos:],channels,rate), split/rate)


def local_whisper_recognizer(model_directory: Path):
    """Optional *local only* faster-whisper adapter; no network or model fetching.

    Integration must separately install a reviewed pinned faster-whisper version
    and supply an immutable, digest-verified local multilingual model directory.
    No user token is needed. Initialization must succeed before reserving TTS.
    Actual English/Hindi preview boundary validation remains mandatory before
    enabling paired production publication.
    """
    path = Path(model_directory)
    if not path.is_dir() or not (path/"model.bin").is_file():
        raise BoundaryError("VOICE_BOUNDARY_LOCAL_MODEL_UNAVAILABLE")
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel(str(path.resolve()), device="cpu", compute_type="int8",
                             local_files_only=True, cpu_threads=2)
    except Exception:
        raise BoundaryError("VOICE_BOUNDARY_LOCAL_MODEL_FAILED") from None
    def recognize(wav: bytes, language: str):
        if language not in TRANSITIONS:
            raise BoundaryError("VOICE_BOUNDARY_LANGUAGE_INVALID")
        try:
            # model receives speech only; do not give expected anchor or prompt.
            with tempfile.TemporaryDirectory(prefix="voice-boundary-") as td:
                file = Path(td)/"clip.wav"
                file.write_bytes(wav)
                segments, _ = model.transcribe(
                    str(file), language=language, word_timestamps=True, temperature=0.0,
                    condition_on_previous_text=False, beam_size=3, vad_filter=False,
                )
                return tuple(
                    RecognizedWord(w.word, w.start, w.end, w.probability)
                    for segment in segments for w in (segment.words or ())
                )
        except Exception:
            raise BoundaryError("VOICE_BOUNDARY_RECOGNITION_FAILED") from None
    return recognize
