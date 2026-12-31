"""Held, offline visual theory pilot. No scheduling, API, ledger writes, or publisher."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import json, math, re
from PIL import Image, ImageDraw, ImageFont

W,H=1080,1920
NAVY="#102B40"; IVORY="#F6F2EA"; AMBER="#EFB641"; AMBER_DARK="#925B00"
BLUE="#1A80BD"; GREEN="#247D67"; ORANGE="#A9562D"; MUTED="#54636F"; LINE="#D3D7D0"
CATALOG=Path(__file__).with_name("theory_catalog.json")
INTRO=.6; OUTRO=1.4; GUARD=.08
DIAGRAMS={"rain-shadow","drainage","revenue","money-bill"}
REVIEWED={
    "theory-ssc-western-ghats-rain-shadow-v1":"028b282146bdc6b9a53d938692bf99f0e06f56d523ad228d4fdb46cdff9e6869",
    "theory-ssc-peninsular-drainage-v1":"382bbebab587fadbab826b586f58d195ee30b44c705ed5026cc27e09d91f7c3e",
    "theory-ssc-land-revenue-systems-v1":"d1df0e7a2589d67916ef6f88ee496d8cdf2d26f6ff317eeccd0c504e46ae90f7",
    "theory-ssc-money-bill-article109-v1":"dc5d277346fdff01d87b62e598cceff5d5d208588d4786ad093bf7156cf80c35",
}

def canonical(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")

def fingerprint(lesson):
    return sha256(canonical(lesson)).hexdigest()

def load_catalog():
    data=json.loads(CATALOG.read_text(encoding="utf-8"))
    if data.get("version")!=1:raise ValueError("Unreviewed catalog version")
    rows=data["lessons"]
    if not isinstance(rows,list) or not 3<=len(rows)<=5:raise ValueError("Unexpected inventory")
    ids=set(); themes=set()
    for l in rows:
        if set(l)!={"id","theme","topic","anchors","title","subtitle","source","references","diagram","scenes"}:
            raise ValueError("Unexpected lesson fields")
        if not re.fullmatch(r"theory-ssc-[a-z0-9-]+-v[1-9][0-9]*",l["id"]) or l["id"] in ids or l["theme"] in themes:
            raise ValueError("Duplicate/invalid lesson identity")
        if fingerprint(l)!=REVIEWED.get(l["id"]):raise ValueError("Lesson changed since factual review")
        ids.add(l["id"]);themes.add(l["theme"])
        if l["diagram"] not in DIAGRAMS or not l["anchors"] or len(set(l["anchors"]))!=len(l["anchors"]):
            raise ValueError("Unreviewed diagram or anchors")
        if not l["references"] or any(not x["url"].startswith("https://") or not x["pin"] for x in l["references"]):
            raise ValueError("Missing factual evidence")
        if len(l["scenes"])!=6:raise ValueError("Expected six teaching stages")
        for s in l["scenes"]:
            if set(s)!={"label","lines","takeaway","hi"} or len(s["lines"])!=2 or not re.search(r"[\u0900-\u097f]",s["hi"]):
                raise ValueError("Invalid teaching scene")
            if "OPTION " in s["label"].upper() or "QUESTION " in s["label"].upper() or "COUNTDOWN" in s["label"].upper():
                raise ValueError("Theory-only content required")
        words=len(transcript(l).split())
        if not 125<=words<=150:raise ValueError("Narration length outside editorial target")
    if ids!=set(REVIEWED):raise ValueError("Reviewed inventory incomplete")
    return rows

def transcript(lesson):
    # Single continuous reviewed Indian Hindi transcript. This is the exact
    # future one-call speech text, no provider translation or extra CTA audio.
    return " ".join(s["hi"] for s in lesson["scenes"])

def choose(rows,*,used_theory_ids,recent_themes,recent_topics,recent_anchor_ids):
    """No mutations or fallback: the caller supplies validated historical context."""
    proposed=[l for l in rows if l["id"] not in used_theory_ids and l["theme"] not in recent_themes
              and l["topic"] not in recent_topics and not set(l["anchors"]).intersection(recent_anchor_ids)]
    if not proposed:raise RuntimeError("No eligible reviewed theory lesson; replenish or park slot.")
    return proposed[0]

@dataclass(frozen=True)
class Cue:
    kind:str
    start:float
    duration:float

@dataclass(frozen=True)
class Timing:
    seconds:float
    boundaries:tuple
    speech_intervals:tuple
    cues:tuple
    def at(self,t):
        if not math.isfinite(t):raise ValueError("Invalid frame time")
        t=max(0,min(self.seconds,t))
        i=min(5,sum(t>=b for b in self.boundaries[1:]))
        a=self.boundaries[i];b=self.boundaries[i+1] if i<5 else self.seconds
        return i,max(0,min(1,(t-a)/(b-a)))

def timeline(lesson,voice_seconds,gaps=()):
    """Measured TTS seconds, and explicitly measured low-energy gaps on source WAV.
    No retime/truncate/rerender request. If outside 50–60 seconds total, stop.
    Text-length weighting is a visual approximation, not ASR alignment.
    Only snap to a nearby, qualifying silence gap; never claim exact word timing.
    """
    if not math.isfinite(voice_seconds) or not 48<=voice_seconds<=58:
        raise ValueError("One-call narration duration outside 50–60s total")
    total=INTRO+voice_seconds+OUTRO
    last=0
    valid=[]
    for a,b in gaps:
        if not all(math.isfinite(x) for x in (a,b)) or not last<=a<b<=voice_seconds:
            raise ValueError("Unsorted/invalid measured silence gaps")
        last=b
        if b-a>=.36:valid.append((INTRO+a,INTRO+b))
    lengths=[len(s["hi"].split()) for s in lesson["scenes"]]
    expected=[INTRO+voice_seconds*sum(lengths[:i])/sum(lengths) for i in range(1,6)]
    boundaries=[0.0]; selected=[]
    for t in expected:
        eligible=[(a,b) for a,b in valid if (a,b) not in selected and abs((a+b)/2-t)<=1.6
                  and (a+b)/2-boundaries[-1]>=4]
        if eligible:
            a,b=min(eligible,key=lambda x:abs(sum(x)/2-t));selected.append((a,b))
            boundaries.append((a+b)/2)
        else:boundaries.append(t)
    if any(b-a<4 for a,b in zip(boundaries,[*boundaries[1:],total])):
        raise ValueError("Unreadable theory scene duration")
    cues=[Cue("whoosh",.05,.25)]
    for i,(a,b) in enumerate(selected):
        d=min(.30,b-a-2*GUARD-.01)
        if d>=.2:cues.append(Cue(("pop","whoosh","clap","impact","pop")[i],a+GUARD+.005,d))
    cues.append(Cue("pop",total-.40,.22))
    intervals=[];prev=INTRO
    for a,b in sorted(selected):
        if prev<a:intervals.append((prev,a))
        prev=b
    if prev<INTRO+voice_seconds:intervals.append((prev,INTRO+voice_seconds))
    for c in cues:
        if any(c.start < b+GUARD and a-GUARD < c.start+c.duration for a,b in intervals):
            raise AssertionError("SFX overlaps spoken interval")
    return Timing(total,tuple(boundaries),tuple(intervals),tuple(sorted(cues,key=lambda c:c.start)))

class Artwork:
    """Chrome is supplied by the exact existing verified SSC brand adapter.
    It is immutable to this renderer. All body art below is original geometry.
    """
    def __init__(self,chrome,font_regular,font_bold):
        if chrome.size!=(W,H):raise ValueError("Brand chrome must be 1080×1920")
        self.chrome=chrome.convert("RGB").copy()
        self.font_regular=font_regular;self.font_bold=font_bold
        self.fonts={}
    def f(self,size,bold=True):
        k=(size,bold)
        if k not in self.fonts:self.fonts[k]=ImageFont.truetype(self.font_bold if bold else self.font_regular,size)
        return self.fonts[k]
    def text(self,d,xy,s,size,color=NAVY,bold=True,anchor="lt"):
        d.text(xy,s,font=self.f(size,bold),fill=color,anchor=anchor)
    def fit(self,d,xy,s,width,max_size=44,min_size=29,color=NAVY,bold=True,anchor="lt"):
        for size in range(max_size,min_size-1,-1):
            if d.textlength(s,font=self.f(size,bold))<=width:
                self.text(d,xy,s,size,color,bold,anchor);return
        raise ValueError("Theory text does not fit safe width")
    def box(self,d,xy,fill,outline=None,r=20):
        d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=3)
    def arrow(self,d,points,color,progress):
        d.line(points,fill=color,width=11,joint="curve")
        a,b=points[-2],points[-1]
        theta=math.atan2(b[1]-a[1],b[0]-a[0]);L=29
        d.polygon([b,(b[0]-L*math.cos(theta-.52),b[1]-L*math.sin(theta-.52)),
                   (b[0]-L*math.cos(theta+.52),b[1]-L*math.sin(theta+.52))],fill=color)
        # Moving dots on segments communicate direction without blinking text.
        distances=[math.dist(a,b) for a,b in zip(points,points[1:])]
        total=sum(distances)
        for i in range(6):
            dist=((progress*.9+i/6)%1)*total
            for (a,b),length in zip(zip(points,points[1:]),distances):
                if dist<=length:
                    f=dist/length; x=a[0]+f*(b[0]-a[0]);y=a[1]+f*(b[1]-a[1])
                    d.ellipse((x-7,y-7,x+7,y+7),fill="#FFFFFF");break
                dist-=length
    def pill(self,d,x,y,s,fill="#FFFFFF",color=NAVY,w=230):
        self.box(d,(x,y,x+w,y+63),fill,LINE,12)
        self.fit(d,(x+w/2,y+31),s,w-22,32,21,color,True,"mm")
    def rain(self,d,i,p):
        self.box(d,(64,495,944,1195),"#E4F3FB","#B5CFDC")
        self.text(d,(95,525),"WEST",33,BLUE);self.text(d,(913,525),"EAST",33,ORANGE,anchor="rt")
        ridge=[(76,1020),(243,1020),(353,907),(437,768),(510,650),(560,720),(650,843),(748,953),(932,939),(932,1180),(76,1180)]
        d.polygon(ridge,fill="#9EBE8A")
        d.polygon([(510,650),(560,720),(650,843),(748,953),(932,939),(932,1180),(598,1180),(598,950)],fill="#D8B884")
        d.polygon([(76,1020),(243,1020),(243,1180),(76,1180)],fill="#7BC6E6")
        d.line(ridge[:9],fill="#5A7850",width=5,joint="curve")
        self.text(d,(510,598),"Western Ghats",35,NAVY,anchor="mt")
        self.text(d,(154,1060),"Arabian Sea",27,BLUE,anchor="mt")
        self.text(d,(357,1090),"Windward",30,GREEN,anchor="mt");self.text(d,(764,1060),"Leeward",30,ORANGE,anchor="mt")
        if i>=1:
            self.arrow(d,[(110,936),(254,912),(360,800),(467,696)],BLUE,p)
            self.pill(d,95,637,"Moist sea wind","#D3EAF7",BLUE,255)
        if i>=2:
            for x,y,r in [(360,756,51),(416,733,44),(455,759,42)]:
                d.ellipse((x-r,y-r*.55,x+r,y+r*.55),fill="#F7FBFF",outline="#A8C8DB",width=3)
            self.text(d,(95,722),"Rises + cools",30,BLUE)
        if i>=3:
            for n in range(12):
                x=287+n%6*27;y=790+(n//6*33+p*160+n*13)%126
                d.line((x,y,x-9,y+22),fill=BLUE,width=5)
            self.pill(d,94,835,"More rain","#D3EAF7",BLUE,175)
        if i>=4:
            self.arrow(d,[(579,700),(679,790),(817,889),(905,899)],ORANGE,p)
            self.pill(d,650,754,"Sinks + warms","#F9E2C3",ORANGE,270)
            self.pill(d,757,986,"Less rain","#F9E2C3",ORANGE,157)
    def drainage(self,d,i,p):
        self.box(d,(64,495,944,1195),"#F3F5ED",LINE)
        self.box(d,(78,552,246,1137),"#C6E5F7",None,16);self.box(d,(762,552,930,1137),"#C6E5F7",None,16)
        self.text(d,(162,580),"WEST",30,BLUE,anchor="mt");self.text(d,(846,580),"EAST",30,BLUE,anchor="mt")
        self.text(d,(162,626),"Arabian",25,BLUE,anchor="mt");self.text(d,(162,661),"Sea",25,BLUE,anchor="mt")
        self.text(d,(846,626),"Bay of",25,BLUE,anchor="mt");self.text(d,(846,661),"Bengal",25,BLUE,anchor="mt")
        self.text(d,(504,535),"Peninsular rivers",35,NAVY,anchor="mt")
        # These are abstract directional arrows, not a map or relative locations.
        rows=[("Narmada",720,1,True),("Tapi",820,2,True),("Mahanadi",900,3,False),("Godavari",1000,3,False),("Krishna",1100,3,False)]
        for label,y,stage,west in rows:
            if i<stage:continue
            self.pill(d,370,y-45,label,"#FFFFFF",NAVY,268)
            self.arrow(d,[(365 if west else 645,y-13),(254 if west else 755,y-13),(188 if west else 819,y-13)],BLUE,p)
    def revenue(self,d,i,p):
        self.box(d,(64,495,944,1195),"#FBF5E6",LINE)
        entries=[
            ("Permanent Settlement (1793)",["Peasants","Zamindar","Company"],"#E3EEDB"),
            ("Ryotwari",["Cultivator","Company"],"#D5E9F6"),
            ("Mahalwari",["Village / mahal","Company"],"#F5DEC2")]
        for n,(label,nodes,color) in enumerate(entries):
            y=530+n*208; active=i>=([1,3,4][n]); fill=color if active else "#F1F0E8"
            self.box(d,(87,y,921,y+188),fill,LINE,18)
            self.text(d,(110,y+18),label,30,NAVY)
            if not active:continue
            positions=[110,390,670] if len(nodes)==3 else [177,660]
            for x,node in zip(positions,nodes):self.pill(d,x,y+91,node,"#FFFFFF",NAVY,208)
            for a,b in zip(positions,positions[1:]):self.arrow(d,[(a+212,y+122),(b-10,y+122)],GREEN if n==0 else BLUE,p)
    def money(self,d,i,p):
        self.box(d,(64,495,944,1195),"#EAF1F7",LINE)
        self.pill(d,340,530,"Lok Sabha","#D8EAD8",NAVY,330)
        if i>=2:
            self.arrow(d,[(504,597),(504,668)],BLUE,p)
            self.pill(d,340,676,"Rajya Sabha","#D3EAF7",NAVY,330)
            self.pill(d,340,756,"14 days from receipt","#FFE6B7",AMBER_DARK,330)
        if i>=3:
            self.arrow(d,[(503,823),(503,865)],BLUE,p)
            self.pill(d,298,877,"Lok Sabha decides","#D8EAD8",NAVY,412)
            self.arrow(d,[(504,942),(504,975),(281,975),(281,1005)],GREEN,p)
            self.arrow(d,[(504,942),(504,975),(727,975),(727,1005)],ORANGE,p)
            self.pill(d,103,1010,"Accept some / all","#D8EAD8",GREEN,362)
            self.pill(d,543,1010,"Reject suggestions","#F5DEC2",ORANGE,362)
        if i>=4:self.pill(d,201,1103,"No return in 14 days → deemed passed","#FFFFFF",NAVY,608)
    def render(self,lesson,index,progress):
        if type(index) is not int or not 0<=index<6 or not math.isfinite(progress) or not 0<=progress<=1:
            raise ValueError("Invalid scene")
        im=self.chrome.copy();d=ImageDraw.Draw(im)
        # Paint body only (existing header/footer outside body are preserved).
        d.rectangle((0,267,W,1659),fill=IVORY)
        self.box(d,(64,286,440,345),AMBER,None,15)
        self.fit(d,(82,301),lesson["topic"].upper(),340,30,24)
        self.text(d,(944,302),"SSC-STYLE • ORIGINAL",25,MUTED,True,"rt")
        self.fit(d,(64,366),lesson["title"],880,63,44)
        self.fit(d,(64,437),lesson["subtitle"],880,42,32,AMBER_DARK)
        kind=lesson["diagram"]
        {"rain-shadow":self.rain,"drainage":self.drainage,"revenue":self.revenue,"money-bill":self.money}[kind](d,index,progress)
        note="Cross-section illustration · not to scale" if kind=="rain-shadow" else ("Direction schematic · not a map" if kind=="drainage" else "Original simplified teaching diagram")
        self.text(d,(504,1210),note,26,MUTED,False,"mt")
        scene=lesson["scenes"][index]
        self.box(d,(64,1260,944,1482),"#FFFFFF",LINE)
        self.fit(d,(92,1281),scene["label"],824,31,23,AMBER_DARK)
        for j,s in enumerate(scene["lines"]):self.fit(d,(92,1340+j*57),s,824,43,29)
        self.box(d,(64,1500,944,1579)," #E1F0E7".strip(),LINE,20)
        self.fit(d,(504,1540),scene["takeaway"],824,34,26,GREEN,True,"mm")
        self.fit(d,(504,1602),lesson["source"]+" · AI voice preview",880,24,19,MUTED,False,"mt")
        return im
