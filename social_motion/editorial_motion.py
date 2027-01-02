"""Original offline editorial graphics renderer (Pillow + optional FFmpeg).

Native 2D compositions, not native 3D footage. No fetched/reference images,
external assets, provider, publisher or write access to approved media.
"""
from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scene_keywords import select_keywords,author_scene_prompt

ROLES=("hook","lead","body","gap","payoff","cta")
FORMATS=("title","timeline","list","number","reveal","document","map")
TOPICS=("india_geography","clinical","exam","science","history","fictional_story","landscape_fictional","software","space")
MOVES=("hold","push","pull","orbit","crane","tracking","crash_zoom","dolly_zoom","handheld","top_down","bullet_time")
# Existing reviewed native Blender camera recipes, or explicitly held advanced
# routes. No false claim that a 2D canvas push is a 3D dolly or orbit.
CAMERA={
 "hold":"reaction_close","push":"slow_reveal","pull":"held_native_path_review",
 "orbit":"held_native_path_review","crane":"held_native_path_review","tracking":"held_native_path_review",
 "crash_zoom":"held_native_path_review","dolly_zoom":"held_native_path_review","handheld":"held_native_path_review",
 "top_down":"topdown_depth","bullet_time":"held_native_path_review",
}
SEMANTIC_EFFECTS={"hook":"pop","lead":"whoosh","body":"pop","gap":"whoosh","payoff":"clap","cta":"pop"}
PALETTE={"ink":(19,14,42),"paper":(243,241,251),"soft":(193,186,216),"accent":(111,239,203),
         "violet":(156,132,248),"amber":(252,197,100)}
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def req(ok,label):
    if not ok:raise ValueError(label)
def _finite(x,a,b): return type(x) in (float,int) and math.isfinite(x) and a<=x<=b
def _text(x,maxlen):return isinstance(x,str) and 1<=len(x)<=maxlen and x==x.strip() and "\n" not in x

@dataclass(frozen=True)
class Beat:
    role:str
    format:str
    headline:str
    items:tuple
    seconds:float
    camera:str
    source_ref:str
    source_checked:bool
    # Gap/payoff use matching independently reviewed factual resolution key.
    resolution_key:str=""
    cue:str=""
    keyword_topic:str=""
    visual_keywords:tuple=()

@dataclass(frozen=True)
class MapGraphic:
    # Original local, licensed, source-reviewed normalized linework; caller
    # must verify projection/geographic registration and not invent geography.
    points:tuple
    region:tuple
    source_sha256:str
    licence:str
    exact_registration_reviewed:bool
    non_boundary:bool

def check_map(m):
    req(type(m) is MapGraphic and type(m.points) is tuple and 2<=len(m.points)<=500
        and type(m.region) is tuple and len(m.region)==4 and all(_finite(x,0,1) for x in m.region)
        and m.region[0]<m.region[2] and m.region[1]<m.region[3]
        and all(type(p) is tuple and len(p)==2 and all(_finite(x,0,1) for x in p) for p in m.points)
        and isinstance(m.source_sha256,str) and len(m.source_sha256)==64 and all(c in "0123456789abcdef" for c in m.source_sha256)
        and m.licence in ("original-owned","public-domain-verified","cc0-verified","cc-by-verified")
        and m.exact_registration_reviewed is True and m.non_boundary is True,"EDITORIAL_MAP_SOURCE_REQUIRED")
    return m

def _item_limit(fmt):
    return 1 if fmt=="map" else 2 if fmt=="number" else 3

def validate_story(topic,beats,*,map_graphic=None):
    req(topic in TOPICS and type(beats) is tuple and len(beats)==6 and all(type(b) is Beat for b in beats)
        and tuple(b.role for b in beats)==ROLES,"EDITORIAL_NARRATIVE_ORDER")
    for b in beats:
        req(b.format in FORMATS and _text(b.headline,48) and type(b.items) is tuple and 1<=len(b.items)<=_item_limit(b.format)
            and all(_text(x,42) for x in b.items) and _finite(b.seconds,1.5,10) and b.camera in MOVES
            and _text(b.source_ref,250) and b.source_checked is True and b.cue==SEMANTIC_EFFECTS[b.role],
            "EDITORIAL_BEAT_INVALID")
        req(b.keyword_topic==topic,"EDITORIAL_KEYWORD_TOPIC")
        select_keywords(topic,b.format,b.visual_keywords,route="editorial_2d")
        if topic in ("clinical","india_geography","exam"):
            req(b.camera not in ("crash_zoom","dolly_zoom","handheld","bullet_time"),"EDITORIAL_PROTECT_FACTUAL_VISIBILITY")
    req(beats[0].seconds<=2.0 and beats[3].resolution_key and beats[3].resolution_key==beats[4].resolution_key
        and _text(beats[3].resolution_key,80),"EDITORIAL_UNRESOLVED_GAP")
    req(sum(x.seconds for x in beats)<=60,"EDITORIAL_RUNTIME_BUDGET")
    if topic=="india_geography":
        req(beats[0].format==beats[1].format=="map" and map_graphic is not None,"EDITORIAL_MAP_FIRST")
    if any(b.format=="map" for b in beats):check_map(map_graphic)
    elif map_graphic is not None:raise ValueError("EDITORIAL_UNNEEDED_MAP")
    return True

def author_story_review(topic,beats,*,map_graphic=None):
    validate_story(topic,beats,map_graphic=map_graphic)
    return tuple(author_scene_prompt(topic,b.format,b.visual_keywords,route="editorial_2d") for b in beats)

def camera_recipe(topic,move):
    req(topic in TOPICS and move in MOVES,"EDITORIAL_CAMERA_INVALID")
    if topic in ("clinical","india_geography","exam"):
        req(move not in ("crash_zoom","dolly_zoom","handheld","bullet_time"),"EDITORIAL_PROTECT_FACTUAL_VISIBILITY")
    value=CAMERA[move]
    return {"requested":move,"native_recipe":value,"ready_for_original_scene_review":value!="held_native_path_review",
            "native_3d_rendered":False}

def _ease(t):
    t=max(0.,min(1.,t));return t*t*(3-2*t)

def _font(sz,bold=False):
    return ImageFont.truetype(BOLD if bold else FONT,sz)
def _wrap(draw,text,font,max_width):
    lines=[];line=""
    for word in text.split():
        candidate=(line+" "+word).strip()
        if draw.textlength(candidate,font=font)<=max_width:line=candidate
        else:
            req(bool(line) and draw.textlength(word,font=font)<=max_width,"EDITORIAL_TEXT_TOO_WIDE")
            lines.append(line);line=word
    if line:lines.append(line)
    req(len(lines)<=2,"EDITORIAL_TEXT_TOO_TALL")
    return lines

def render_frame(beat,t,size=(360,640),*,map_graphic=None):
    """Render actual native RGB frame with short labels; held camera moves are
    never imitated or claimed. Only hold/push/pull/2D tracking have canvas motion.
    On-screen labels are not subtitles; no authored estimate called ASR.
    """
    req(type(beat) is Beat and _finite(t,0,beat.seconds) and size in ((360,640),(720,1280),(1080,1920)),
        "EDITORIAL_FRAME_INVALID")
    req(beat.camera in ("hold","push","pull","tracking"),"EDITORIAL_NATIVE_3D_CAMERA_NOT_RENDERED")
    req(beat.format in FORMATS and _text(beat.headline,48) and type(beat.items) is tuple and 1<=len(beat.items)<=_item_limit(beat.format) and all(_text(x,42) for x in beat.items),
        "EDITORIAL_FRAME_CONTENT")
    select_keywords(beat.keyword_topic,beat.format,beat.visual_keywords,route="editorial_2d")
    if beat.format=="map":check_map(map_graphic)
    w,h=size; sc=w/360
    im=Image.new("RGB",size,PALETTE["ink"]);d=ImageDraw.Draw(im)
    def px(v):return round(v*sc)
    def box(x0,y0,x1,y1):return tuple(px(v) for v in (x0,y0,x1,y1))
    def rounded(x0,y0,x1,y1,fill,rad=10):d.rounded_rectangle(box(x0,y0,x1,y1),radius=px(rad),fill=fill)
    def label(text,x,y,sz,color,bold=False,limit=300):
        f=_font(px(sz),bold)
        for i,line in enumerate(_wrap(d,text,f,px(limit))):
            d.text((px(x),px(y+i*(sz+3))),line,font=f,fill=color,anchor="lt")
    phase=_ease(t/.45)
    # Small motion on original cards only; entire text layer remains sharp and
    # never tracks a map/camera outside safe area.
    shift=round(8*(1-phase)) if beat.camera in ("push","tracking") else round(4*phase) if beat.camera=="pull" else 0
    # No technical, AI/3D/debug, preview badge or decorative footer on canvas.
    label(beat.headline,24,86,27,PALETTE["paper"],True,310)
    # Native 2D infographic, clean actions are semantic rather than arbitrary.
    if beat.format=="map":
        region=map_graphic.region
        def p(x,y):return (px(45+x*270),px(190+y*220))
        rounded(24,180,336,440,(39,32,62),16)
        d.line([p(x,y) for x,y in map_graphic.points],fill=PALETTE["accent"],width=px(3))
        x0,y0=p(region[0],region[1]);x1,y1=p(region[2],region[3])
        d.rectangle((x0,y0,x1,y1),outline=PALETTE["amber"],width=px(2))
        label(beat.items[0],34,467,19,PALETTE["paper"],True,290)
    elif beat.format=="number":
        rounded(24,194+shift,336,362+shift,(45,36,75),18)
        label(beat.items[0],42,230+shift,44,PALETTE["accent"],True,275)
        if len(beat.items)>1:label(beat.items[1],42,304+shift,17,PALETTE["paper"],False,285)
    elif beat.format=="timeline":
        d.line(box(48,200,48,410),fill=PALETTE["violet"],width=px(3))
        for i,item in enumerate(beat.items):
            if t+.01>=.35*i:
                yy=200+90*i;d.ellipse(box(40,yy-8,56,yy+8),fill=PALETTE["accent"])
                label(item,74,yy-8,18,PALETTE["paper"],True,240)
    elif beat.format=="document":
        # Original editorial fact card, not an official government facsimile.
        rounded(24,187,336,449,(48,41,76),16)
        label("SOURCE HIGHLIGHT",40,207,13,PALETTE["soft"],True,285)
        for i,item in enumerate(beat.items):
            if t+.01>=.35*i:
                yy=248+59*i;rounded(38,yy-4,322,yy+48,(61,52,91),8)
                label(item,48,yy+4,16,PALETTE["accent"] if i==0 else PALETTE["paper"],True,263)
    else:
        for i,item in enumerate(beat.items):
            if t+.01>=.35*i:
                yy=190+i*82+shift;rounded(24,yy,336,yy+67,(48,41,76),12)
                label(item,39,yy+15,20,PALETTE["accent"] if beat.role=="payoff" else PALETTE["paper"],True,280)
    # No long paragraph or time-estimated subtitle.
    # SFX-only preview provenance goes in receipt/file description, not on canvas.
    return im

def cue_plan(beats):
    """Original no-music cue timeline for preview, not a narrated mix.
    Actual voice/timer alignment requires independent timing and review.
    """
    from cinematic_mix import Cue
    cue=[];elapsed=0.
    for n,b in enumerate(beats):
        cue.append(Cue(b.cue,round(elapsed+.10,6),.18,-21,0,83+n,b.role+" visual change"))
        elapsed+=b.seconds
    return tuple(cue)


@dataclass(frozen=True)
class Caption:
    start:float
    end:float
    text:str
    emphasis:str

def _phrase_ranges(text,phrase):
    """Exact whitespace-token phrase ranges; no substring matches."""
    words=text.split();target=phrase.split()
    if not target:return ()
    return tuple((i,i+len(target)) for i in range(len(words)-len(target)+1) if words[i:i+len(target)]==target)

def verified_caption_overlay(frame,t,*,caption,actual_audio_sha256,timing_receipt_sha256,
                             actual_alignment_reviewed,actual_voice_present):
    """Overlay one short actual timed subtitle, never infer speech timing.
    Caller pins independently validated media/timing receipt before using.
    No caller-supplied coordinates; only fixed lower safe band.
    """
    validsha=lambda s:isinstance(s,str) and len(s)==64 and all(c in "0123456789abcdef" for c in s)
    req(actual_alignment_reviewed is True and actual_voice_present is True
        and validsha(actual_audio_sha256) and validsha(timing_receipt_sha256)
        and type(caption) is Caption and _finite(caption.start,0,120) and _finite(caption.end,caption.start+.25,120)
        and caption.end-caption.start<=5 and _text(caption.text,76) and 1<=len(caption.text.split())<=12
        and isinstance(caption.emphasis,str) and (not caption.emphasis or _phrase_ranges(caption.text,caption.emphasis))
        and _finite(t,0,120) and frame.size in ((360,640),(720,1280),(1080,1920)),
        "EDITORIAL_ACTUAL_CAPTION_PROOF_REQUIRED")
    out=frame.copy()
    if not caption.start<=t<caption.end:return out
    w,h=out.size;scale=w/360;d=ImageDraw.Draw(out);font=_font(round(21*scale),True)
    lines=_wrap(d,caption.text,font,round(294*scale));x0=round(22*scale);y0=round(483*scale)
    d.rounded_rectangle((x0,y0,round(338*scale),round((483+len(lines)*28+18)*scale)),radius=round(10*scale),fill=(15,12,31))
    # Mark exact contiguous whitespace tokens, including across a wrapped line.
    # Draw one continuous line first only when no emphasis to preserve kerning.
    spans=_phrase_ranges(caption.text,caption.emphasis); index=0
    for n,line in enumerate(lines):
        x=x0+round(12*scale); y=y0+round((10+28*n)*scale)
        if not spans:
            d.text((x,y),line,font=font,fill=PALETTE["paper"],anchor="lt")
            continue
        offset=0.
        for token in line.split():
            highlighted=any(a<=index<b for a,b in spans)
            d.text((x+round(offset),y),token,font=font,fill=PALETTE["accent"] if highlighted else PALETTE["paper"],anchor="lt")
            offset+=d.textlength(token+" ",font=font);index+=1
    return out
