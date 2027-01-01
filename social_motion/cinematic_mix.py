"""Offline original stereo Foley/cue prototype; never called by live publishers.

Produces non-musical effects only. No samples fetched, no AI provider,
no audio recording or copied melody. Existing production effects unchanged.
"""
from __future__ import annotations
from array import array
from dataclasses import dataclass
from hashlib import sha256
import argparse
import json
import math
from pathlib import Path
import random
import sys
import wave

RATE=48000
VERSION="original-foley-v1"
MAX_SECONDS=90
GUARD=.08
PEAK=10**(-2/20)
KINDS={
    "wind":("ambience",.2,90), "insect":("ambience",.12,3),
    "footstep":("foley",.12,.6), "cloth":("foley",.08,.9),
    "metal_clink":("foley",.08,.8), "bell":("foley",.2,3),
    "door_creak":("foley",.15,1.5),
    "clap":("accent",.08,.5), "pop":("accent",.07,.5),
    "whoosh":("accent",.15,.8), "impact":("accent",.08,.6),
    "tick":("timer",.015,.08),
}
@dataclass(frozen=True)
class Cue:
    kind:str
    start:float
    duration:float
    db:float
    pan:float
    seed:int
    purpose:str

def n(t):return round(t*RATE)
def level(db):return 10**(db/20)
def finite(x):return type(x) in (float,int) and math.isfinite(x)
def overlap(a,b):return a[0]<b[1] and b[0]<a[1]
def valid_range(a,b,total):
    return finite(a) and finite(b) and 0<=a<b<=total

def validate(total,cues,voice=(),countdown=None):
    if not finite(total) or not .2<=total<=MAX_SECONDS:raise ValueError("invalid duration")
    if len(cues)>180 or len(voice)>100:raise ValueError("oversized cue plan")
    if any(not valid_range(a,b,total) for a,b in voice):raise ValueError("invalid spoken window")
    if any(overlap(a,b) for i,a in enumerate(voice) for b in voice[i+1:]):raise ValueError("overlapping spoken windows")
    protected=[(max(0,a-GUARD),min(total,b+GUARD)) for a,b in voice]
    if countdown is not None:
        if not valid_range(*countdown,total) or abs(countdown[1]-countdown[0]-15)>.0001:raise ValueError("countdown must stay fifteen seconds")
        if any(overlap(countdown,v) for v in protected):raise ValueError("countdown intersects speech")
    for cue in cues:
        if not isinstance(cue,Cue) or cue.kind not in KINDS:raise ValueError("unrecognized original effect")
        layer,lo,hi=KINDS[cue.kind]
        if (not finite(cue.duration) or not lo<=cue.duration<=hi
            or not valid_range(cue.start,cue.start+cue.duration,total)
            or not finite(cue.pan) or not -1<=cue.pan<=1
            or not finite(cue.db) or not -50<=cue.db<=-6
            or type(cue.seed) is not int or not 0<=cue.seed<2**31
            or type(cue.purpose) is not str or not 1<=len(cue.purpose)<=240):
            raise ValueError("invalid cue")
        interval=(cue.start,cue.start+cue.duration)
        if layer=="accent" and any(overlap(interval,v) for v in protected):
            raise ValueError("creator accent intersects protected speech")
        if layer=="timer":
            if countdown is None or not countdown[0]<=interval[0]<interval[1]<=countdown[1]:
                raise ValueError("tick outside protected timer")
        elif countdown and overlap(interval,countdown):
            raise ValueError("non-timer effect inside countdown")
    if countdown is not None:
        actual=sorted(n(c.start) for c in cues if c.kind=="tick")
        expected=[n(countdown[0]+i) for i in range(15)]
        if actual!=expected:raise ValueError("one exact tick at every protected countdown second required")
    accents=[(c.start,c.start+c.duration) for c in cues if KINDS[c.kind][0] in ("accent","timer")]
    if any(overlap(a,b) for i,a in enumerate(accents) for b in accents[i+1:]):raise ValueError("overlapping creator/timer cues")

def synth(cue):
    """Seeded noise, impacts and inharmonic object resonances; not music."""
    samples=n(cue.duration);rng=random.Random(cue.seed)
    out=array("f");slow=fast=grit=0.
    for i in range(samples):
        t=i/RATE;p=i/max(1,samples-1);u=rng.uniform(-1,1)
        slow+=.007*(u-slow);fast+=.09*(u-fast);grit+=.4*(u-grit)
        low=slow;mid=fast-slow;high=grit-fast
        if cue.kind=="wind":
            v=(.85*low+.15*mid)*(.60+.22*math.sin(3.1*t+.3)+.12*math.sin(7.7*t))
        elif cue.kind=="insect":
            # Bursty filtered noise; no pitched birdsong or melody.
            v=high*max(0,math.sin(2*math.pi*13*t))**7*(.65+.35*math.cos(6*t))
        elif cue.kind=="footstep":
            heel=(1-math.exp(-t*95))*math.exp(-t*25)
            toe=0 if t<.065 else (1-math.exp(-(t-.065)*100))*math.exp(-(t-.065)*21)
            v=(.62*mid+.24*high+.14*math.sin(2*math.pi*(78*t-22*t*t)))*(heel+.7*toe)
        elif cue.kind=="cloth":
            v=(.65*mid+.35*high)*math.sin(math.pi*p)**2*(.75+.25*math.sin(36*t))
        elif cue.kind in ("metal_clink","bell"):
            # One physical strike ringing down through inharmonic partials.
            modes=((487,.74,3.6),(796,.34,4.9),(1247,.22,6.0),(1903,.14,8.0),(2851,.06,11.0))
            decay=2.6 if cue.kind=="metal_clink" else 1
            v=sum(w*math.exp(-t*d*decay)*math.sin(2*math.pi*f*t) for f,w,d in modes)
            v=(v+.12*high*math.exp(-t*95))*(1-math.exp(-t*220))
        elif cue.kind=="door_creak":
            v=(.65*mid+.35*high)*(math.sin(math.pi*p)**2)*(.40+.60*max(0,math.sin(34*t)))
        elif cue.kind=="whoosh":
            v=(.68*mid+.32*high)*math.sin(math.pi*p)**2
        elif cue.kind=="clap":
            v=(.25*mid+.75*high)*(math.exp(-t/0.016)+(0 if t<.023 else .65*math.exp(-(t-.023)/.029)))
        elif cue.kind=="pop":
            v=(.65*mid+.35*low)*math.exp(-t/.024)
        elif cue.kind=="impact":
            v=(.7*low+.25*mid+.05*math.sin(2*math.pi*(82*t-18*t*t)))*math.exp(-t/.065)
        else:
            v=(.4*mid+.6*high)*math.exp(-t/.009)
        edge=.035 if KINDS[cue.kind][0]=="ambience" else .005
        out.append(v*max(0,min(1,t/edge,(samples-1-i)/RATE/edge)))
    peak=max(map(abs,out),default=0)
    if not peak:raise ValueError("empty generated effect")
    return array("f",(v*level(cue.db)/peak for v in out))

def duck_gain(t,voice,attenuation=13):
    # Full reduction in the speech interval, smooth .08s approach/release;
    # this uses an independently reviewed cue map, not guessed word alignment.
    depth=level(-attenuation)
    nearest=1.
    for a,b in voice:
        if a<=t<=b:nearest=0.;break
        distance=a-t if t<a else t-b
        nearest=min(nearest,max(0,min(1,distance/GUARD)))
    eased=nearest*nearest*(3-2*nearest)
    return depth+(1-depth)*eased

def read_voice(path,total):
    with wave.open(str(path),"rb") as w:
        channels=w.getnchannels();count=w.getnframes()
        if w.getframerate()!=RATE or w.getsampwidth()!=2 or w.getcomptype()!="NONE" or channels not in (1,2) or not 0<count<=n(total):
            raise ValueError("expected exact reviewed 48kHz PCM16 mono/stereo voice")
        a=array("h");a.frombytes(w.readframes(count))
    if sys.byteorder!="little":a.byteswap()
    if len(a)!=count*channels:raise ValueError("voice truncated")
    if max(map(abs,a),default=0)<250:raise ValueError("voice missing/non-useful level")
    result=array("f",[0])*(2*n(total))
    for i in range(count):
        l=a[i*channels]/32768;r=a[i*channels+channels-1]/32768
        result[2*i]=l;result[2*i+1]=r
    return result

def mix(total,cues,voice=(),countdown=None,voice_pcm=None):
    validate(total,cues,voice,countdown)
    if voice and voice_pcm is None:raise ValueError("spoken intervals require actual reviewed voice samples")
    if voice_pcm is not None and (not voice or len(voice_pcm)!=2*n(total)):
        raise ValueError("voice timing/length does not match plan")
    length=n(total);fx=array("f",[0])*(length*2)
    for cue in cues:
        values=synth(cue);start=n(cue.start)
        # Equal-power pan; stable center for narrator and soft normalized stereo ambience.
        angle=(cue.pan+1)*math.pi/4
        l,r=math.cos(angle),math.sin(angle)
        layer=KINDS[cue.kind][0]
        for i,value in enumerate(values):
            j=start+i
            if j>=length:break
            duck=duck_gain(j/RATE,voice) if layer in ("ambience","foley") and voice else 1.
            fx[2*j]+=value*l*duck;fx[2*j+1]+=value*r*duck
    raw=array("f",fx)
    if voice_pcm is not None:
        if any(not math.isfinite(v) or abs(v)>1 for v in voice_pcm):raise ValueError("voice out of bounds")
        # Do not make foreground voice quieter to compensate for effects:
        # shrink the whole effects bus only, leaving voice samples intact.
        if max(map(abs,voice_pcm),default=0)>PEAK:raise ValueError("review voice headroom before mixing")
        gain=1.
        for v,e in zip(voice_pcm,fx):
            if e>0:gain=min(gain,(PEAK-v)/e)
            elif e<0:gain=min(gain,(-PEAK-v)/e)
        gain=max(0,min(1,gain))
        raw=array("f",(v+e*gain for v,e in zip(voice_pcm,fx)))
    else:
        peak=max(map(abs,raw),default=0)
        gain=min(1,PEAK/max(1e-10,peak))
        raw=array("f",(x*gain for x in raw))
    return raw,gain

def metrics(track):
    peak=max(map(abs,track),default=0);rms=math.sqrt(sum(x*x for x in track)/max(1,len(track)))
    db=lambda v:round(20*math.log10(v),2) if v>0 else None
    return {"sample_peak_dbfs":db(peak),"sample_rms_dbfs":db(rms),
            "stereo_different":any(abs(track[i]-track[i+1])>1e-5 for i in range(0,len(track),2))}
def write_wav(path,track):
    if path.exists():raise ValueError("fresh output required")
    if any(not math.isfinite(v) or abs(v)>PEAK+1e-6 for v in track):raise ValueError("mix clips or exceeds headroom")
    data=array("h",(round(x*32767) for x in track))
    if sys.byteorder!="little":data.byteswap()
    with path.open("xb") as f:
        with wave.open(f,"wb") as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(data.tobytes())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--plan",type=Path,required=True);ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--voice",type=Path)
    args=ap.parse_args()
    plan=json.loads(args.plan.read_text())
    if set(plan)!={"duration","asset_rights","source_sha256","cue_note","voice_windows","countdown","cues"}:
        raise ValueError("reviewed plan schema required")
    if plan["asset_rights"]!="original procedurally generated non-musical Foley" or not isinstance(plan["source_sha256"],str) or len(plan["source_sha256"])!=64 or any(c not in "0123456789abcdef" for c in plan["source_sha256"]):
        raise ValueError("source and original effect rights required")
    total=plan["duration"];voice=tuple(tuple(x) for x in plan["voice_windows"])
    countdown=tuple(plan["countdown"]) if plan["countdown"] else None
    cues=tuple(Cue(**x) for x in plan["cues"])
    validate(total,cues,voice,countdown)
    pcm=read_voice(args.voice,total) if args.voice is not None else None
    mixdata,gain=mix(total,cues,voice,countdown,pcm)
    receipt=args.out.with_suffix(".receipt.json")
    if receipt.exists():raise ValueError("fresh receipt required")
    write_wav(args.out,mixdata)
    data={"version":VERSION,"sample_rate":RATE,"channels":2,"frames":len(mixdata)//2,
        "duration":total,"source_sha256":plan["source_sha256"],"plan_sha256":sha256(args.plan.read_bytes()).hexdigest(),
        "generator_sha256":sha256(Path(__file__).read_bytes()).hexdigest(),"wav_sha256":sha256(args.out.read_bytes()).hexdigest(),
        "voice_sha256":sha256(args.voice.read_bytes()).hexdigest() if args.voice else None,"effects_gain":gain,
        "voice":"reviewed voice supplied" if args.voice else "none—SFX-only review","music":False,
        "asset_rights":plan["asset_rights"],"cue_note":plan["cue_note"],"cues":plan["cues"],"metrics":metrics(mixdata),
        "note":"PCM measurements are not LUFS/true peak. Verify decoded AAC, playback, timing and rights before separate publication review."}
    receipt.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(data["metrics"]))

if __name__=="__main__":main()
