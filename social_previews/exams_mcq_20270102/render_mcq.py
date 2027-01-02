"""Voice-required local final composition using unchanged approved SSC legacy UI.

The exact current renderer's question, read, timer, answer and promotion frames
are reused. No new provider, Meta, schedule, publication, or silent finished Reel.
No assumed caption timing or fabricated narration. The optional 3D math module
in legacy_look is a separate held source component, not a replacement.
"""
import argparse,hashlib,json,math,re,subprocess,sys,wave
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import legacy_look as approved
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from social_motion.scene_cue_mix import mix_scene_cues
from social_voice.narration import MODEL,VOICE
from approved_template import F
W,H,FPS,RATE=1080,1920,30,48000
SCRIPT=approved.SCRIPT

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def script_sha():
    return hashlib.sha256(json.dumps(SCRIPT,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def verify_actual_receipt(p,files):
    # This local receipt binds the already verified actual provider artifact.
    # It does not grant provider access, budget authorization or publishing.
    row=json.loads(Path(p).read_text())
    if row!={'voice':VOICE,'model':MODEL,'script_blocks_sha256':script_sha(),
             'audio_sha256':[sha(f) for f in files],'actual_provider_speech_verified':True}:
        raise SystemExit('Actual verified Kore speech receipt required (no silent or alternate-voice final).')
def pcm(path,start=None,end=None):
    args=['ffmpeg','-v','error','-i',str(path)]
    if start is not None:args+=['-ss',str(start),'-t',str(end-start)]
    args+=['-f','f32le','-ac','1','-ar',str(RATE),'-']
    a=np.frombuffer(subprocess.check_output(args),dtype='<f4').copy()
    if len(a)<RATE or not np.isfinite(a).all() or np.max(np.abs(a))<.015:raise ValueError('Missing speech PCM')
    return a
@lru_cache(maxsize=3)
def devanagari(size):
    choices=[Path('/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf'),ROOT/'social_exams/fonts/NotoSansDevanagari.ttf']
    f=ImageFont.truetype(str(next(p for p in choices if p.is_file())),size,layout_engine=ImageFont.Layout.RAQM)
    try:f.set_variation_by_name('Bold')
    except (OSError,ValueError,AttributeError):pass
    return f
def runs(s,size):
    return [(x,devanagari(size) if any(0x900<=ord(c)<=0x97f for c in x)else F(size,True))
            for x in re.findall(r'[\u0900-\u097f\u200c\u200d]+|[^\u0900-\u097f\u200c\u200d]+',s)]
def width(s,size):return sum(f.getlength(x) for x,f in runs(s,size))
def caption(im,text):
    if not text:return im
    # Reserve the blank strip between approved card and footer. Never obscure
    # choices, answer calculation, timer or promotion. Only measured speech.
    d=ImageDraw.Draw(im);size=30;lines=[];line=''
    for w in text.split():
        new=(line+' '+w).strip()
        if line and width(new,size)>822:lines.append(line);line=w
        else:line=new
    if line:lines.append(line)
    if len(lines)>2 or any(width(line,size)>822 for line in lines):
        return im # retain approved UI, do not guess or obscure it
    d.rounded_rectangle((64,1551,944,1649),radius=16,fill='#102B3D')
    for i,line in enumerate(lines):
        x=504-width(line,size)/2;y=1592+i*38
        if len(lines)==1:y+=15
        for q,f in runs(line,size):
            d.text((x,y),q,font=f,fill='white',anchor='ls');x+=f.getlength(q)
    return im
def measured_caps(caps,block,t):
    return next((r['text'] for r in caps if r['block']==block and r['start']<=t<r['end']),None)
def timeline(segments):
    rows=[];s=0.
    for idx,seg in enumerate(segments):
        d=len(seg)/RATE;rows.append({'scene':('q1','solution','q2','cta')[idx],'start':s,'duration':d,'block':idx});s+=d
        if idx in (0,2):
            rows.append({'scene':'timer'+str(1 if idx==0 else 2),'start':s,'duration':15.});s+=15.
    rows.append({'scene':'tail','start':s,'duration':.5});return rows,s+.5
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--audio',nargs='+',required=True,help='Four actual Kore clips, or one combined actual clip')
    ap.add_argument('--actual-voice-receipt',required=True,help='Origin-verified local actual voice binding')
    ap.add_argument('--boundaries',help='Measured four [start,end] ranges in same combined voice')
    ap.add_argument('--captions',help='Measured caption segments: block,start,end,verified text; optional warnings do not block real render')
    ap.add_argument('--out',required=True);a=ap.parse_args()
    approved.assert_pair();verify_actual_receipt(a.actual_voice_receipt,a.audio)
    if len(a.audio)==4:segments=[pcm(f)for f in a.audio]
    elif len(a.audio)==1 and a.boundaries:
        bounds=json.loads(Path(a.boundaries).read_text())
        assert len(bounds)==4 and all(0<=s<e for s,e in bounds) and all(bounds[i][1]<=bounds[i+1][0] for i in range(3))
        segments=[pcm(a.audio[0],*q)for q in bounds]
    else:raise SystemExit('Four actual voice parts or one verified combined with measured boundaries required.')
    caps=json.loads(Path(a.captions).read_text())if a.captions else []
    for row in caps:
        assert set(row)=={'block','start','end','text'} and type(row['block'])is int and 0<=row['block']<4
        assert 0<=row['start']<row['end']<=len(segments[row['block']])/RATE and row['text'] in SCRIPT[row['block']]
    rows,duration=timeline(segments);nframes=math.ceil(duration*FPS);n=round(nframes/FPS*RATE)
    voice=np.zeros(n,dtype=np.float32);cues=[]
    for row in rows:
        s,d,sc=row['start'],row['duration'],row['scene']
        if 'block'in row:
            seg=segments[row['block']];o=round(s*RATE);voice[o:o+len(seg)]=seg
        if sc.startswith('timer'):
            for j in range(15):cues.append(dict(kind='tick',at=s+j,purpose='countdown_tick'))
        elif sc=='solution':cues.append(dict(kind='clap',at=s+.01,purpose='answer_reveal'))
        elif sc in ('q1','q2','cta'):cues.append(dict(kind='swish',at=s+.01,purpose='scene_transition'))
    mixed,receipt=mix_scene_cues(voice,cues)
    out=Path(a.out).resolve();wav=out.with_suffix('.mix.wav');vpath=out.with_suffix('.video.mp4')
    with wave.open(str(wav),'wb')as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(np.asarray(mixed*32767,dtype='<i2').tobytes())
    out.with_suffix('.timeline.json').write_text(json.dumps({'duration':nframes/FPS,'frames':nframes,'width':W,'height':H,'fps':FPS,'script_sha256':script_sha(),'segments':rows,'mix':receipt,'caption_source':'measured'if caps else 'no guessed captions','approved_layout':'social_exams.reels + social_exams.voice_reels'},indent=2,ensure_ascii=False))
    # Exact previously approved frames; current identity remains the offline
    # preview identity, never pretend a live Meta username has been reverified.
    frames={'q1':approved.question(1),'q2':approved.question(2),'solution':approved.answer(),'cta':approved.cta(),'tail':approved.cta()}
    timers={i:[approved.question(i,n)for n in range(15,0,-1)]for i in (1,2)}
    proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','3','-pix_fmt','yuv420p','-movflags','+faststart',str(vpath)],stdin=subprocess.PIPE)
    k=0
    try:
        for j in range(nframes):
            t=j/FPS
            while k+1<len(rows) and t>=rows[k+1]['start']:k+=1
            r=rows[k];rel=t-r['start'];sc=r['scene']
            if sc.startswith('timer'):im=timers[int(sc[-1])][min(14,int(rel))]
            else:
                cap=measured_caps(caps,r['block'],rel)if 'block'in r else None
                im=caption(frames[sc].copy(),cap)if cap else frames[sc]
            proc.stdin.write(im.tobytes())
        proc.stdin.close();assert proc.wait()==0
    except BaseException:
        proc.kill();proc.wait();raise
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(vpath),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(out)],check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
    print('Actual voice mixed, decoded; listening/visual review still required:',out,flush=True)
if __name__=='__main__':main()
