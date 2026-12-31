"""Deterministic frame-aligned sound design, with PCM-measured quiet guards.

No word timestamps are inferred from speech weights; only actual visual frame
starts provided by the assembler can request effects. Quiet is measured on
the original 48 kHz mono PCM, including an 80ms guard. No cue is shifted or
made louder to fit; a missing safe gap skips the cue without changing timing.
"""
from array import array
from dataclasses import dataclass
import sys
from social_motion.effects import RATE, GUARD, _sfx, pcm16

DURATIONS = {"tap": .12, "pop": .16, "whoosh": .30, "impact": .26, "emphasis": .16}
QUIET_PEAK = 24  # Full-scale PCM16: about -63dBFS.
QUIET_RMS = 8
GUARD_SAMPLES = round(GUARD * RATE)

@dataclass(frozen=True)
class VisualEvent:
    kind: str
    sample: int

@dataclass(frozen=True)
class EventReceipt:
    kind: str
    sample: int
    status: str

def _pcm(data):
    if not isinstance(data, bytes) or len(data)%2:
        raise ValueError("invalid PCM")
    track = array("h")
    track.frombytes(data)
    if sys.byteorder != "little":
        track.byteswap()
    return track

def _bytes(track):
    if sys.byteorder != "little":
        track = array("h", track)
        track.byteswap()
    return track.tobytes()

def _quiet(samples):
    return (not samples or (
        max(map(abs, samples)) <= QUIET_PEAK and
        sum(s*s for s in samples) <= len(samples)*QUIET_RMS**2
    ))

def mix_visual_events(data, events, countdown_ranges=()):
    """Overlay only admitted finite cues at exact frame starts in measured quiet.

    Inputs/outputs are little-endian mono PCM16. Adjacent admitted effects and
    countdowns are not overlapped; voice is never attenuated, compressed,
    shifted, clipped or cut. Output duration is byte-identical to original.
    """
    source = _pcm(data)
    combined = array("h", source)
    n = len(source)
    countdown_ranges = tuple(countdown_ranges)
    for a,b in countdown_ranges:
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= n:
            raise ValueError("invalid countdown range")
    if any(countdown_ranges[i][0] < countdown_ranges[i-1][1] for i in range(1,len(countdown_ranges))):
        raise ValueError("overlapping or unordered countdown ranges")
    receipts = []
    admitted_end = -GUARD_SAMPLES
    previous = -1
    for event in events:
        if (not isinstance(event, VisualEvent) or not isinstance(event.kind,str) or event.kind not in DURATIONS or
            type(event.sample) is not int or not previous < event.sample < n):
            raise ValueError("invalid or unordered visual event")
        start = previous = event.sample
        stop = start + round(DURATIONS[event.kind]*RATE)
        reason = None
        if stop+GUARD_SAMPLES > n:
            reason = "out-of-bounds"
        elif any(start < b and a < stop for a,b in countdown_ranges):
            reason = "countdown"
        elif start-GUARD_SAMPLES < admitted_end:
            reason = "near-effect"
        elif not _quiet(source[max(0,start-GUARD_SAMPLES):stop+GUARD_SAMPLES]):
            reason = "speech-or-noise"
        if reason:
            receipts.append(EventReceipt(event.kind,start,reason))
            continue
        effect = pcm16(_sfx(event.kind,DURATIONS[event.kind]))
        for i,v in enumerate(effect,start):
            value = combined[i] + v
            if not -32768 <= value <= 32767:
                raise ValueError("effect clipping")
            combined[i] = value
        admitted_end = stop
        receipts.append(EventReceipt(event.kind,start,"mixed"))
    return _bytes(combined), tuple(receipts)

def thinking_pcm(seconds):
    """Soft original noise taps preserve the existing countdown cadence."""
    if type(seconds) is not int or not 1 <= seconds <= 15:
        raise ValueError("invalid countdown")
    track = array("h",[0])*(seconds*RATE)
    tick = pcm16(_sfx("tick",.045))
    for second in range(seconds):
        start = second*RATE+round(.03*RATE)
        track[start:start+len(tick)] = tick
        if second >= seconds-3 and seconds == 15:
            extra = second*RATE+round(.53*RATE)
            track[extra:extra+len(tick)] = tick
    return _bytes(track)
