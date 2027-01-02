"""Deterministic original non-musical prop Foley, no third-party audio.
Scene starts come from the actual visual timeline; no guessed words/ASR.
Caller can mix with real speech PCM only after measuring it. This module uses
a local ducked envelope and fixed low-gain transients; no background music.
"""
from __future__ import annotations
import numpy as np
RATE=48000
def cue(kind,seed=20270102):
 rng=np.random.default_rng(seed);length={"paper-slide":.34,"paper-tap":.15,"soft-click":.105,"calendar-tap":.18}[kind]
 n=round(RATE*length);t=np.arange(n)/RATE;noise=rng.normal(0,1,n);noise=np.convolve(noise,[.14,.30,.42,.14],mode="same")
 if kind=="paper-slide":s=(np.sin(np.pi*np.clip(t/length,0,1))**1.7)*noise
 elif kind=="soft-click":s=noise*np.exp(-t*56)+.15*np.sin(2*np.pi*430*t)*np.exp(-t*52)
 else:s=noise*np.exp(-t*38)+.26*np.sin(2*np.pi*180*t)*np.exp(-t*32)
 s[:max(1,RATE//500)]*=np.linspace(0,1,max(1,RATE//500));s[-max(1,RATE//100):]*=np.linspace(1,0,max(1,RATE//100))
 return s/max(float(np.max(np.abs(s))),1e-9)*.095
def mix_voice(voice,scene_start_frames,fps,plan):
 """mono float PCM [-1,1] with actual scene frame offsets; returns float PCM.
 Speech is never sped, padded by this function, or replaced. Quiet cues only.
 """
 v=np.asarray(voice,dtype=np.float64)
 if v.ndim!=1 or not np.isfinite(v).all() or not len(v) or np.max(np.abs(v))>1.0:raise ValueError("invalid voice")
 if type(fps) is not int or fps not in (24,25,30) or len(scene_start_frames)!=5 or any(type(x) is not int or x<0 for x in scene_start_frames) or list(scene_start_frames)!=sorted(set(scene_start_frames)):raise ValueError("invalid actual scene timeline")
 mixed=v.copy()
 for i,x in enumerate(plan):
  at=round((scene_start_frames[x["scene"]]/fps+x["offset_seconds"])*RATE)
  s=cue(x["effect"],seed=20270102+i)
  if at<0 or at+len(s)>len(v):continue
  speech=v[at:at+len(s)]
  # Duck based on actual voice energy, not estimated word times.
  rms=float(np.sqrt(np.mean(speech**2)))
  gain=.22 if rms>.032 else .50
  mixed[at:at+len(s)]+=s*gain
 peak=float(np.max(np.abs(mixed)))
 if peak>.94:mixed*=.94/peak
 return mixed.astype(np.float32)
