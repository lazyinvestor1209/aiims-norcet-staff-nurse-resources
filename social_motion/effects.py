"""Original non-musical visual event effects; no fetched audio or samples."""
from array import array
from dataclasses import dataclass
import math
import random
import wave

RATE = 48000
PEAK_DB = {"clap": -23, "pop": -21, "whoosh": -23, "impact": -19, "tick": -29, "tap": -24, "emphasis": -23}
GUARD = .08  # seconds reserved on either side of a spoken phrase

@dataclass(frozen=True)
class Cue:
    kind: str
    start: float
    duration: float

def _overlap(a, b):
    return a[0] < b[1] and b[0] < a[1]

def _index(t):
    return round(t * RATE)

def _valid_interval(start, end, total):
    if not all(math.isfinite(t) for t in (start, end, total)) or not 0 <= start < end <= total:
        raise ValueError("invalid interval")

def validate_plan(total, cues, voice, countdown=None):
    """Cue placement is absolute, never changes question or reveal boundaries."""
    if not math.isfinite(total) or not .2 <= total <= 180:
        raise ValueError("invalid duration")
    for a, b in voice:
        _valid_interval(a, b, total)
    if countdown is not None:
        a, b = countdown
        _valid_interval(a, b, total)
        if any(_overlap(countdown, (max(0, x-GUARD), min(total, y+GUARD))) for x, y in voice):
            raise ValueError("countdown conflicts with speech")
    intervals = []
    for cue in cues:
        if cue.kind not in PEAK_DB or cue.kind == "tick" or not .08 <= cue.duration <= 1:
            raise ValueError("invalid transition cue")
        interval = (cue.start, cue.start + cue.duration)
        _valid_interval(*interval, total)
        if any(_overlap(interval, (max(0, x-GUARD), min(total, y+GUARD))) for x, y in voice):
            raise ValueError("cue conflicts with speech")
        if countdown is not None and _overlap(interval, countdown):
            raise ValueError("cue conflicts with countdown")
        if any(_overlap(interval, old) for old in intervals):
            raise ValueError("overlapping transition cues")
        intervals.append(interval)

def _sfx(kind, duration):
    """Seeded filtered noise and short transients, with no samples or music."""
    n = _index(duration)
    rng = random.Random({"clap": 401, "pop": 402, "whoosh": 403, "impact": 404, "tick": 405, "tap": 406, "emphasis": 407}[kind])
    out = array("f")
    lp = smooth = 0.0
    for i in range(n):
        t = i / RATE
        noise = rng.uniform(-1, 1)
        lp += .055 * (noise-lp)
        smooth += .4 * (noise-smooth)
        band = smooth-lp
        if kind == "whoosh":
            v = band * math.sin(math.pi*i/max(1, n-1))**2
        elif kind == "clap":
            v = band * (math.exp(-t/0.018) + (0 if t < .028 else .5*math.exp(-(t-.028)/.028)))
        elif kind == "impact":
            v = (.75*lp + .25*band) * math.exp(-t/.055)
        elif kind == "emphasis":
            v = (.4*lp + .6*band) * (math.exp(-t/.022) + (0 if t < .045 else .35*math.exp(-(t-.045)/.03)))
        elif kind == "tap":
            v = (.45*lp + .55*band) * math.exp(-t/.012)
        elif kind == "pop":
            v = (.65*lp + .35*band) * math.exp(-t/.019)
        else:
            v = band * math.exp(-t/.009)
        # Fade every start/end, no discontinuous digital clicks.
        v *= min(1, i/max(1, _index(.003)), (n-1-i)/max(1, _index(.008)))
        out.append(v)
    peak = max(map(abs, out), default=0)
    gain = 10**(PEAK_DB[kind]/20) / (peak or 1)
    return array("f", (x*gain for x in out))

def render_effects(total, cues, voice=(), countdown=None):
    """Float mono effect track at 48 kHz; silence outside allowed cue intervals."""
    validate_plan(total, cues, voice, countdown)
    track = array("f", [0])*_index(total)
    def add(kind, start, duration):
        values = _sfx(kind, duration)
        first = _index(start)
        for i, x in enumerate(values[:max(0, len(track)-first)]):
            track[first+i] += x
    for cue in cues:
        add(cue.kind, cue.start, cue.duration)
    if countdown:
        start, end = countdown
        # Tick starts at countdown start and NEVER extends past its end.
        for i in range(math.ceil(end-start)):
            t = start+i
            duration = min(.045, end-t)
            if duration >= .012:
                add("tick", t, duration)
    return track

def pcm16(track):
    if any(not math.isfinite(v) or abs(v)>1 for v in track):
        raise ValueError("clipping/nonfinite sample")
    return array("h", (round(x*32767) for x in track))

def write_wav(path, track):
    data = pcm16(track)
    import sys
    if sys.byteorder != "little":
        data.byteswap()
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(data.tobytes())

def accent_progress(t, start, duration):
    """Smoothstep accent ramp; no flashes, text opacity or text movement."""
    if duration <= 0:
        raise ValueError("nonpositive transition")
    p = max(0.0, min(1.0, (t-start)/duration))
    return p*p*(3-2*p)
