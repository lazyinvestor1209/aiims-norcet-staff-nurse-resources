import numpy as np,wave,os
from scipy.signal import butter,sosfilt
sr=48000;t=np.arange(10*sr)/sr;r=np.random.default_rng(271)
def band(a,lo,hi):return sosfilt(butter(2,[lo,hi],fs=sr,btype='bandpass',output='sos'),a)
# quiet night wind; original filtered random-noise, not music
wind=band(r.normal(0,1,len(t)),95,650)*(.07+.045*np.sin(2*np.pi*.24*t)**2)
snd=wind
# wet footsteps, ankle/shoe grit, gradually recede
for start in np.arange(.13,4.74,.46):
 ix=int(start*sr);dur=int(.21*sr); tt=np.arange(dur)/sr; nois=band(r.normal(0,1,dur),130,2700)
 env=np.exp(-tt*18)*(1-np.exp(-tt*100)); snd[ix:ix+dur]+=.14*env*nois + .035*env*np.sin(2*np.pi*100*tt)
# two metallic strikes emerge from actual swinging bell; physical inharmonic modes no melody
for start,amp in [(4.65,.20),(5.25,.12),(5.92,.07)]:
 ix=int(start*sr);dur=min(int(2.4*sr),len(t)-ix);tt=np.arange(dur)/sr
 tone=np.zeros(dur)
 for f,w,decay in [(478,.62,3.3),(821,.34,4.5),(1289,.20,5.4),(1967,.1,7.3),(2873,.08,9.1)]:
  tone += w*np.exp(-tt*decay)*np.sin(2*np.pi*f*tt)
 snd[ix:ix+dur]+=amp*tone*(1-np.exp(-tt*200))
# soft organic wet footfall near end (unseen)
for start in [8.3,8.8]:
 ix=int(start*sr);dur=int(.24*sr);tt=np.arange(dur)/sr; snd[ix:ix+dur]+=.08*np.exp(-tt*16)*(1-np.exp(-tt*100))*band(r.normal(0,1,dur),140,1800)
snd*=np.minimum(1,t/.12)*np.minimum(1,(10-t)/.25)
snd=np.tanh(snd)*.9; stereo=np.stack([snd,snd],axis=1)
with wave.open(os.environ['FOLEY_PATH'],'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((stereo*32767).astype('<i2').tobytes())
