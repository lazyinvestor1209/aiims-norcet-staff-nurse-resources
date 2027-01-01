"""Deterministic 3D scene renderer, no network/assets/model calls or publisher.

The pinned lesson keys are review candidates, not authorization to publish.
Visual motion is tied to measured speech-card frame counts by expand_card.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
from functools import lru_cache
from pathlib import Path
import math
import re
from PIL import Image, ImageDraw, ImageFont

FPS = 30
MOTION_STEP = 3  # 10 distinct frames/sec on 30fps final video
SIZE = (1080,1920)
NAVY=(12,17,37)
CREAM=(243,247,255)
MUTED=(173,190,222)
VIOLET=(160,147,255)
GOLD=(255,203,103)
BLUE=(92,171,242)
RED=(245,107,127)

class MotionError(ValueError): pass

@dataclass(frozen=True)
class Scene:
    title: str
    explanation: str
    angles: tuple[float,float]

@dataclass(frozen=True)
class Lesson:
    name: str
    account: str
    source: str
    source_title: str
    scenes: tuple[Scene,...]

LESSONS={
 "moon-phases": Lesson("Moon phases","exams","https://science.nasa.gov/moon/moon-phases/","NASA Science: Moon phases",(
  Scene("Why the Moon changes","The Moon does not make its own light.",(0.0,math.pi/3)),
  Scene("Half is always sunlit","Sunlight lights one hemisphere in the ordinary phase model.",(math.pi/3,math.pi/2)),
  Scene("Waxing: more light visible","First quarter: half the visible disk is bright.",(math.pi/2,math.pi)),
  Scene("Full Moon to waning","Full Moon: the Earth-facing side is sunlit.",(math.pi,3*math.pi/2)),
  Scene("Remember the exam clue","Ordinary phases are not caused by Earth's shadow.",(3*math.pi/2,2*math.pi)),
 )),
 "heart-flow": Lesson("Blood flow through the heart","nursing","https://www.nhlbi.nih.gov/health/heart/blood-flow","NIH NHLBI: How blood flows through the heart",(
  Scene("From body to right atrium","Oxygen-poor blood enters the right atrium.",(0,1)),
  Scene("Right ventricle to lungs","Pulmonary artery carries blood toward the lungs.",(1,3)),
  Scene("Lungs to left atrium","Pulmonary veins carry oxygen-rich blood back.",(3,4)),
  Scene("Left ventricle to body","The aorta carries oxygen-rich blood to the body.",(4,7)),
  Scene("Remember the exam clue","Arteries carry blood away; veins carry it toward the heart.",(0,7)),
 )),
}
@dataclass(frozen=True)
class MotionCard:
    lesson: str
    scene: int

def validate_card(card):
    if type(card) is not MotionCard or card.lesson not in LESSONS or type(card.scene) is not int or not 0<=card.scene<len(LESSONS[card.lesson].scenes):
        raise MotionError("UNKNOWN_REVIEWED_VISUAL")
    return card

def _digest(text):
    if not isinstance(text,str) or not text.strip() or len(text)>2000:
        raise MotionError("INVALID_REVIEWED_TRANSCRIPT")
    return sha256(text.encode("utf-8")).hexdigest()

def reviewed_cards(*, lesson, account, source, transcript, approved_transcript_sha256):
    """Call only AFTER independent source/script admission supplying its pin.
    A generated transcript cannot self-approve: caller must use its review artifact.
    """
    spec=LESSONS.get(lesson)
    if spec is None or account!=spec.account or source!=spec.source:
        raise MotionError("VISUAL_SOURCE_MISMATCH")
    if not re.fullmatch(r"[0-9a-f]{64}",approved_transcript_sha256 or "") or _digest(transcript)!=approved_transcript_sha256:
        raise MotionError("VISUAL_TRANSCRIPT_PIN_MISMATCH")
    return tuple(MotionCard(lesson,i) for i in range(len(spec.scenes)))

@lru_cache(maxsize=32)
def _font(size,bold=False):
    path="/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if bold else "")+".ttf"
    try:return ImageFont.truetype(path,size)
    except OSError:raise MotionError("VISUAL_FONT_UNAVAILABLE") from None

def _wrap(draw,content,size,width,bold=False):
    font=_font(size,bold)
    lines=[]
    for word in content.split():
        if not lines or draw.textlength(lines[-1]+" "+word,font=font)>width: lines.append(word)
        else: lines[-1]+=" "+word
    if any(draw.textlength(line,font=font)>width for line in lines): raise MotionError("VISUAL_COPY_OVERFLOW")
    return lines,font

def _text(draw,xy,content,size,width,fill=CREAM,bold=False):
    lines,font=_wrap(draw,content,size,width,bold)
    for idx,line in enumerate(lines):draw.text((xy[0],xy[1]+idx*(size+10)),line,font=font,fill=fill)
    return len(lines)*(size+10)

def _lerp(a,b,t):return a+(b-a)*t
def _smooth(t):return t*t*(3-2*t)

def light_vector(theta):
    """Earth-facing z axis; positive x is bright on the waxing side."""
    return math.sin(theta),0,-math.cos(theta)

def illuminated_fraction(theta):
    return (1-math.cos(theta))/2

def _sphere(draw,center,radius,light,base,seed=0):
    """Orthographic projection of actual spherical surface triangles.
    Vertex z is a geometric normal component, not a flat crescent overlay.
    Fixed northern-view orientation; texture is abstract procedural shading.
    """
    x0,y0=center
    lx,ly,lz=light
    rings=24
    sectors=80
    def vertex(phi,j):
        a=2*math.pi*(j%sectors)/sectors
        return math.sin(phi)*math.cos(a),math.sin(phi)*math.sin(a),math.cos(phi)
    def paint(vs):
        nx=sum(v[0] for v in vs)/3
        ny=sum(v[1] for v in vs)/3
        nz=sum(v[2] for v in vs)/3
        n=math.sqrt(nx*nx+ny*ny+nz*nz)
        diffuse=max(0,(nx*lx+ny*ly+nz*lz)/n)
        textured=.91+.09*math.sin(nx*17+ny*31+seed)*math.cos(ny*23+nz*15)
        shade=.10+.90*diffuse
        rgb=tuple(max(0,min(255,round(v*shade*textured))) for v in base)
        points=[(round(x0+radius*v[0]),round(y0+radius*v[1])) for v in vs]
        draw.polygon(points,fill=rgb)
    for i in range(rings):
        p,q=(math.pi/2)*i/rings,(math.pi/2)*(i+1)/rings
        for j in range(sectors):
            a,b,c,d=vertex(p,j),vertex(p,j+1),vertex(q,j),vertex(q,j+1)
            paint((a,c,d))
            if i:paint((a,b,d))
    draw.ellipse((x0-radius,y0-radius,x0+radius,y0+radius),outline=(89,99,128),width=2)

def _moon(draw,angle):
    # main real sphere; small orbital diagram with consistent illumination axis.
    _sphere(draw,(540,760),295,light_vector(angle),(211,219,238),2)
    percent=round(100*illuminated_fraction(angle))
    draw.rounded_rectangle((277,1112,803,1195),radius=35,fill=(32,39,68))
    draw.text((540,1153),f"{percent}% visible disk sunlit",font=_font(34,True),fill=CREAM,anchor="mm")
    ox,oy=450,1430
    rad=155
    draw.ellipse((ox-rad,oy-rad,ox+rad,oy+rad),outline=(95,113,152),width=3)
    _sphere(draw,(ox,oy),48,(1,0,0),(83,160,221))
    mx,my=round(ox+rad*math.cos(angle)),round(oy-rad*math.sin(angle))
    _sphere(draw,(mx,my),25,(1,0,0),(211,219,238),1)
    draw.line((850,oy,650,oy),fill=GOLD,width=7)
    draw.polygon(((650,oy),(680,oy-14),(680,oy+14)),fill=GOLD)
    draw.ellipse((854,oy-47,948,oy+47),fill=GOLD)
    draw.text((900,oy+70),"Sun",font=_font(26,True),fill=GOLD,anchor="mm")
    draw.text((450,oy+212),"Orbit schematic · not to scale",font=_font(27),fill=MUTED,anchor="mm")
    draw.text((450,oy-210),"Earth view above",font=_font(26,True),fill=MUTED,anchor="mm")

# Ordered topology only. Deliberately stylized schematic, not anatomical likeness.
# In front view, patient right is screen left; screen positions never flip.
HEART_POINTS=((145,1320),(303,710),(303,990),(540,515),(777,710),(777,990),(905,1320),(145,1320))
HEART_LABELS={0:"Body",1:"Right atrium",2:"Right ventricle",3:"Lungs",4:"Left atrium",5:"Left ventricle",6:"Body"}
# Anatomical blue/red teaching convention, not true human blood color.
def heart_edge(index):
    if not 0<=index<7: raise MotionError("VISUAL_HEART_EDGE_INVALID")
    return HEART_POINTS[index],HEART_POINTS[index+1],BLUE if index<3 or index==6 else RED

def _arrow(draw,a,b,color):
    ax,ay=a;bx,by=b
    dx,dy=bx-ax,by-ay
    l=math.hypot(dx,dy);ux,uy=dx/l,dy/l
    x1,y1=ax+ux*65,ay+uy*65
    x2,y2=bx-ux*67,by-uy*67
    draw.line((x1,y1,x2,y2),fill=(35,47,68),width=34)
    draw.line((x1,y1,x2,y2),fill=color,width=14)
    midx,midy=(ax+bx)/2,(ay+by)/2
    draw.polygon(((midx+ux*18,midy+uy*18),(midx-ux*14-uy*13,midy-uy*14+ux*13),(midx-ux*14+uy*13,midy-uy*14-ux*13)),fill=CREAM)

def _heart_static(draw):
    for i in range(6):
        a,b,color=heart_edge(i);_arrow(draw,a,b,color)
    # Return arrow shown outside heart, direction toward body entry.
    _arrow(draw,HEART_POINTS[6],HEART_POINTS[7],MUTED)
    for i,(x,y) in enumerate(HEART_POINTS[:-1]):
        color=BLUE if i in(0,1,2) else RED if i in(4,5,6) else (168,130,224)
        r=61 if i in(0,3,6) else 73
        _sphere(draw,(x,y),r,(-.38,-.44,.81),color,i)
        # opaque captions sit below geometry, never across the chamber.
        draw.rounded_rectangle((x-133,y+82,x+133,y+141),radius=16,fill=NAVY,outline=(45,60,90))
        draw.text((x,y+111),HEART_LABELS[i],font=_font(27,True),fill=CREAM,anchor="mm")

@lru_cache(maxsize=1)
def _heart_layer():
    layer=Image.new("RGBA",SIZE,(0,0,0,0))
    _heart_static(ImageDraw.Draw(layer))
    return layer

def _heart(im,draw,path):
    layer=_heart_layer()
    im.paste(layer,(0,0),layer)
    p=max(0,min(6.999,path));i=int(p);t=p-i
    a,b,color=heart_edge(i)
    x,y=_lerp(a[0],b[0],t),_lerp(a[1],b[1],t)
    draw.ellipse((x-20,y-20,x+20,y+20),fill=CREAM,outline=color,width=7)
    draw.text((540,1510),"Patient's right is at left · illustrative",font=_font(28),fill=MUTED,anchor="mm")
    draw.text((540,1564),"Blue/red = oxygen status, not blood colour",font=_font(27),fill=MUTED,anchor="mm")

def render(card,progress,resolution=SIZE,*,narrated=False):
    validate_card(card)
    if not isinstance(progress,(float,int)) or not math.isfinite(progress) or not 0<=progress<=1:raise MotionError("VISUAL_PROGRESS_INVALID")
    if type(resolution) is not tuple or len(resolution)!=2 or any(type(x) is not int or x<2 or x%2 for x in resolution) or resolution[0]*16!=resolution[1]*9 or resolution[0]>1080:
        raise MotionError("VISUAL_RESOLUTION_INVALID")
    spec=LESSONS[card.lesson];scene=spec.scenes[card.scene]
    im=Image.new("RGB",SIZE,NAVY);draw=ImageDraw.Draw(im)
    draw.text((70,84),"JustMockAI",font=_font(48,True),fill=CREAM)
    draw.text((1010,105),spec.account.upper(),font=_font(30,True),fill=VIOLET,anchor="rm")
    if narrated:
        draw.text((1010,137),"AI narration",font=_font(24,True),fill=MUTED,anchor="rm")
    draw.rounded_rectangle((70,166,1010,176),radius=5,fill=(39,51,87))
    draw.rounded_rectangle((70,166,70+round(940*((card.scene+progress)/len(spec.scenes))),176),radius=5,fill=VIOLET)
    draw.text((70,220),spec.name.upper(),font=_font(29,True),fill=GOLD)
    _text(draw,(70,275),scene.title,48,940,bold=True)
    value=_lerp(*scene.angles,_smooth(progress))
    if card.lesson=="moon-phases":_moon(draw,value)
    else:_heart(im,draw,value)
    draw.rounded_rectangle((60,1680,1020,1834),radius=30,fill=(29,37,62),outline=(54,70,109),width=2)
    _text(draw,(92,1705),scene.explanation,32,892,fill=CREAM,bold=True)
    draw.text((70,1870),"Original 3D study visual · "+("NASA Science" if spec.account=="exams" else "NIH NHLBI"),font=_font(24),fill=MUTED)
    if resolution!=SIZE:im=im.resize(resolution,Image.Resampling.LANCZOS)
    return im

def expand_card(card,frame_count,resolution,directory:Path,stem:str,*,narrated=False):
    """Bridge to existing concat timeline. No audio, speech or duration changes.
    Return [(local relative PNG name, exact count at 30fps), ...].
    Preflight frame 0 before calling TTS; call this only after measured counts.
    """
    validate_card(card)
    directory=Path(directory)
    if type(frame_count) is not int or not 60<=frame_count<=1800 or not re.fullmatch(r"[a-z0-9-]{1,45}",stem):
        raise MotionError("VISUAL_FRAME_BUDGET_INVALID")
    result=[]
    for start in range(0,frame_count,MOTION_STEP):
        n=min(MOTION_STEP,frame_count-start)
        name=f"{stem}-{start:04}.png";target=directory/name
        if target.exists():raise MotionError("VISUAL_OUTPUT_NOT_FRESH")
        progress=min(1,start/max(1,frame_count-1))
        render(card,progress,resolution,narrated=narrated).save(target,format="PNG",compress_level=2)
        result.append((name,n))
    if sum(n for _,n in result)!=frame_count:raise MotionError("VISUAL_FRAME_COUNT_MISMATCH")
    return tuple(result)
