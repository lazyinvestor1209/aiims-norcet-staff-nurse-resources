"""Same-voice, fail-closed narration and frame-based Reel assembly.

This module is deliberately independent of Instagram, schedules and publishing state.
A caller must atomically reserve the actual project's free-tier daily allowance BEFORE
a request, using its existing durable reservation mechanism. No live call is enabled
by default; neither a local budget nor a Gemini API key proves the project's billing tier.
"""
from __future__ import annotations

import array
import base64
import hashlib
import io
import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
import subprocess
import struct
import sys
import tempfile
from typing import Callable
import urllib.error
import urllib.request
import wave

from PIL import Image, ImageChops, ImageStat
from social_visuals.concept_3d import MotionCard, MotionError, render as render_motion, expand_card
from social_voice.motion_admissions import MotionAdmission, validate_motion
from social_motion.effects import Cue, render_effects, pcm16

MODEL = "gemini-3.8-flash-lite-tts"
VOICE = "Kore"
ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
# Owner-approved Moon Phases reference delivery, adapted to each spoken phase.
# Keep these directions separate from the source-exact spoken transcript.
STYLES = {
    "en": (
        "Natural Indian female teacher, curious energetic opening and warm clear delivery, "
        "conversational Indian English, brisk steady pace, short gentle pauses between options, "
        "pronounce numbers and technical terms clearly, no sing-song, no music, "
        "read only the exact transcript without adding words."
    ),
    "hi": (
        "Natural Indian female science explainer, curious energetic opening and warm clear delivery, "
        "conversational daily-use Hindi and familiar English exam terms, brisk steady pace, "
        "short gentle pauses at key terms, no sing-song, no music, "
        "read only the exact transcript without adding words."
    ),
    "en_hi": (
        "Natural Indian female teacher, curious energetic opening and warm clear delivery. "
        "Read questions and options in natural Indian English, then explain in conversational "
        "daily-use Hindi and familiar English exam terms exactly as written. Brisk steady pace, "
        "short gentle pauses between ideas, no sing-song, no music, "
        "read only the exact transcript without adding words."
    ),
}
MAX_REQUESTS_PER_REEL = 3
MAX_RESPONSE_BYTES = 16_000_000
MAX_WAV_SECONDS = 60
MAX_REEL_SECONDS = 120
MAX_TRANSCRIPT_CHARS = 2500
FPS = 30
RATE = 48_000
SAMPLES_PER_FRAME = RATE // FPS
COUNTDOWN_SECONDS = 15
DEFAULT_RESOLUTION = (1080, 1920)


class VoiceError(RuntimeError):
    """Safe error category only. Do not log raw requests, payloads or exceptions."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


@dataclass(frozen=True)
class SpeechPhase:
    """One reviewed exact transcript and its already-rendered visual card(s).

    The caller chooses a language allowed by the exam, never by auto detection.
    weights optionally map the spoken material to successive display cards; these
    are approximate visual cue weights, not claimed word-level alignment.
    min_seconds and the minimum 2s per card preserve readability. Speech is never
    cut to fit a shorter card, and a speed above the approved 1.18x is forbidden.
    """
    transcript: str
    visual_frames: tuple
    language: str = "en"
    min_seconds: float = 0
    weights: tuple[float, ...] = ()
    speed: float = 1.0
    motion_review: MotionAdmission | None = None


@dataclass(frozen=True)
class CountdownPhase:
    """Exactly 15 visual cards containing the 15,14,...,1 countdown."""
    visual_frames: tuple


@dataclass(frozen=True)
class HoldPhase:
    """Optional final reviewed card(s) shown silently after the last spoken phase."""
    visual_frames: tuple
    seconds: float = 2
    effect: str | None = None


@dataclass(frozen=True)
class SpeechReceipt:
    transcript_sha256: str
    audio_sha256: str
    language: str
    seconds: float


@dataclass(frozen=True)
class MotionReceipt:
    account: str
    source_id: str
    lesson: str
    source: str
    transcript_sha256: str
    frame_counts: tuple[int, ...]
    renderer_sha256: str


@dataclass(frozen=True)
class AssemblyResult:
    path: Path
    seconds: float
    model: str
    voice: str
    speech_requests: int
    phase_seconds: tuple[float, ...]
    speech_receipts: tuple[SpeechReceipt, ...]
    video_sha256: str
    cover_sha256: str | None
    motion_receipt: MotionReceipt | None = None
    final_effect: str | None = None


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _finite(value, low, high):
    return (
        type(value) in (int, float)
        and math.isfinite(value)
        and low <= value <= high
    )


def _validate_transcript(text, language):
    if (
        language not in STYLES
        or not isinstance(text, str)
        or not text.strip()
        or text != text.strip()
        or len(text) > MAX_TRANSCRIPT_CHARS
        or "<" in text or ">" in text  # deliberate speech markup is not a reviewed transcript
        or len(text.split()) < 4
        or len(text.split()) > 300
        or any(ord(c) < 32 and c not in ("\n", "\t") for c in text)
    ):
        raise VoiceError("VOICE_TRANSCRIPT_INVALID")


def _inspect_wav(data: bytes) -> tuple[float, int, int]:
    """Validate complete, non-silent PCM WAV without trusting provider metadata."""
    try:
        if not data.startswith(b"RIFF") or data[8:12] != b"WAVE":
            raise ValueError
        with wave.open(io.BytesIO(data), "rb") as reader:
            channels = reader.getnchannels()
            rate = reader.getframerate()
            count = reader.getnframes()
            if (
                reader.getcomptype() != "NONE"
                or reader.getsampwidth() != 2
                or channels not in (1, 2)
                or not 16_000 <= rate <= 48_000
                or not 0.75 <= count / rate <= MAX_WAV_SECONDS
            ):
                raise ValueError
            pcm = reader.readframes(count)
            if len(pcm) != count * channels * 2:
                raise ValueError
        samples = array.array("h")
        samples.frombytes(pcm)
        if sys.byteorder != "little":
            samples.byteswap()
        # Lightweight sanity check, not speech recognition.
        sampled = samples[::8]
        if (
            not sampled
            or max(sampled) - min(sampled) < 250
            or math.sqrt(sum(n*n for n in sampled) / len(sampled)) < 35
        ):
            raise ValueError
        return count / rate, channels, rate
    except (ValueError, EOFError, wave.Error, OverflowError, TypeError, ZeroDivisionError):
        raise VoiceError("VOICE_AUDIO_INVALID") from None


def _wav_from_response(raw: bytes, text: str) -> bytes:
    try:
        if len(raw) > MAX_RESPONSE_BYTES:
            raise ValueError
        response = json.loads(raw)
        if response.get("error") or response.get("status") not in (None, "completed", "COMPLETED"):
            raise ValueError
        blocks = [
            block for step in response.get("steps", [])
            if step.get("type") == "model_output"
            for block in step.get("content", [])
            if block.get("type") == "audio"
        ]
        if len(blocks) != 1 or not isinstance(blocks[0].get("data"), str):
            raise ValueError
        data = base64.b64decode(blocks[0]["data"], validate=True)
        duration, _, _ = _inspect_wav(data)
        # Reject obviously too-short output: 7 words/s is deliberately generous.
        # This cannot prove word-for-word fidelity; the transcript remains exact.
        if duration < len(text.split()) / 7:
            raise ValueError
        return data
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError, VoiceError):
        raise VoiceError("VOICE_RESPONSE_INVALID") from None


class VoiceClient:
    """Single-use, explicit free-tier authorization, one HTTP POST per phase.

    reserve_calls(n) must return literal True only after a durable atomic reservation
    against the caller's reviewed free-project allowance. It runs once for the whole
    Reel before any speech call. A failed/unknown attempt is still charged to that
    reservation. Local limit is independent of the durable accounting requirement.
    No redirect, retry, model substitution, fallback voice or paid upgrade.
    """

    def __init__(self, api_key: str, *, free_tier_confirmed: bool = False,
                 reserve_calls: Callable[[int], bool] | None = None,
                 call_limit: int = MAX_REQUESTS_PER_REEL, opener=None):
        if free_tier_confirmed is not True or not callable(reserve_calls):
            raise VoiceError("VOICE_FREE_TIER_CONFIRMATION_REQUIRED")
        if not isinstance(api_key, str) or not api_key or api_key != api_key.strip():
            raise VoiceError("VOICE_KEY_UNAVAILABLE")
        if type(call_limit) is not int or not 1 <= call_limit <= MAX_REQUESTS_PER_REEL:
            raise VoiceError("VOICE_CALL_LIMIT_INVALID")
        self._api_key = api_key
        self._reserve_calls = reserve_calls
        self._call_limit = call_limit
        self._opener = opener if opener is not None else urllib.request.build_opener(NoRedirect())
        self._started = False
        self._attempted = 0

    @property
    def attempted(self) -> int:
        return self._attempted

    def generate_many(self, phases: tuple[SpeechPhase, ...]) -> tuple[bytes, ...]:
        if self._started or not 1 <= len(phases) <= self._call_limit:
            raise VoiceError("VOICE_BUDGET_LIMIT_REACHED")
        for phase in phases:
            if not isinstance(phase, SpeechPhase):
                raise VoiceError("VOICE_PHASE_INVALID")
            _validate_transcript(phase.transcript, phase.language)
        self._started = True
        try:
            approved = self._reserve_calls(len(phases))
        except Exception:
            raise VoiceError("VOICE_BUDGET_RESERVATION_FAILED") from None
        if approved is not True:
            raise VoiceError("VOICE_BUDGET_RESERVATION_DENIED")
        return tuple(self._generate(phase) for phase in phases)

    def _generate(self, phase: SpeechPhase) -> bytes:
        payload = {
            "model": MODEL,
            "input": [{
                "type": "user_input",
                "content": [{
                    "type": "text",
                    "text": phase.transcript,
                    "annotations": [{
                        "type": "speech_metadata",
                        "style": STYLES[phase.language],
                    }],
                }],
            }],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": VOICE}]},
        }
        req = urllib.request.Request(
            ENDPOINT,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json", "x-goog-api-key": self._api_key},
            method="POST",
        )
        self._attempted += 1
        try:
            with self._opener.open(req, timeout=100) as response:
                raw = response.read(MAX_RESPONSE_BYTES + 1)
        except urllib.error.HTTPError as exc:
            if exc.code == 429:
                raise VoiceError("VOICE_QUOTA_EXHAUSTED") from None
            raise VoiceError("VOICE_HTTP_" + str(exc.code)) from None
        except Exception:
            # HTTP client exceptions can embed raw body fragments; never log them.
            raise VoiceError("VOICE_CONNECTION_FAILED") from None
        return _wav_from_response(raw, phase.transcript)


def _validate_plan(phases, resolution, allow_single_question_preview=False):
    if not isinstance(phases, (tuple, list)) or len(phases) < 1 or len(phases) > 6:
        raise VoiceError("VOICE_PLAN_INVALID")
    if (
        not isinstance(resolution, tuple)
        or len(resolution) != 2
        or any(type(n) is not int or n <= 0 or n % 2 for n in resolution)
        or resolution[0] * 16 != resolution[1] * 9
        or resolution[0] > 1080
    ):
        raise VoiceError("VOICE_RESOLUTION_INVALID")
    shape = tuple(type(p) for p in phases)
    concept = (SpeechPhase,)
    quiz = (SpeechPhase, CountdownPhase, SpeechPhase, SpeechPhase, CountdownPhase)
    # One question + explanation is admitted only as a preview caller shape.
    preview = (SpeechPhase, CountdownPhase, SpeechPhase)
    allowed = (concept, quiz, concept+(HoldPhase,), quiz+(HoldPhase,))
    if allow_single_question_preview is True:
        allowed += (preview, preview+(HoldPhase,))
    if shape not in allowed:
        raise VoiceError("VOICE_PLAN_ORDER_INVALID")
    for index,phase in enumerate(phases):
        frames = phase.visual_frames
        if not isinstance(frames, (tuple, list)) or not 1 <= len(frames) <= 20:
            raise VoiceError("VOICE_FRAME_COUNT_INVALID")
        has_motion = any(type(frame) is MotionCard for frame in frames)
        if has_motion or (isinstance(phase, SpeechPhase) and phase.motion_review is not None):
            # Motion is admitted only for a complete concept or the first
            # answer explanation. Never obscure question/options or countdowns.
            concept_motion = shape in (concept, concept+(HoldPhase,)) and index==0
            first_answer_motion = shape in (quiz,quiz+(HoldPhase,)) and index==2
            if not isinstance(phase, SpeechPhase) or not (concept_motion or first_answer_motion):
                raise VoiceError("VOICE_MOTION_PHASE_INVALID")
            try:
                validate_motion(phase)
            except (MotionError, TypeError, ValueError) as e:
                raise VoiceError("VOICE_MOTION_ADMISSION_INVALID") from None
        if isinstance(phase, SpeechPhase):
            _validate_transcript(phase.transcript, phase.language)
            if not _finite(phase.min_seconds, 0, MAX_WAV_SECONDS) or not _finite(phase.speed, 1, 1.18):
                raise VoiceError("VOICE_TIMING_INVALID")
            if phase.weights and (
                len(phase.weights) != len(frames)
                or any(not _finite(w, 0.0001, 100_000) for w in phase.weights)
            ):
                raise VoiceError("VOICE_CUE_WEIGHTS_INVALID")
        elif isinstance(phase, CountdownPhase):
            if len(frames) != COUNTDOWN_SECONDS:
                raise VoiceError("VOICE_COUNTDOWN_INVALID")
        elif len(frames) != 1 or not _finite(phase.seconds, 1, 10) or phase.effect not in (None,"clap","pop"):
            raise VoiceError("VOICE_HOLD_INVALID")
    if sum(len(phase.visual_frames) for phase in phases) > 64:
        raise VoiceError("VOICE_FRAME_COUNT_INVALID")


def _save_frame(source, target: Path, resolution):
    try:
        if type(source) is MotionCard:
            render_motion(source,0.0,resolution,narrated=True).save(target,format="PNG")
        elif isinstance(source, Image.Image):
            if source.size != resolution:
                raise ValueError
            source.convert("RGB").save(target, format="PNG")
        else:
            with Image.open(source) as im:
                if im.size != resolution:
                    raise ValueError
                im.convert("RGB").save(target, format="PNG")
    except (OSError, ValueError, TypeError, Image.DecompressionBombError):
        raise VoiceError("VOICE_FRAME_INVALID") from None


def _run(cmd, *, timeout):
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        raise VoiceError("VOICE_MEDIA_PROCESSING_FAILED") from None


def _retime(raw: bytes, speed, tmp: Path, i: int) -> tuple[bytes, float]:
    source = tmp / f"voice-{i}.wav"
    dest = tmp / f"retimed-{i}.wav"
    source.write_bytes(raw)
    original_seconds, _, _ = _inspect_wav(raw)
    _run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(source), "-af", f"atempo={speed:.6f},highpass=f=70,alimiter=limit=0.92",
        "-ar", str(RATE), "-ac", "1", "-c:a", "pcm_s16le", str(dest),
    ], timeout=40)
    adjusted = dest.read_bytes()
    seconds, channels, rate = _inspect_wav(adjusted)
    if channels != 1 or rate != RATE or abs(seconds - original_seconds/speed) > .18:
        raise VoiceError("VOICE_RETIMING_INVALID")
    with wave.open(io.BytesIO(adjusted), "rb") as w:
        pcm = w.readframes(w.getnframes())
    return pcm, seconds


def _speech_frame_counts(phase: SpeechPhase, samples: int):
    n = len(phase.visual_frames)
    # Each visual gets at least two seconds; audio never gets cut to fit.
    total = max(math.ceil(samples / SAMPLES_PER_FRAME),
                math.ceil(phase.min_seconds * FPS), 2 * FPS * n)
    base = [2 * FPS] * n
    rest = total - sum(base)
    weights = phase.weights or (1,) * n
    portions = [rest * w / sum(weights) for w in weights]
    counts = [math.floor(p) for p in portions]
    for i in sorted(range(n), key=lambda i: (-(portions[i]-counts[i]), i))[:rest-sum(counts)]:
        counts[i] += 1
    return tuple(a+b for a, b in zip(base, counts))


def _countdown_pcm() -> bytes:
    """Original repository's dry procedural tick, with no chord/music/reveal.

    The 1120Hz transient and last-3-second extra tick derive from the existing
    Exams synth_audio countdown only. Speech/answer phases never call this.
    """
    samples = array.array("f", [0.0]) * (COUNTDOWN_SECONDS * RATE)
    def add(at, duration, volume, decay, harmonic):
        start = round(at * RATE)
        for j in range(min(round(duration * RATE), len(samples)-start)):
            z = j / RATE
            env = min(1, z/.009) * min(1, (duration-z)/.02) * math.exp(-z*decay)
            samples[start+j] += volume*env*(math.sin(2*math.pi*1120*z)+harmonic*math.sin(4*math.pi*1120*z))
    for second in range(COUNTDOWN_SECONDS):
        add(second+.03,.075,.17,48,.15)
    for second in range(COUNTDOWN_SECONDS-3, COUNTDOWN_SECONDS):
        add(second+.53,.07,.13,52,.12)
    pcm = array.array("h", (round(s*32767) for s in samples))
    if sys.byteorder != "little":
        pcm.byteswap()
    return pcm.tobytes()


def _hold_pcm(count, effect):
    if effect is None:
        return b"\0\0" * (count*SAMPLES_PER_FRAME)
    # A HoldPhase is an independent final visual transition. Leave >=80ms
    # before/after the effect even across the immediately preceding phase.
    seconds=count/FPS
    if effect not in ("clap","pop") or seconds < 1:
        raise VoiceError("VOICE_TRANSITION_INVALID")
    try:
        data=pcm16(render_effects(seconds,(Cue(effect,.15,.30),)))
        if len(data)!=count*SAMPLES_PER_FRAME:
            raise ValueError
        if sys.byteorder!="little":
            data.byteswap()
        return data.tobytes()
    except (ValueError,TypeError):
        raise VoiceError("VOICE_TRANSITION_INVALID") from None


def _verify_motion_output(candidate, tmp, samples, resolution):
    """Read actual decoded frames. Compare sampled scenes against exact
    rendered PNGs, and confirm geometry changes inside every sampled scene.
    This is frame/visual validation, not word-level speech synchronization.
    """
    for first, last in samples:
        decoded=[]
        for time_frame,name in (first,last):
            try:
                raw=subprocess.check_output(["ffmpeg","-v","error","-ss",f"{(time_frame+.3)/FPS:.9f}",
                          "-i",str(candidate),"-frames:v","1","-f","image2pipe","-vcodec","png","-"],
                          stderr=subprocess.DEVNULL,timeout=25)
                with Image.open(io.BytesIO(raw)) as im, Image.open(tmp/name) as exp:
                    if im.size!=resolution: raise ValueError
                    actual=im.convert("RGB")
                    expected=exp.convert("RGB")
                    if sum(ImageStat.Stat(ImageChops.difference(actual.resize((90,160)),expected.resize((90,160)))).mean)/3>8:
                        raise ValueError
                    decoded.append(actual)
            except (ValueError,OSError,subprocess.SubprocessError):
                raise VoiceError("VOICE_MOTION_FRAME_READBACK_FAILED") from None
        w,h=resolution
        geo=(0,round(h*.22),w,round(h*.83))
        if ImageChops.difference(decoded[0].crop(geo),decoded[1].crop(geo)).getbbox() is None:
            raise VoiceError("VOICE_MOTION_STATIC_OUTPUT")


def _mp4_boxes(reader, start, end):
    position = start
    while position + 8 <= end:
        reader.seek(position)
        header = reader.read(8)
        size, kind = struct.unpack(">I4s", header)
        header_length = 8
        if size == 1:
            size, = struct.unpack(">Q", reader.read(8))
            header_length = 16
        elif size == 0:
            size = end - position
        if size < header_length or position + size > end:
            raise ValueError
        yield kind, position + header_length, position + size
        position += size
    if position != end:
        raise ValueError


def _check_mp4_layout(path):
    # Progressive download layout; reject unsupported edit lists in all tracks.
    with path.open("rb") as reader:
        boxes = list(_mp4_boxes(reader, 0, path.stat().st_size))
        kinds = [b[0] for b in boxes]
        if kinds.count(b"moov") != 1 or b"mdat" not in kinds or kinds.index(b"moov") > kinds.index(b"mdat"):
            raise ValueError
        moov = boxes[kinds.index(b"moov")]
        tracks = [box for box in _mp4_boxes(reader, moov[1], moov[2]) if box[0] == b"trak"]
        if len(tracks) != 2 or any(
            box[0] == b"edts" for track in tracks for box in _mp4_boxes(reader, track[1], track[2])
        ):
            raise ValueError


def _verify_video(path: Path, resolution, seconds):
    try:
        if not path.is_file() or not 0 < path.stat().st_size < 95_000_000:
            raise ValueError
        _check_mp4_layout(path)
        raw = subprocess.check_output([
            "ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)
        ], timeout=20)
        info = json.loads(raw)
        video = [s for s in info["streams"] if s["codec_type"] == "video"]
        audio = [s for s in info["streams"] if s["codec_type"] == "audio"]
        if (
            len(video) != 1 or len(audio) != 1 or len(info["streams"]) != 2
            or video[0]["codec_name"] != "h264" or audio[0]["codec_name"] != "aac"
            or (video[0]["width"], video[0]["height"]) != resolution
            or video[0]["r_frame_rate"] != "30/1"
            or video[0]["avg_frame_rate"] != "30/1"
            or int(video[0]["nb_frames"]) != round(seconds*FPS)
            or video[0]["pix_fmt"] != "yuv420p"
            or video[0].get("field_order") not in ("progressive", "unknown")
            or int(audio[0]["sample_rate"]) != RATE or audio[0]["channels"] != 2
            or not 0 < int(audio[0]["bit_rate"]) <= 160000
            or abs(float(info["format"]["duration"])-seconds) > .15
            or abs(float(audio[0]["duration"])-seconds) > .15
            or abs(float(video[0]["duration"])-seconds) > .15
        ):
            raise ValueError
    except (OSError, ValueError, TypeError, KeyError, struct.error, subprocess.SubprocessError):
        raise VoiceError("VOICE_ENCODE_VERIFICATION_FAILED") from None


def assemble_reel(phases, output_path, client: VoiceClient, *,
                  cover_path=None, resolution=DEFAULT_RESOLUTION,
                  allow_single_question_preview=False) -> AssemblyResult:
    """Assemble a checked concept or quiz with exactly 15s post-narration countdowns.

    All visual files are checked before any call. A speech error aborts the
    entire candidate; no output/cover is supplied and the caller must not publish
    a silent/legacy fallback. Output filenames must not exist in advance.
    """
    _validate_plan(phases, resolution, allow_single_question_preview)
    output = Path(output_path)
    cover = None if cover_path is None else Path(cover_path)
    if output.exists() or (cover is not None and (cover == output or cover.exists())):
        raise VoiceError("VOICE_FRESH_OUTPUT_REQUIRED")
    output.parent.mkdir(parents=True, exist_ok=True)
    if cover is not None:
        cover.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="narrated-reel-", dir=output.parent) as td:
        tmp = Path(td).resolve()
        phase_files = []
        motion_receipt = None
        motion_samples = []
        final_effect = None
        frame_index = 0
        for phase in phases:
            names = []
            for source in phase.visual_frames:
                name = f"card-{frame_index:02}.png"
                _save_frame(source, tmp/name, resolution)
                names.append(name)
                frame_index += 1
            phase_files.append(names)
        spoken = tuple(p for p in phases if isinstance(p, SpeechPhase))
        raws = client.generate_many(spoken)
        pcm_path = tmp/"timeline.wav"
        lines = ["ffconcat version 1.0"]
        receipts = []
        phase_seconds = []
        elapsed_frames = 0
        speech_index = 0
        with wave.open(str(pcm_path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            for phase, names in zip(phases, phase_files):
                if isinstance(phase, SpeechPhase):
                    raw = raws[speech_index]
                    pcm, original_adjusted = _retime(raw, phase.speed, tmp, speech_index)
                    samples = len(pcm)//2
                    counts = _speech_frame_counts(phase, samples)
                    length = sum(counts)*SAMPLES_PER_FRAME
                    if phase.motion_review is not None:
                        # Never pad, speed up, or truncate speech to fake 50-60s.
                        hold_frames=sum(math.ceil(p.seconds*FPS) for p in phases if isinstance(p,HoldPhase))
                        if len(spoken)==1:
                            if not 50 <= (sum(counts)+hold_frames)/FPS <= 60:
                                raise VoiceError("VOICE_MOTION_CONCEPT_DURATION")
                        elif not 10 <= sum(counts)/FPS <= 30 or min(counts)<FPS:
                            raise VoiceError("VOICE_MCQ_MOTION_DURATION")
                        if abs(sum(counts)/FPS-samples/RATE) > .05:
                            raise VoiceError("VOICE_MOTION_SPEECH_PAD")
                        admission=phase.motion_review
                        import social_visuals.concept_3d as renderer
                        motion_receipt=MotionReceipt(admission.account,admission.source_id,admission.lesson,admission.source,
                            admission.transcript_sha256,tuple(counts),_sha(Path(renderer.__file__).read_bytes()))
                    assert samples <= length
                    wav_data = pcm + b"\0\0" * (length-samples)
                    receipts.append(SpeechReceipt(
                        _sha(phase.transcript.encode("utf-8")), _sha(raw),
                        phase.language, original_adjusted,
                    ))
                    speech_index += 1
                elif isinstance(phase, CountdownPhase):
                    counts = (FPS,) * COUNTDOWN_SECONDS
                    wav_data = _countdown_pcm()
                else:
                    counts = (math.ceil(phase.seconds*FPS),)
                    final_effect=phase.effect
                    wav_data = _hold_pcm(counts[0],phase.effect)
                elapsed_frames += sum(counts)
                if elapsed_frames > MAX_REEL_SECONDS*FPS:
                    raise VoiceError("VOICE_REEL_TOO_LONG")
                phase_seconds.append(sum(counts)/FPS)
                if len(wav_data) != sum(counts)*SAMPLES_PER_FRAME*2:
                    raise VoiceError("VOICE_TIMELINE_INVALID")
                w.writeframes(wav_data)
                phase_start=elapsed_frames-sum(counts)
                for j,(name,count,source) in enumerate(zip(names,counts,phase.visual_frames)):
                    if type(source) is MotionCard:
                        try:
                            expanded=expand_card(source,count,resolution,tmp,f"motion-{j:02}",narrated=True)
                        except (MotionError,ValueError,OSError):
                            raise VoiceError("VOICE_MOTION_RENDER_FAILED") from None
                        if sum(n for _,n in expanded)!=count:
                            raise VoiceError("VOICE_MOTION_FRAME_COUNT_INVALID")
                        offsets=[];offset=0
                        for real_name,n in expanded:
                            offsets.append((phase_start+offset,real_name))
                            offset+=n
                            lines += [f"file '{real_name}'","option framerate 30",f"duration {n/FPS:.9f}"]
                        motion_samples.append((offsets[len(offsets)//5],offsets[4*len(offsets)//5]))
                        name=expanded[-1][0]
                    else:
                        lines += [f"file '{name}'","option framerate 30",f"duration {count/FPS:.9f}"]
                    phase_start+=count
        # The last duplicate + tpad guarantees final still covers padded audio.
        lines += [f"file '{name}'", "option framerate 30"]
        manifest = tmp/"timeline.ffconcat"
        manifest.write_text("\n".join(lines)+"\n", encoding="utf-8")
        seconds = elapsed_frames/FPS
        candidate = tmp/"candidate.mp4"
        _run([
            "ffmpeg","-hide_banner","-loglevel","error","-y",
            "-f","concat","-safe","0","-i",str(manifest),"-i",str(pcm_path),
            "-vf","fps=30,tpad=stop_mode=clone:stop_duration=0.2",
            "-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p",
            "-flags","+cgop","-g","60","-maxrate","8M","-bufsize","16M",
            "-c:a","aac","-b:a","128k","-ar",str(RATE),"-ac","2",
            "-movflags","+faststart","-use_editlist","0","-t",f"{seconds:.9f}","-threads","2",str(candidate),
        ], timeout=240)
        _verify_video(candidate, resolution, seconds)
        if motion_samples:
            _verify_motion_output(candidate,tmp,motion_samples,resolution)
        cover_digest = None
        if cover is not None:
            cover_candidate = tmp/"cover.jpg"
            with Image.open(tmp/phase_files[0][0]) as im:
                im.convert("RGB").save(cover_candidate, quality=93, subsampling=0)
            cover_digest = _sha(cover_candidate.read_bytes())
            os.replace(cover_candidate, cover)
        video_digest = _sha(candidate.read_bytes())
        os.replace(candidate, output)
    return AssemblyResult(output, seconds, MODEL, VOICE, client.attempted,
                          tuple(phase_seconds), tuple(receipts), video_digest, cover_digest, motion_receipt, final_effect)
