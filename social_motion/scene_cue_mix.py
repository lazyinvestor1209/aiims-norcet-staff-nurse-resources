"""Held original non-musical scene Foley/reveal cues, actual PCM-aware mix.
No external assets, music, provider, schedule or publishing.
"""
from __future__ import annotations
import hashlib,json,math
import numpy as np
RATE=48000
PEAK_LIMIT=.92
VOICE_PEAK=.80
# Duration seconds, desired cue:local-voice RMS dB before bounded speech duck,
# max absolute cue RMS, max cue sample peak. These are mix design defaults,
# not published-platform loudness specifications or audibility guarantees.
CUE={
 "clap":(.18,-9,.065,.23),
 "tap":(.13,-11,.052,.19),
 "pop":(.13,-10,.058,.21),
 "swish":(.28,-13,.046,.16),
 "reveal_chime":(.24,-12,.043,.15),
 "list_click":(.07,-12,.045,.16),
 "tick":(.075,-15,.035,.13),
}
PURPOSE={
 "clap":{"answer_reveal","result_reveal","key_point","contrast_reveal"},
 "tap":{"object_interaction","document_reveal","hand_rub"},
 "pop":{"item_reveal","hook","key_point","document_reveal","contrast_reveal"},
 "swish":{"scene_transition","camera_motion","object_motion"},
 "reveal_chime":{"answer_reveal","result_reveal","key_point"},
 "list_click":{"list_item"},
 "tick":{"timer_start","cognitive_pause","countdown_tick"},
}
def db(v):return round(20*math.log10(max(float(v),1e-12)),3)
def rms(x):return float(np.sqrt(np.mean(np.square(x,dtype=np.float64)))) if len(x) else 0.
def peak(x):return float(np.max(np.abs(x))) if len(x) else 0.
def band_noise(rng,n,low,high):
    x=rng.normal(0,1,n);f=np.fft.rfftfreq(n,1/RATE)
    mask=(f/(f+max(low,1)))**2*np.exp(-(f/high)**4)
    return np.fft.irfft(np.fft.rfft(x)*mask,n=n)
def envelope(t,attack,decay):
    return np.minimum(t/max(attack,1e-5),1)*np.exp(-t/decay)
def synth(kind,seed):
    if kind not in CUE:raise ValueError("unknown cue")
    n=round(CUE[kind][0]*RATE);t=np.arange(n)/RATE;rng=np.random.default_rng(seed)
    noise=band_noise(rng,n,300,5800)
    if kind=="clap":
        # Three tight irregular broadband hand-impact bursts, not a music drum loop.
        s=np.zeros(n)
        for delay,gain in ((0,.88),(.009,1.),(.021,.61)):
            x=t-delay;s+=gain*noise*envelope(np.maximum(x,0),.0015,.024)*(x>=0)
        s+=.15*band_noise(rng,n,500,3000)*envelope(t,.002,.065)
    elif kind=="tap":
        s=noise*envelope(t,.001,.022)+.38*np.sin(2*np.pi*260*t)*envelope(t,.001,.032)
    elif kind=="pop":
        s=.7*np.sin(2*np.pi*(330*t-920*t*t))*envelope(t,.003,.035)+.30*noise*envelope(t,.001,.017)
    elif kind=="swish":
        a=band_noise(rng,n,170,1700);b=band_noise(rng,n,400,5200);q=np.clip(t/(n/RATE),0,1)
        s=((1-q)*a+q*b)*np.sin(np.pi*q)**1.7
    elif kind=="reveal_chime":
        # One brief original non-melodic, inharmonic notification gesture:
        # not a tune, jingle, alarm, or clinical monitor beep.
        s=(np.sin(2*np.pi*740*t)+.28*np.sin(2*np.pi*1137*t)+.16*np.sin(2*np.pi*1889*t))*envelope(t,.004,.062)
    elif kind=="list_click":
        s=noise*envelope(t,.0007,.012)+.15*np.sin(2*np.pi*540*t)*envelope(t,.001,.014)
    else:
        s=band_noise(rng,n,800,6000)*envelope(t,.0008,.010)
    # Explicit silence at endpoints; no clicks created by the edit itself.
    k=min(round(.006*RATE),n//3);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k)
    if not np.isfinite(s).all() or rms(s)==0:raise ValueError("invalid synthetic cue")
    return s/rms(s)

def _validate(cues,total):
    if type(cues) not in (list,tuple) or len(cues)>48:raise ValueError("bounded scene events required")
    out=[];last=-1.
    for c in cues:
        if type(c) is not dict or set(c)!={"kind","at","purpose"}:raise ValueError("exact kind/at/purpose cue record required")
        kind,at,purpose=c["kind"],c["at"],c["purpose"]
        if kind not in CUE or purpose not in PURPOSE[kind] or type(at) not in (int,float) or not math.isfinite(at):
            raise ValueError("unsupported cue/purpose")
        start=round(at*RATE);end=start+round(CUE[kind][0]*RATE)
        if not 0<=start<end<=total or start<last:raise ValueError("overlapping/out-of-range scene cues")
        out.append((kind,start,end,purpose));last=end
    return out

def _headroom(base,s):
    pos=s>0;neg=s<0
    values=[1.]
    if np.any(pos):values.append(float(np.min((PEAK_LIMIT-base[pos])/s[pos])))
    if np.any(neg):values.append(float(np.min((-PEAK_LIMIT-base[neg])/s[neg])))
    return max(0.,min(values))

def mix_scene_cues(voice_pcm,cues,*,sample_rate=RATE,ambient_context=None):
    """Actual mono voice float PCM and already-reviewed semantic event times.
    Return mixed float32 waveform and measurable receipt. Warnings are
    not assertions of audibility; final listening and native decode separate.
    No voice speed/pitch/timing edits or arbitrary soundtrack.
    """
    if sample_rate!=RATE:raise ValueError("48kHz mono float PCM required")
    v=np.asarray(voice_pcm,dtype=np.float64)
    if v.ndim!=1 or not 1<=len(v)<=RATE*120 or not np.isfinite(v).all() or peak(v)>1 or peak(v)<.01:
        raise ValueError("invalid/missing narration")
    if ambient_context not in (None,"clinical_non_alarm"):raise ValueError("unreviewed ambience context")
    plan=_validate(cues,len(v))
    voice_gain=min(1.,VOICE_PEAK/max(peak(v),1e-9));base=v*voice_gain
    mixed=base.copy();fx=np.zeros(len(v));receipts=[];warnings=[]
    # Off by default; optional low, non-tonal room-air texture only on
    # explicitly chosen clinical room context, never an alarm or rain track.
    if ambient_context=="clinical_non_alarm":
        rng=np.random.default_rng(84017);raw=rng.normal(0,1,len(v))
        air=np.convolve(raw,np.ones(65)/65,"same")-np.convolve(raw,np.ones(241)/241,"same")
        air=air/max(rms(air),1e-9)*.0028;air*=np.minimum(1.,.025/(np.abs(base)+.025))
        air*=min(1.,.018/max(peak(air),1e-9));air*= _headroom(base,air)
        mixed+=air;fx+=air
    for kind,a,b,purpose in plan:
        window=base[max(0,a-round(.04*RATE)):min(len(v),b+round(.04*RATE))]
        local=rms(window);length,ratio,cap_rms,cap_peak=CUE[kind]
        # Preserve voice; lower effect modestly during dense speech, avoid
        # prior near-zero additional gains. In a silent pause keep soft floor.
        duck=1.-.26*min(1.,max(0.,(local-.035)/.17))
        target=min(cap_rms,max(.012,local*(10**(ratio/20))))*duck
        seed=int(hashlib.sha256(f"scene-cue-v1:{kind}:{a}:{purpose}".encode()).hexdigest()[:8],16)
        s=synth(kind,seed)*target
        s*=min(1.,cap_peak/max(peak(s),1e-9))
        h=_headroom(mixed[a:b],s);s*=h
        mixed[a:b]+=s;fx[a:b]+=s
        local_exact=rms(base[a:b]);actual=rms(s);rel=db(actual/max(local_exact,1e-9))
        warning=actual<.004 or (local_exact>.025 and rel<-25)
        if warning:warnings.append({"at":a/RATE,"code":"CUE_MAY_BE_MASKED_REVIEW"})
        receipts.append({"kind":kind,"purpose":purpose,"at":a/RATE,"end":b/RATE,
                         "local_voice_rms_dbfs":db(local_exact),"cue_rms_dbfs":db(actual),
                         "cue_relative_to_voice_db":rel,"cue_peak_dbfs":db(peak(s)),
                         "speech_duck_db":db(duck),"headroom_scale":round(h,5),
                         "cue_may_be_masked":warning})
    if not np.isfinite(mixed).all() or peak(mixed)>PEAK_LIMIT+1e-9:raise ValueError("mix headroom violation")
    receipt={"schema":1,"sample_rate":RATE,"frames":len(v),"voice_gain_db":db(voice_gain),
             "voice_base_peak_dbfs":db(peak(base)),"mixed_peak_dbfs":db(peak(mixed)),
             "voice_base_rms_dbfs":db(rms(base)),"mixed_rms_dbfs":db(rms(mixed)),
             "fx_stem_rms_dbfs":db(rms(fx)),"cues":receipts,"warnings":warnings,
             "ambient_context":ambient_context,"actual_listening_reviewed":False,"publication_allowed":False}
    return mixed.astype(np.float32),receipt
