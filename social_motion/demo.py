"""Synthetic 12-second preview; no narration, music, or publication."""
from pathlib import Path
import math
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont
from social_motion.effects import Cue, render_effects, write_wav, accent_progress

W,H,FPS,TOTAL = 540,960,30,12
FONTS = "/usr/share/fonts/truetype/dejavu/"
FONT_CACHE={}
def font(size, bold=False):
    key=(size,bold)
    if key not in FONT_CACHE:
        FONT_CACHE[key]=ImageFont.truetype(FONTS+("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),size)
    return FONT_CACHE[key]

def text(draw,x,y,string,size,fill,bold=False):
    draw.text((x,y),string,fill=fill,font=font(size,bold))

def frame(t):
    im=Image.new("RGB",(W,H),"#191432")
    d=ImageDraw.Draw(im)
    # Deliberately stationary typography; only background / outer accents move.
    for i in range(0,180,2):
        c=(25+int(i/33),20+int(i/22),50+int(i/12))
        d.rectangle((0,i,W,i+2),fill=c)
    lead=accent_progress(t,.08,.32)
    d.rounded_rectangle((30,46,30+round(480*lead),51),radius=2,fill="#ad90f0")
    text(d,30,75,"JUSTMOCKAI",28,"#ede7ff",True)
    text(d,30,115,"QUICK PRACTICE   /   MOTION TEST",15,"#c4b3e4",True)
    d.rounded_rectangle((24,167,516,819),radius=24,fill="#f8f6ff")
    text(d,48,197,"PERCENTAGE  •  SSC",20,"#734cbf",True)
    text(d,48,255,"A number increased",32,"#211a36",True)
    text(d,48,296,"by 25% is 50.",32,"#211a36",True)
    text(d,48,337,"Find the original number.",27,"#211a36",True)
    reveal=t>=8
    p=accent_progress(t,8,.35)
    for n,(letter,value) in enumerate((("A","30"),("B","40"),("C","45"),("D","62.5"))):
        y=407+n*73
        isright=reveal and n==1
        fill=tuple(round(a+(b-a)*p) for a,b in zip((255,255,255),(218,247,230))) if isright else "#ffffff"
        border="#32a66d" if isright else "#ded8eb"
        d.rounded_rectangle((48,y,492,y+58),radius=13,fill=fill,outline=border,width=3 if isright else 1)
        text(d,66,y+15,letter,22,"#734cbf",True)
        text(d,115,y+13,value,26,"#211a36",True)
        if isright: text(d,402,y+17,"RIGHT",17,"#167341",True)
    if t<3:
        text(d,48,724,"Think of 50 as 125%.",21,"#594d72")
    elif t<8:
        x=48+round(444*(8-t)/5)
        d.rounded_rectangle((48,728,492,742),radius=7,fill="#eee7f8")
        if x>48: d.rounded_rectangle((48,728,x,742),radius=7,fill="#8459d7")
        text(d,48,754,f"ANSWER IN  {math.ceil(8-t)}s",26,"#67429c",True)
    else:
        text(d,48,725,"125% × original = 50",24,"#167341",True)
        text(d,48,765,"50 ÷ 1.25 = 40",25,"#211a36",True)
    end=accent_progress(t,11.1,.35)
    d.rounded_rectangle((24,839,516,899),radius=15,fill="#30264e",
                        outline=(int(104+58*end),int(80+50*end),int(147+68*end)),width=2)
    text(d,40,855,"Free practice  •  justmockai.com",21,"#f1ebff",True)
    text(d,38,922,"SFX demo  /  5s preview timer  /  no narration",15,"#bfb2d7")
    return im

def render(target):
    target=Path(target)
    if target.exists():
        raise FileExistsError(target)
    cues=[Cue("pop",.08,.32),Cue("whoosh",8,.35),Cue("impact",11.1,.35)]
    # Reserve intentional gaps for actual narration in future integrated production.
    track=render_effects(TOTAL,cues,[(.5,2.8),(8.5,10.9)],(3,8))
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        wav=Path(tmp)/"sfx.wav"
        write_wav(wav,track)
        command=["ffmpeg","-hide_banner","-loglevel","error","-n","-f","rawvideo","-pix_fmt","rgb24",
                 "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(wav),"-c:v","libx264","-preset","fast",
                 "-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","96k","-movflags","+faststart",
                 "-t",str(TOTAL),str(target)]
        p=subprocess.Popen(command,stdin=subprocess.PIPE)
        try:
            for i in range(TOTAL*FPS):
                p.stdin.write(frame(i/FPS).tobytes())
            p.stdin.close()
            if p.wait()!=0: raise RuntimeError("ffmpeg encode failed")
        except BaseException:
            p.kill()
            p.wait()
            raise
    print(f"{target}: {TOTAL}s, original SFX sample peak {max(map(abs,track)):.6f}")

if __name__=="__main__":
    render(sys.argv[1])
