"""Held continuous-motion Nursing concept fixture. No provider, publishing or credentials.

The production candidate must use the already-approved single Kore speech call
and measured audio duration; this module provides deterministic picture timing.
"""
from hashlib import sha256
from html import escape
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parent
FPS=30
PREVIEW_SPOKEN=53.0
HOLD_SECONDS=2
MIN_TOTAL=50
MAX_TOTAL=60
MAX_SPOKEN=55
PINS={
    "nursing-motion-heart-conduction-v1": "e322444df3ae5be35073b494bb73ee57784d30751264eed169d8e5d7a504b0d0",
    "nursing-motion-nephron-filtration-v1": "a05560f700468d65a8eafefc86b871c18a7c53b1de62b9b3a7c5b066d2efe52e",
    "nursing-motion-pressure-prevention-v1": "8372c6671d6635cf1a487b69abe3d21e2484a35f2222218f0be3dc9bf4e705ff"
}
ALLOWED_HOSTS={"www.nhlbi.nih.gov","training.seer.cancer.gov","www.ncbi.nlm.nih.gov",
               "www.niddk.nih.gov","medlineplus.gov","www.internationalguideline.com"}
TAGS={"g","path","rect","circle","ellipse","text","line","polygon","polyline"}
ATTRS={"d","x","y","width","height","rx","ry","cx","cy","r","x1","y1","x2","y2","points",
       "stroke","stroke-width","stroke-opacity","stroke-dasharray","stroke-linecap","stroke-linejoin",
       "fill","fill-opacity","font-size","font-weight","text-anchor","transform"}

def digest(value):
    return sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def verify_scene(svg):
    if not isinstance(svg,str) or len(svg)>15000 or any(x in svg.lower() for x in
        ("<!","<?","href","url(","script","onload","foreignobject","style=")):
        raise ValueError("Unreviewed or network-dependent SVG content.")
    root=ET.fromstring("<svg>"+svg+"</svg>")
    for node in list(root.iter())[1:]:
        if node.tag not in TAGS or any(k not in ATTRS for k in node.attrib):
            raise ValueError("Unreviewed scene tag/attribute.")
        if node.text and node.text.strip() and node.tag!="text":
            raise ValueError("Unexpected scene text.")

def validate(manifest,scenes):
    if manifest.get("status")!="held-offline-theory-motion-pilot" or manifest.get("version")!=1:
        raise ValueError("Motion pilot must remain explicitly held.")
    if manifest["speech"]!={"model":"gemini-3.8-flash-lite-tts","voice":"Kore","language":"hi","calls":1,
                            "tempo":1.0,"goal_seconds":[50,60],"preview_seconds":55,"hold_seconds":2}:
        raise ValueError("Approved voice/one-call/target duration changed.")
    ids=set();canonical=set();seen_scenes=set()
    for record in manifest["records"]:
        ident=record["id"]
        bare={k:v for k,v in record.items() if k!="record_sha256"}
        if (ident in ids or PINS.get(ident)!=record["record_sha256"] or digest(bare)!=PINS[ident]
                or record["canonical_lesson_id"] in canonical or len(record["steps"])!=5
                or len(record["title_lines"])!=2 or len(record["memory_cue"])>65):
            raise ValueError("Reviewed source/visual/script identity changed.")
        words=sum(len(step["hi"].split()) for step in record["steps"])
        if not 100<=words<=125:
            raise ValueError("Reviewed script is outside the provisional natural speech budget.")
        for source in record["sources"]:
            u=urlsplit(source["url"])
            if u.scheme!="https" or u.hostname not in ALLOWED_HOSTS or not u.path or not source["locator"] or not source["supports"]:
                raise ValueError("Source is not in the authoritative reviewed set.")
        for step in record["steps"]:
            key=step["scene"]
            if key not in scenes or record["scene_sha256"].get(key)!=digest(scenes[key]):
                raise ValueError("Reviewed diagram geometry changed.")
            verify_scene(scenes[key]);seen_scenes.add(key)
            if (step["mode"] not in ("flow","pulse") or not step["hi"] or len(step["caption"])!=2
                    or len(step["heading"])>44 or any(len(line)>55 for line in step["caption"])
                    or not 1<=len(step["routes"])<=4 or not any("\u0900"<=c<="\u097f" for c in step["hi"])):
                raise ValueError("Invalid reviewed concept step.")
            for path in step["routes"]:
                if not path or (step["mode"]=="flow" and len(path)<2) or (step["mode"]=="pulse" and len(path)!=1):
                    raise ValueError("Invalid motion path.")
                if any(len(p)!=2 or not (0<=p[0]<=800 and 0<=p[1]<=660) for p in path):
                    raise ValueError("Motion path outside reviewed diagram.")
        ids.add(ident);canonical.add(record["canonical_lesson_id"])
    if ids!=set(PINS) or seen_scenes!=set(scenes):
        raise ValueError("Unexpected concept/scene inventory.")
    return len(ids)

def contract(record):
    """Metadata for a future integrated publisher, never an API request."""
    return {"lesson_id":record["canonical_lesson_id"],
            "motion_id":record["id"],"source_pin":record["record_sha256"],
            "transcript":" ".join(s["hi"] for s in record["steps"]),
            "language":"hi","model":"gemini-3.8-flash-lite-tts","voice":"Kore",
            "speech_requests":1,"speed":1.0,"hold_seconds":HOLD_SECONDS,
            "weights":[len(s["hi"].split()) for s in record["steps"]],
            "nominal_ist":"20:00","extra_posts":0}

def timeline(record,spoken_seconds):
    """Allocate exact measured speech frames and a 2s final reminder.

    Word-count weights are approximate visual cues, not word-level timestamps.
    This accepts only a measured length in the target window, no time stretch,
    truncation, artificial padding, retries, extra calls or schedule changes.
    """
    if type(spoken_seconds) not in (int,float) or not math.isfinite(spoken_seconds) or not 0<spoken_seconds<=MAX_SPOKEN:
        raise ValueError("Actual approved speech must be within shared provider duration limit.")
    frames=math.ceil(spoken_seconds*FPS)
    hold=HOLD_SECONDS*FPS
    if not MIN_TOTAL*FPS<=frames+hold<=MAX_TOTAL*FPS:
        raise ValueError("Actual speech and final hold do not meet 50–60s target; hold post.")
    weights=contract(record)["weights"]
    shares=[frames*w/sum(weights) for w in weights]
    counts=[math.floor(x) for x in shares]
    for i in sorted(range(len(counts)),key=lambda x:(-(shares[x]-counts[x]),x))[:frames-sum(counts)]:
        counts[i]+=1
    if any(n<5*FPS for n in counts):
        raise ValueError("A visual teaching step is too short.")
    return {"fps":FPS,"spoken_frames":frames,"stage_frames":counts,"hold_frames":hold,"total_frames":frames+hold}

def state_at(clock,frame):
    if type(frame) is not int or not 0<=frame<clock["total_frames"]:
        raise ValueError("Frame outside approved timeline.")
    start=0
    for i,n in enumerate(clock["stage_frames"]):
        if frame<start+n:
            return i,(frame-start)/max(1,n-1)
        start+=n
    return len(clock["stage_frames"])-1,1.0

def point_at(points,t):
    if len(points)==1:return tuple(points[0])
    pieces=[math.dist(a,b) for a,b in zip(points,points[1:])]
    distance=max(0,min(t,1))*sum(pieces)
    for (a,b),length in zip(zip(points,points[1:]),pieces):
        if distance<=length or length==pieces[-1] and a==points[-2]:
            ratio=distance/max(length,1e-9)
            return a[0]+(b[0]-a[0])*ratio,a[1]+(b[1]-a[1])*ratio
        distance-=length
    return tuple(points[-1])

def motion_markers(step,t):
    if not 0<=t<=1:raise ValueError("Invalid motion progress.")
    points=[point_at(path,t) for path in step["routes"]]
    radius=12+8*math.sin(math.pi*t)**2 if step["mode"]=="pulse" else 12
    return points,radius

def overlay(step,t):
    points,radius=motion_markers(step,t)
    parts=[]
    for path,p in zip(step["routes"],points):
        if step["mode"]=="flow":
            route=" ".join(f"{x},{y}" for x,y in path)
            parts.append(f'<polyline points="{route}" fill="none" stroke="#B98536" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="12 9" opacity=".85"/>')
        x,y=p
        parts.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{radius+6:.3f}" fill="none" stroke="#D89B39" stroke-width="4" opacity=".8"/>')
        parts.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{radius:.3f}" fill="#F2C46D" stroke="#754B24" stroke-width="3"/>')
    return "".join(parts)

def render_svg(record,scenes,step_index,progress,*,narrated=False):
    step=record["steps"][step_index]
    visual=overlay(step,progress)
    title1,title2=map(escape,record["title_lines"])
    line1,line2=map(escape,step["caption"])
    heading=escape(step["heading"])
    cue=escape(record["memory_cue"]) if step_index==len(record["steps"])-1 else "Notice the highlighted pathway"
    disclosure="AI-generated narration" if narrated else "Silent offline motion pilot"
    bar=180*(step_index+1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
<rect width="1080" height="1920" fill="#F5F1FC"/>
<rect x="0" y="0" width="1080" height="12" fill="#6A49B8"/>
<g font-family="DejaVu Sans, sans-serif" fill="#30214A">
<rect x="86" y="145" width="64" height="64" rx="18" fill="#6946B9"/>
<text x="118" y="190" text-anchor="middle" font-size="41" font-weight="750" fill="#FFFFFF">J</text>
<text x="174" y="174" font-size="38" font-weight="750">JustMockAI</text>
<text x="174" y="206" font-size="22" font-weight="700" fill="#66537F">NURSING · NORCET / STAFF NURSE</text>
<text x="86" y="279" font-size="62" font-weight="750">{title1}</text>
<text x="86" y="342" font-size="50" font-weight="700" fill="#6946B9">{title2}</text>
<rect x="86" y="375" width="900" height="12" rx="6" fill="#E4DAF5"/>
<rect x="86" y="375" width="{bar}" height="12" rx="6" fill="#6946B9"/>
<rect x="86" y="423" width="908" height="758" rx="30" fill="#FFFFFF" stroke="#DFD6EE" stroke-width="4"/>
<g transform="translate(140 462)">{scenes[step["scene"]]}<g id="motion-overlay">{visual}</g></g>
<text x="86" y="1235" font-size="28" font-weight="750" fill="#6946B9">STEP {step_index+1} / 5</text>
<text x="86" y="1300" font-size="42" font-weight="750">{heading}</text>
<text x="86" y="1365" font-size="35" font-weight="550">{line1}</text>
<text x="86" y="1414" font-size="35" font-weight="550">{line2}</text>
<rect x="86" y="1462" width="908" height="90" rx="19" fill="#EAE1FA"/>
<text x="111" y="1502" font-size="23" font-weight="750" fill="#6946B9">EXAM MEMORY CUE</text>
<text x="111" y="1533" font-size="28" font-weight="700">{cue}</text>
<text x="86" y="1608" font-size="30" font-weight="700" fill="#6946B9">justmockai.com</text>
<text x="86" y="1650" font-size="24" font-weight="600" fill="#66537F">{disclosure} · original schematic</text>
</g>
</svg>"""

def load():
    manifest=json.loads((ROOT/"concepts.json").read_text(encoding="utf-8"))
    scenes=json.loads((ROOT/"scenes.json").read_text(encoding="utf-8"))
    validate(manifest,scenes)
    return manifest,scenes

def main():
    manifest,scenes=load()
    for record in manifest["records"]:
        clock=timeline(record,PREVIEW_SPOKEN)
        print(record["id"],len(contract(record)["transcript"].split()),"words;",
              clock["total_frames"]/FPS,"s silent preview;",clock["stage_frames"],"stage frames")
if __name__=="__main__":main()
