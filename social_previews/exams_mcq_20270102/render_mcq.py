"""Held full voiced SSC MCQ draft renderer recovered after local executor reset.

Requires approved, verified Kore speech matching the four exact script blocks.
No network, token, provider, workflow trigger or publication. Do not label
source-only/stills as a completed video. No old-format or silent fallback.
"""
import argparse,json,math,re,subprocess,sys,wave
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from social_motion.scene_cue_mix import mix_scene_cues

W,H,FPS,RATE=1080,1920,24,48000
INK='#FFFFFF';FADE='#B1BECF';ACCENT='#C4B5FD';BRAND='#8B5CF6';MINT='#70E9B5';AMBER='#F8C06C'
PANEL='#25374E';PANEL_LINE='#35485F';SUB='#091321'
FONTS=Path('/usr/share/fonts/truetype/artifacts')
DEV='/usr/share/fonts/truetype/noto/NotoSansDevanagari'
SCRIPT=[
    "Quick SSC challenge! A price is increased by twenty percent and then decreased by twenty percent. What is the net change? पंद्रह सेकंड हैं, सोच कर बताओ!",
    "अगर आपने no change सोचा, तो ध्यान दो। सौ रुपये से शुरू करो। बीस प्रतिशत बढ़ा तो एक सौ बीस। अब बीस प्रतिशत घटाओ—चौबीस रुपये कम हुए। बचा छियानवे। यानी चार प्रतिशत decrease। सही जवाब B है।",
    "अब आपकी बारी। A and B can complete a job in twelve and eighteen days respectively. How many days will they take working together? अपना जवाब comment में बताओ!",
    "ऐसे और सवालों के लिए follow कर लो!"
]
@lru_cache(maxsize=64)
def font(size,bold=True,dev=False,mono=False):
    if dev:path=DEV+('-Bold.ttf' if bold else '-Regular.ttf')
    else:
        family='space-grotesk' if mono else 'inter';fn='SpaceGrotesk' if mono else 'Inter'
        path=str(FONTS/family/(fn+('_700Bold.ttf' if bold else '_400Regular.ttf')))
    return ImageFont.truetype(path,size,layout_engine=ImageFont.Layout.RAQM)
def mixed_runs(s,size,bold):
    parts=re.findall(r"[\u0900-\u097f\u200c\u200d]+|[^\u0900-\u097f\u200c\u200d]+",s)
    return [(x,font(size,bold,any(0x900<=ord(c)<=0x97f for c in x))) for x in parts]
def width_text(s,size,bold=True,dev=False):
    return sum(f.getlength(x) for x,f in mixed_runs(s,size,bold)) if dev else font(size,bold).getlength(s)
def tx(d,xy,s,size,fill=INK,bold=True,anchor='lt',dev=False,mono=False):
    if dev:
        runs=mixed_runs(s,size,bold);w=sum(f.getlength(x) for x,f in runs);x,y=xy
        if anchor[0]=='m':x-=w/2
        elif anchor[0]=='r':x-=w
        y+=size*.89 if anchor[1]=='t' else size*.35
        for q,f in runs:
            d.text((x,y),q,font=f,fill=fill,anchor='ls')
            x+=f.getlength(q)
        return
    d.text(xy,s,font=font(size,bold,False,mono),fill=fill,anchor=anchor)
def wrap(s,size,maxw,bold=True,dev=False):
    out=[];line=''
    for w in s.split():
        q=(line+' '+w).strip()
        if width_text(q,size,bold,dev)>maxw and line:out.append(line);line=w
        else:line=q
    if line:out.append(line)
    return out
def rr(d,xy,r,fill,outline=None,width=1):
    d.rounded_rectangle(tuple(round(v) for v in xy),radius=r,fill=fill,outline=outline,width=width)
def ease(x):x=min(1,max(0,x));return x*x*(3-2*x)
def lerp(a,b,t):return a+(b-a)*t
def rgb(s):return tuple(int(s[i:i+2],16) for i in (1,3,5))
def shade(col,k):
    c=rgb(col) if isinstance(col,str) else col
    return tuple(int(max(0,min(255,v*k))) for v in c)
def back():
    yy,xx=np.mgrid[0:H,0:W]
    g=np.exp(-((xx-220)**2+(yy-720)**2)/(2*900**2));b=np.exp(-((xx-930)**2+(yy-1250)**2)/(2*580**2))
    a=np.empty((H,W,3),np.float32)
    for i,(base,bright,light) in enumerate(zip((11,19,32),(21,26,53),(28,24,47))):a[:,:,i]=base+g*bright+b*light
    a+=np.random.default_rng(36531).normal(0,.75,(H,W,1))
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8));d=ImageDraw.Draw(im)
    rr(d,(72,145,119,193),12,BRAND);tx(d,(95,169),"J",32,INK,anchor='mm',mono=True)
    tx(d,(135,151),"JustMock",35,INK);dx=font(35).getlength("JustMock")
    tx(d,(135+dx,151),"AI",35,ACCENT);tx(d,(909,168),"EXAMS",25,ACCENT,anchor='rm',mono=True)
    d.line((72,221,914,221),fill='#31405B',width=2);return im
BACKGROUND=back()
def footer(im,copy=None):
    if copy:
        d=ImageDraw.Draw(im);lines=wrap(copy,37,786,dev=True);h=56*len(lines)+34;y=1602-h
        rr(d,(84,y,918,1602),24,SUB,outline='#3F4A68',width=2)
        for i,l in enumerate(lines):tx(d,(501,y+22+i*56),l,37,INK,anchor='mt',dev=True)
    return im
def label(d,n,title):
    rr(d,(72,253,213,303),17,'#2B2447')
    tx(d,(142,279),f"{n} / 02",25,ACCENT,anchor='mm',mono=True)
    tx(d,(236,279),title,27,FADE,anchor='lm',mono=True)
def clock_ring(d,x,y,t):
    r=77;d.ellipse((x-r,y-r,x+r,y+r),fill='#152436',outline='#405473',width=4)
    remaining=max(0,15-t)
    d.arc((x-r+4,y-r+4,x+r-4,y+r-4),-90,-90+360*remaining/15,fill=AMBER if remaining<=5 else MINT,width=13)
    tx(d,(x,y-10),str(math.ceil(remaining)),58,INK,anchor='mm',mono=True);tx(d,(x,y+43),"SEC",19,FADE,anchor='mm',mono=True)
def floor(d,x=496,y=1415):
    for i in range(4):
        r=380-i*47;d.ellipse((x-r,y-55+i*4,x+r,y+70-i*6),outline=shade('#5D7096',.43+i*.08),width=2)
def option(d,y,k,text_):
    rr(d,(72,y,914,y+93),24,PANEL,outline=PANEL_LINE,width=2)
    rr(d,(87,y+13,153,y+80),17,'#334964')
    tx(d,(120,y+46),k,33,INK,anchor='mm',mono=True);tx(d,(177,y+46),text_,41,INK,bold=False,anchor='lm')
Q1="A price is increased by 20% and then decreased by 20%. What is the net change?"
Q2="A and B can complete a job in 12 and 18 days respectively. How many days will they take working together?"
O1=["4% increase","4% decrease","No change","8% decrease"];O2=["6 days","7.2 days","8 days","10 days"]
@lru_cache(maxsize=2)
def question_base(which):
    im=BACKGROUND.copy();d=ImageDraw.Draw(im)
    label(d,which,'PERCENTAGES' if which==1 else 'TIME & WORK')
    q=Q1 if which==1 else Q2;size=56 if which==1 else 52
    lines=wrap(q,size,842)
    for i,line in enumerate(lines):tx(d,(72,338+i*70),line,size,INK)
    y=max(650,338+len(lines)*70+34)
    for i,o in enumerate(O1 if which==1 else O2):option(d,y+i*111,'ABCD'[i],o)
    floor(d,490,1415);return im
@lru_cache(maxsize=192)
def native_hero(which,index):
    p=Path(__file__).with_name('gl-heros')/f'{which}-{index:03}.png'
    with Image.open(p) as im:return im.convert('RGBA').resize((640,400),Image.Resampling.LANCZOS)
def question(which,t,timer=None,subtitle=None):
    im=question_base(which).copy();d=ImageDraw.Draw(im)
    hero=native_hero(which,int(max(0,t)*24)%96);im.paste(hero,(72,1138),hero)
    if timer is not None:clock_ring(d,818,1355,timer)
    else:
        rr(d,(720,1318,914,1376),18,'#192D48');tx(d,(817,1347),"GET READY",23,ACCENT,anchor='mm',mono=True)
    return footer(im,subtitle)
def box3d(d,x,y,w,h,depth,color,top=None):
    dx,dy=depth*.62,-depth*.36;p=[(x,y),(x+w,y),(x+w,y-h),(x,y-h)]
    d.polygon([p[1],(p[1][0]+dx,p[1][1]+dy),(p[2][0]+dx,p[2][1]+dy),p[2]],fill=shade(color,.72))
    d.polygon([p[3],p[2],(p[2][0]+dx,p[2][1]+dy),(p[3][0]+dx,p[3][1]+dy)],fill=top or shade(color,1.18))
    d.polygon(p,fill=color);d.line([p[3],p[2],(p[2][0]+dx,p[2][1]+dy)],fill=shade(color,1.3),width=3)
def solution(t,duration,subtitle=None,marks=None):
    im=BACKGROUND.copy();d=ImageDraw.Draw(im);label(d,1,'QUICK SOLUTION')
    tx(d,(72,349),"Same %",82,INK);tx(d,(72,450),"Different base.",76,ACCENT)
    floor(d,493,1275);bottom=1265;f=t/max(.5,duration)
    # Prefer actual speech-aligned cue markers; proportions are local visual defaults only.
    starts=marks or [duration*.10,duration*.29,duration*.56,duration*.76]
    b1=ease((t-starts[0])/(duration*.17));b2=ease((t-starts[1])/(duration*.27));b3=ease((t-starts[2])/(duration*.18))
    bars=[(112,100,b1,'#6E8FCC','₹100','START'),(382,120,b2,'#6BCFB0','₹120','+20%'),(650,96,b3,'#E6AC65','₹96','−20%')]
    for x,n,prog,c,cap,tag_ in bars:
        h=max(2,4.22*n*prog);box3d(d,x,bottom,168,h,94,c)
        if prog>.82:
            tx(d,(x+84,bottom-h-50),cap,44,INK,anchor='mm',mono=True)
            tx(d,(x+84,bottom+57),tag_,26,FADE,anchor='mm',mono=True)
    if t>=starts[1]:
        tx(d,(494,566),"20% of 120 = 24" if t>=starts[2] else "20% of 100 = 20",41,AMBER,anchor='mt',mono=True)
    if t>=starts[3]:
        p=ease((t-starts[3])/.4);rr(d,(72,1355+18*(1-p),914,1463+18*(1-p)),26,'#143D38',outline=MINT,width=3)
        tx(d,(494,1409+18*(1-p)),"B   4% decrease",48,MINT,anchor='mm',mono=True)
    return footer(im,subtitle)
def closing(t,subtitle=None):
    im=BACKGROUND.copy();d=ImageDraw.Draw(im);floor(d,492,1230)
    for i in range(4):
        h=230+90*math.sin(i*.6+t);box3d(d,145+i*157,1150,117,h,64,['#6787C2','#9380EE','#73B5E6','#70DDB1'][i])
    tx(d,(493,460),"YOUR MOVE.",85,INK,anchor='mt',mono=True);tx(d,(493,573),"Comment your answer",44,ACCENT,anchor='mt')
    rr(d,(152,1295,834,1397),36,BRAND);tx(d,(493,1345),"Follow @justmockai.exams",33,INK,anchor='mm')
    return footer(im,subtitle)
def measured_caps(caps,block,t):
    return next((r['text'] for r in caps if r['block']==block and r['start']<=t<r['end']),None)
def timing(segments):
    rows=[];s=0.
    for idx,seg in enumerate(segments):
        d=len(seg)/RATE;rows.append({'scene':('q1','solution','q2','cta')[idx],'start':s,'duration':d,'block':idx});s+=d
        if idx in (0,2):
            rows.append({'scene':'timer'+str(1 if idx==0 else 2),'start':s,'duration':15.0});s+=15.
    rows.append({'scene':'tail','start':s,'duration':.5});return rows,s+.5
def pcm(path,start=None,end=None):
    args=['ffmpeg','-v','error','-i',str(path)]
    if start is not None:args+=['-ss',str(start),'-t',str(end-start)]
    args+=['-f','f32le','-ac','1','-ar',str(RATE),'-']
    a=np.frombuffer(subprocess.check_output(args),dtype='<f4').copy()
    if len(a)<RATE or not np.isfinite(a).all() or np.max(np.abs(a))<.015:raise ValueError('Missing speech PCM')
    return a
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--audio',required=True,nargs='+',help='Four actual approved Kore WAVs, or a single verified concatenated WAV')
    ap.add_argument('--boundaries',help='JSON four [start,end] ranges in combined actual speech')
    ap.add_argument('--captions',help='JSON measured caption segment records: block, start, end, verified text')
    ap.add_argument('--solution-marks',help='JSON measured relative second marks for 100/120/96/answer')
    ap.add_argument('--out',required=True)
    a=ap.parse_args()
    if len(a.audio)==4:segments=[pcm(f) for f in a.audio]
    elif len(a.audio)==1 and a.boundaries:
        boundaries=json.loads(Path(a.boundaries).read_text())
        assert len(boundaries)==4 and all(0<=s<e for s,e in boundaries) and all(boundaries[i][1]<=boundaries[i+1][0] for i in range(3))
        segments=[pcm(a.audio[0],*r) for r in boundaries]
    else:raise SystemExit('Four actual approved Kore clips or one verified combined with split boundaries required. No silent final.')
    caps=json.loads(Path(a.captions).read_text()) if a.captions else []
    marks=json.loads(Path(a.solution_marks).read_text()) if a.solution_marks else None
    rows,duration=timing(segments);nframes=math.ceil(duration*FPS);n=round(nframes/FPS*RATE)
    voice=np.zeros(n,dtype=np.float32);cues=[]
    for row in rows:
        s,d,sc=row['start'],row['duration'],row['scene']
        if 'block'in row:
            seg=segments[row['block']];o=round(s*RATE);voice[o:o+len(seg)]=seg
        if sc in ('q1','q2'):cues.append(dict(kind='swish',at=s+.01,purpose='scene_transition'))
        elif sc.startswith('timer'):
            for j in range(15):cues.append(dict(kind='tick',at=s+j,purpose='countdown_tick'))
        elif sc=='solution':
            ms=marks or [d*.10,d*.29,d*.56,d*.76]
            assert len(ms)==4 and all(0<=v<d for v in ms) and ms==sorted(ms)
            cues.append(dict(kind='pop',at=s+.02,purpose='key_point'))
            for v in ms[1:3]:cues.append(dict(kind='list_click',at=s+v,purpose='list_item'))
            cues.append(dict(kind='clap',at=s+ms[3],purpose='answer_reveal'))
        elif sc=='cta':cues.append(dict(kind='swish',at=s+.02,purpose='scene_transition'))
    cues.sort(key=lambda x:x['at'])
    mixed,receipt=mix_scene_cues(voice,cues)
    out=Path(a.out).resolve();wav=out.with_suffix('.mix.wav');vpath=out.with_suffix('.video.mp4')
    with wave.open(str(wav),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(np.asarray(mixed*32767,dtype='<i2').tobytes())
    out.with_suffix('.timeline.json').write_text(json.dumps({'duration':nframes/FPS,'frames':nframes,'width':W,'height':H,'fps':FPS,'script':SCRIPT,'segments':rows,'mix':receipt,'caption_source': 'measured' if caps else 'no guessed captions'},indent=2,ensure_ascii=False))
    # Confirm every required native hero frame exists, before encode.
    for i in (1,2):
        for j in range(96):
            p=Path(__file__).with_name('gl-heros')/f'{i}-{j:03}.png'
            if not p.exists():raise SystemExit('Native EGL hero frame missing: '+p.name)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','3','-pix_fmt','yuv420p','-movflags','+faststart',str(vpath)],stdin=subprocess.PIPE)
    k=0
    try:
        for j in range(nframes):
            t=j/FPS
            while k+1<len(rows) and t>=rows[k+1]['start']:k+=1
            r=rows[k];rel=t-r['start'];sc=r['scene'];cap=measured_caps(caps,r['block'],rel) if 'block'in r else None
            if sc in ('q1','q2'):im=question(1 if sc=='q1' else 2,rel,subtitle=cap)
            elif sc.startswith('timer'):im=question(int(sc[-1]),rel+7,timer=rel)
            elif sc=='solution':im=solution(rel,r['duration'],cap,marks)
            else:im=closing(rel,cap)
            enc.stdin.write(im.tobytes())
            if j%240==0:print(f'{j}/{nframes}',flush=True)
        enc.stdin.close();assert enc.wait()==0
    except Exception:
        enc.kill();raise
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(vpath),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(out)],check=True)
    print(out,flush=True)
if __name__=='__main__':main()
