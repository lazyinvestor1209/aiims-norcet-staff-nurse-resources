"""Original animated teaching Reel; preview only, no network or publication."""
import argparse, datetime as dt, hashlib, json, math, subprocess, wave
from array import array
from pathlib import Path
import nursing_brand as nursing
from PIL import ImageDraw
import reel_preview as design
from publisher import fresh_state
from concept_lessons import LESSONS

ROOT=Path(__file__).resolve().parents[1]
W,H,FPS,SECONDS=1080,1920,30,50
TEACH_SECONDS=9
MOTION_FPS=10
AUDIO_RATE=48000
AUDIO_DESCRIPTION="Original soft tonal piano/mallet focus instrumental; gentle spaced notes, no countdown ticks, sampled music, noise or rain"
# Dedicated 22:00 reserve; do not consume morning pairs or carousel lesson IDs.
# New original teaching summaries source-checked against NCI SEER on 2026-12-28.
REEL_LESSONS=(
 {"id":"reel-concept-cns-protection-v1","topic":"How the CNS is protected","subject":"Nervous System","source_name":"NIH/NCI SEER","source":"https://training.seer.cancer.gov/anatomy/nervous/organization/cns.html",
  "cards":(
   ("Start with bone",("Skull","Brain"),"The skull surrounds the brain. Vertebrae form the bony protection around the spinal cord.","Bone forms the outer shield."),
   ("The tough outer layer",("Bone","Dura mater"),"The dura is a strong outer membrane around the brain and spinal cord.","Dura is the outer meningeal layer."),
   ("The middle layer",("Dura","Arachnoid"),"The arachnoid sits inside the dura and has delicate web-like strands.","Arachnoid is the middle layer."),
   ("Fluid beneath the arachnoid",("Arachnoid","CSF","Pia"),"Cerebrospinal fluid occupies the space beneath the arachnoid and above the pia.","CSF is in the subarachnoid space."),
   ("The inner covering",("Pia mater","CNS surface"),"The thin pia follows the surface of the brain and spinal cord closely.","Pia is the innermost layer."))},
 {"id":"reel-concept-hormone-signals-v1","topic":"How hormone signals work","subject":"Endocrine System","source_name":"NIH/NCI SEER","source":"https://training.seer.cancer.gov/anatomy/endocrine/review.html",
  "cards":(
   ("Chemical messages",("Gland","Hormone","Target"),"Hormones are chemical signals that help regulate body functions.","A hormone carries a message."),
   ("Signals travel in blood",("Endocrine gland","Blood"),"Endocrine glands release hormones into the circulation without a duct.","Blood delivers endocrine signals."),
   ("Target cells recognise signals",("Hormone","Matching receptor"),"A target cell needs the right receptor to respond to a particular hormone.","The right receptor matters."),
   ("Negative feedback",("Change","Response","Balance"),"Many hormone systems respond to a change in a way that reduces the original disturbance.","Feedback helps maintain balance."),
   ("Together they regulate the body",("Pituitary","Thyroid","Adrenals"),"Different endocrine glands work as part of a connected regulatory system.","Glands share a common signalling role."))},
 {"id":"reel-concept-lymph-return-v1","topic":"The journey of lymph","subject":"Lymphatic System","source_name":"NIH/NCI SEER","source":"https://training.seer.cancer.gov/anatomy/lymphatic/review.html",
  "cards":(
   ("Collect excess tissue fluid",("Tissue fluid","Lymph vessel"),"Lymphatic vessels collect extra fluid in the spaces between cells.","Collected fluid is lymph."),
   ("Move fluid toward nodes",("Lymph vessel","Afferent vessel","Node"),"Lymph reaches a node through vessels that carry it inward.","Afferent means entering a node."),
   ("Filter within nodes",("Lymph enters","Node","Lymph leaves"),"Lymph flows through spaces inside a node before leaving by an efferent vessel.","Efferent means leaving a node."),
   ("Return toward the blood",("Lymph ducts","Blood"),"The right lymphatic duct drains the upper right region; the thoracic duct drains the rest.","Two main ducts return lymph."),
   ("Remember the wider roles",("Fluid balance","Fat uptake","Defence"),"Lymphatic functions also include fat absorption and help with defence against disease.","Not just a fluid drainage system."))},
 {"id":"reel-concept-muscle-wraps-v1","topic":"Skeletal muscle layers","subject":"Muscular System","source_name":"NIH/NCI SEER","source":"https://training.seer.cancer.gov/anatomy/muscular/review.html",
  "cards":(
   ("Start with one muscle fibre",("Muscle fibre","Endomysium"),"A thin layer named endomysium surrounds each individual muscle fibre.","Endomysium wraps one fibre."),
   ("Combine fibres into a bundle",("Fibres","Fascicle"),"A group of muscle fibres forms a bundle called a fascicle.","A fascicle contains many fibres."),
   ("Wrap the group",("Fascicle","Perimysium"),"Perimysium is the connective tissue around each fascicle.","Perimysium wraps the bundle."),
   ("Build the whole muscle",("Fascicles","Epimysium"),"The epimysium covers the full muscle assembled from bundles.","Epimysium wraps the whole muscle."),
   ("Connect muscle and bone",("Muscle","Tendon","Bone"),"A tendon attaches muscle to bone so muscle force can move the skeleton.","Remember the three wraps and tendon."))},
 {"id":"reel-concept-adrenal-hormones-v1","topic":"Adrenal gland hormones","subject":"Endocrine System","source_name":"NIH/NCI SEER","source":"https://training.seer.cancer.gov/anatomy/endocrine/glands/adrenal.html",
  "cards":(
   ("Find the adrenal glands",("Adrenal gland","Kidney"),"There is an adrenal gland near the upper part of each kidney.","Adrenal means near the kidney."),
   ("Two parts of each gland",("Outer cortex","Inner medulla"),"The external cortex and internal medulla make different types of hormones.","Cortex outside, medulla inside."),
   ("Aldosterone",("Aldosterone","Sodium and water"),"Aldosterone from the cortex helps the body retain sodium and water.","Aldosterone supports salt balance."),
   ("Cortisol",("Cortex","Cortisol"),"Cortisol is a major glucocorticoid made by the cortex and affects blood glucose.","Cortisol comes from the cortex."),
   ("Stress-related hormones",("Sympathetic signal","Medulla"),"The medulla releases epinephrine and norepinephrine when stimulated by sympathetic nerves.","Medulla supports the stress response."))},

)

# Two original, previously reviewed communication lessons have no morning
# pair and are not reserved for the independent 13/18 carousel pools.
REEL_LESSONS += tuple(l for l in LESSONS if l["id"] in {
    "concept-teachback-v1","concept-checkback-v1"})

tx,tw,wrap,rr,text_block=design.tx,design.tw,design.wrap,design.rr,design.text_block
NAVY,BLUE,DEEP,WHITE,MINT,GREEN,BORDER=design.NAVY,design.BLUE,design.DEEP,design.WHITE,design.MINT,design.GREEN,design.BORDER

from supplemental_lessons import EVENING_LESSONS
REEL_LESSONS=(*REEL_LESSONS,*EVENING_LESSONS)

def select_concept_reel(root,ledger,day):
    # Concepts also reserved by other formats must not be reused. Keep the
    # morning pair pool separate so an evening lesson cannot consume it.
    used={e.get("concept_id") for e in ledger.get("slots",{}).values()}
    available=[l for l in REEL_LESSONS if l["id"] not in used]
    if not available:raise RuntimeError("No unused evening concept lesson. Replenish reviewed lessons; no post.")
    # First reviewed available lesson, stable across the same ledger snapshot.
    if len(available)<=3:
        print(f"CONCEPT_REEL_RESERVE_LOW: {len(available)-1} reviewed unused lessons after this selection.",flush=True)
    return available[0]

def fit(d,x,y,text,sizes,width,height,fill,bold=False):
    for size in sizes:
        lines=wrap(d,text,size,width,bold)
        if len(lines)*size*1.22<=height and all(tw(d,l,size,bold)<=width for l in lines):
            return text_block(d,x,y,text,size,width,fill,bold,1.22)
    raise ValueError("Text exceeds concept Reel safe region: "+text)

def teaching_frame(base,lesson,page,phase=1.0,show_marker=True):
    im=base.copy();d=ImageDraw.Draw(im)
    # Brand header uses short section label to avoid long subject collisions.
    design.header(im,d,f"NURSING CONCEPT   •   {page+1}/5")
    title,nodes,explain,tip=lesson["cards"][page]
    fit(d,86,395,lesson["topic"],(46,43,40,36),908,118,NAVY,True)
    fit(d,86,525,title,(36,33,30),908,105,BLUE,True)
    rr(d,(86,650,994,920),24,WHITE,BORDER,2)
    count=len(nodes);width=245 if count==3 else 330;step=285 if count==3 else 405
    x0=(1080-(step*(count-1)+width))//2
    # Animated diagram: a gentle stage highlight advances as the learner reads.
    # Keep the words steady; ease a short visual focus indicator between nodes.
    # It dwells on each concept, then glides during the last 28% of its segment.
    active=min(count-1,int(phase*count))
    local=max(0,min(1,(phase*count-active-.72)/.28))
    eased=local*local*(3-2*local)
    marker=x0+step*(active+(eased if active<count-1 else 0))+width/2
    for index,node in enumerate(nodes):
        x=x0+step*index
        fill=DEEP if index==active else "#DCEEFF"
        ink=WHITE if index==active else NAVY
        rr(d,(x,710,x+width,860),22,fill)
        for size in (30,28,26,24):
            lines=wrap(d,node,size,width-24,True)
            if len(lines)*size*1.18<=122 and all(tw(d,l,size,True)<=width-24 for l in lines):break
        else:raise ValueError("Diagram label too long: "+node)
        y=785-(len(lines)-1)*size*1.18/2
        for line in lines:
            tx(d,(x+width//2,round(y)),line,size,ink,True,"mm")
            y+=size*1.18
        if index<count-1:
            left=x+width+6; right=x+step-6; middle=785
            d.line((left,middle,right,middle),fill=BLUE,width=4)
            d.polygon([(right,middle),(right-11,middle-8),(right-11,middle+8)],fill=BLUE)
    if show_marker: rr(d,(round(marker-38),878,round(marker+38),888),5,BLUE)
    fit(d,86,970,explain,(42,39,36,33),908,260,NAVY)
    rr(d,(86,1260,994,1455),25,DEEP)
    tx(d,(116,1284),"REMEMBER THIS",26,MINT,True)
    fit(d,116,1330,tip,(38,35,32,29),848,103,WHITE,True)
    design.footer(d)
    return im

def synth_focus_audio(path):
    # A new independently programmed gentle harmonic arrangement. No rhythm
    # countdown, transient clicks, broadband ambience, samples or existing tune.
    signal=array("f",[0.0])*(AUDIO_RATE*SECONDS)
    def tone(at,note,duration,volume):
        hz=440*2**((note-69)/12);start=round(at*AUDIO_RATE)
        for j in range(round(duration*AUDIO_RATE)):
            i=start+j
            if i>=len(signal):break
            t=j/AUDIO_RATE
            env=min(1,t/.085)*math.exp(-t*1.15)*min(1,(duration-t)/.28)
            body=math.sin(2*math.pi*hz*t)+.13*math.sin(4*math.pi*hz*t)+.035*math.sin(6*math.pi*hz*t)
            signal[i]+=volume*body*env
    chords=((48,55,62,64),(45,52,57,60),(41,48,57,60),(43,50,60,62),(48,55,59,64),
            (45,52,57,64),(41,48,55,60),(43,50,57,62),(48,55,60,64),
            (46,53,60,62),(43,50,55,58),(45,52,59,64),(48,55,60,67))
    for idx,notes in enumerate(chords):
        at=idx*4
        for off,note,amp in zip((.0,.47,1.3,2.05),notes,(.105,.080,.062,.05)):
            tone(at+off,note,2.45,amp)
        tone(at+2.65,notes[1],1.28,.035)
    for i in range(len(signal)):signal[i]*=min(1,i/(AUDIO_RATE*.25),(len(signal)-i)/(AUDIO_RATE*.6))
    peak=max(abs(x) for x in signal)
    scale=min(1,.48/peak) if peak else 1
    with wave.open(str(path),"wb") as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(AUDIO_RATE)
        wav.writeframes(array("h",(round(s*scale*32767) for s in signal)).tobytes())

def preflight_concept(lesson):
    base=design.background()
    for page in range(5):
        teaching_frame(base,lesson,page,0.0)
    # Bound the actual caption before rendering the approved video.
    if len(concept_caption(lesson))>2200:
        raise ValueError("Concept Reel caption exceeds approved limit.")


def concept_caption(lesson):
    from nursing_copy import with_teaching_points
    lead=f"Nursing concept revision | {lesson['topic']}"
    tail=(f"Educational source: {lesson['source_name']}\n{lesson['source']}\n\n"
          f"Comment one key point about {lesson['topic']} you will remember. Save this for your next revision; follow {nursing.handle()} for free daily nursing practice. Free practice: {nursing.URL} (link in bio).\n"
          +"#NORCET #NursingConcepts #StaffNurse " + nursing.HASHTAG+"\n")
    return with_teaching_points(lead,lesson,tail)


def render_concept_reel(output,root=ROOT,ledger=None,day=None,lesson=None,draft=None):
    ledger=fresh_state() if ledger is None else ledger
    day=dt.date.today() if day is None else day
    selected=select_concept_reel(root,ledger,day)
    if lesson is not None and lesson!=selected:raise RuntimeError("Concept selection changed or unavailable.")
    lesson=selected
    if draft is not None:
        from gemini_concept import bound_to_source
        if not bound_to_source(selected,draft,"concept_reel"):
            raise RuntimeError("Concept Reel draft source binding failed.")
        lesson=draft
    if len(lesson["cards"])!=5 or not lesson["source"].startswith("https://"):
        raise RuntimeError("Concept evidence or card count invalid.")
    out=Path(output);out.mkdir(parents=True,exist_ok=True);base=design.background()
    teaching_frame(base,lesson,0,0.0).save(out/"cover.jpg",quality=93,subsampling=0)
    wav=out/"sound.wav";synth_focus_audio(wav)
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
             "-r",str(MOTION_FPS),"-i","pipe:0","-i",str(wav),"-c:v","libx264","-preset","fast","-crf","21","-vf",f"fps={FPS}","-pix_fmt","yuv420p",
             "-flags","+cgop","-g","60","-maxrate","8M","-bufsize","16M","-c:a","aac","-ar",str(AUDIO_RATE),"-b:a","128k",
             "-movflags","+faststart","-use_editlist","0","-t",str(SECONDS),str(out/"reel.mp4")]
    proc=subprocess.Popen(command,stdin=subprocess.PIPE)
    try:
        steps=MOTION_FPS*TEACH_SECONDS
        for page in range(5):
            count=len(lesson["cards"][page][1])
            width=245 if count==3 else 330;step=285 if count==3 else 405
            x0=(W-(step*(count-1)+width))//2
            stills=[teaching_frame(base,lesson,page,(active+.1)/count,show_marker=False)
                    for active in range(count)]
            for i in range(steps):
                phase=i/steps;active=min(count-1,int(phase*count))
                local=max(0,min(1,(phase*count-active-.72)/.28))
                eased=local*local*(3-2*local)
                marker=x0+step*(active+(eased if active<count-1 else 0))+width/2
                frame=stills[active].copy()
                rr(ImageDraw.Draw(frame),(round(marker-38),878,round(marker+38),888),5,BLUE)
                proc.stdin.write(frame.tobytes())
        from daily_reel_preview import daily_promo
        raw=daily_promo(base,day,f"Comment one key point about {lesson['topic']}.").tobytes()
        for _ in range(MOTION_FPS*5):proc.stdin.write(raw)
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError("FFmpeg failed.")
    except BaseException:
        if proc.poll() is None:proc.kill();proc.wait()
        raise
    wav.unlink()
    evidence={"concept_id":lesson["id"],"topic":lesson["topic"],"subject":lesson["subject"],
        "source":lesson["source"],"source_name":lesson["source_name"],"duration_seconds":SECONDS,
        "audio":AUDIO_DESCRIPTION,"content_mode":"concept_reel","teaching_cards":5,"teaching_seconds_each":TEACH_SECONDS}
    if draft is not None:
        # Evidence binds the rendered wording to the reviewed draft, not just its ID.
        evidence["draft_cards"]=lesson["cards"]
    caption=concept_caption(lesson)
    (out/"caption.txt").write_text(caption,encoding="utf-8")
    (out/"evidence.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return evidence

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--output",default="concept-reel-preview");p.add_argument("--ledger",type=Path)
    p.add_argument("--date",type=dt.date.fromisoformat,default=dt.date.today())
    args=p.parse_args();ledger=json.loads(args.ledger.read_text()) if args.ledger else fresh_state()
    print(json.dumps(render_concept_reel(args.output,args.root,ledger,args.date),ensure_ascii=False))
if __name__=="__main__":main()
