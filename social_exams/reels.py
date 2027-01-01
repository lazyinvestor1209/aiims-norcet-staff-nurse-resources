"""Original SSC teaching and timed quiz Reels. Same Exams identity, safe 9:16 layout.
The existing project uses deterministic, original procedural sounds for reels;
no recordings, borrowed hooks or external music assets are used.
"""
from dataclasses import dataclass
from pathlib import Path
from array import array
import hashlib
import json
import math
import subprocess
import tempfile
import wave
from PIL import Image, ImageDraw
import approved_template as t
from render import (NAVY, IVORY, AMBER, AMBER_DARK, MINT, GREEN, WHITE, LINE, MUTED,
                    fit, calculation_panel, published_ssc_counts, revealed_answer_notes, does_not_disclose)
from carousel_lessons import LESSONS,hindi_fit,translated_question,hindi_answer,answer_detail,source_reference
from branding import NAME, DOMAIN, current_handle, paste_logo, wordmark, wordmark_width, WORDMARK_NAVY
from priority import eligible
from quality import accepted
from bank import quiz_pair_distinct

W,H=1080,1920
FPS=30
MCQ_SECONDS=53
CONCEPT_SECONDS=56
QUESTION_SECONDS=15
ANSWER_SECONDS=15
CHALLENGE_SECONDS=15
PROMO_SECONDS=8
RATE=44100
# Every topic is a historically supported category in priority.py. These
# original beginner-friendly rules are not claimed to be official PYQs.
RULES={
 "Indian polity":("Learn which part of the Constitution deals with each subject.","Connect each phrase with its constitutional purpose. Do not guess from the part number."),
 "Indian history":("Connect an event with its date, place or important person.","Build a short timeline. Ask what happened, when and where."),
 "Indian geography":("Connect a physical feature to its location and character.","Picture a map. Use rivers, ranges and neighbouring regions as landmarks."),
 "General science":("Understand the fact and the simple principle behind it.","Link each term to what it does or measures, rather than just memorising the name."),
 "Percentage":("A percentage is a fraction out of 100. If you score 30 out of every 100 marks, that is 30%.","Multiply the value by the percentage, then divide by 100. For 10%, simply divide by 10."),
 "Profit and loss":("Profit is the extra money received above the cost price.","Profit = selling price − cost price. Profit % = profit ÷ cost price × 100."),
 "Ratio and proportion":("A ratio compares shares. Each share has the same unit size.","Add the ratio parts. Divide the total by that sum, then multiply by the required share."),
 "Time and work":("Work rate tells you how much of a job is done in one day.","For workers with equal rates, combine their rates. Two equal workers take half the time."),
 "Averages":("The average is what each value would be if the total were shared equally.","Average = total of values ÷ number of values."),
 "Number series":("A number series follows a rule. Find the rule before guessing the next term.","Look at the gap between nearby numbers. If the gap stays the same, add it to the last term."),
 "Number analogy":("An analogy asks you to apply the same relationship to a new pair.","Find the multiplier, difference or other rule in the first pair. Apply exactly that rule to the second."),
 "Coding and decoding":("A letter code changes each letter using a repeated rule.","Compare the original and coded letters. Apply the same shift, wrapping after Z when required."),
 "Blood relations":("Describe the relationship from one person to the other.","Trace each relationship in the correct direction. Draw a tiny family tree if needed."),
 "Vocabulary":("A synonym has a similar meaning. An antonym has an opposite meaning.","Read the wording carefully. Match the intended meaning rather than a similar sound."),
 "Grammar and error spotting":("Read the full sentence and identify what the blank or error requires.","Check the tense, subject, verb, article or preposition before choosing an option."),
 "One-word substitution":("A single word can express the meaning of a longer phrase.","Match every part of the definition, not just one familiar word."),
}

@dataclass
class Plan:
    kind:str
    frames:list
    durations:list
    @property
    def seconds(self):return sum(self.durations)

def base(q=None, section=""):
    im=Image.new("RGB",(W,H),IVORY);d=ImageDraw.Draw(im)
    # Reserve top/bottom and right-side viewer UI safety areas; important content
    # stays between y=155 and 1570, x=64 and 940.
    d.rectangle((0,0,W,257),fill=NAVY)
    d.rectangle((0,257,W,267),fill=AMBER)
    paste_logo(im,66,150,67)
    wordmark(d,149,153,39,plaque=True)
    t.tx(d,(149,211),"E X A M S",17,AMBER,True)
    t.tx(d,(944,159),"SSC CGL · CHSL · MTS",25,WHITE,True,"rt")
    t.tx(d,(944,208),"Government exam practice",19,"#DAE5E6",False,"rt")
    if q:
        if not eligible(q):raise ValueError("Unsupported historical topic.")
        t.rr(d,(64,302,458,352),14,AMBER)
        t.tx(d,(80,315),"SSC SYLLABUS TOPIC" if accepted(q) else "CGL PAST-EXAM TOPIC",23,NAVY,True)
        t.tx(d,(944,318),("SPACED REVISION" if q.revision_of else "ORIGINAL PRACTICE"),22,MUTED,True,"rt")
        fit(d,64,374,q.topic.upper(),870,84,(30,27,24),NAVY,True,1.15)
        t.tx(d,(944,435),q.difficulty,23,GREEN,True,"rt")
    if section:t.tx(d,(64,456),section,25,AMBER_DARK,True)
    d.rectangle((0,1660,W,H),fill=NAVY)
    t.icon(d,66,1690,"instagram",33,WHITE,3)
    t.tx(d,(112,1687),current_handle(),29,WHITE,True)
    return im,d

def question_frame(q,remaining=None,challenge=False):
    im,d=base(q,"YOUR TURN — COMMENT A/B/C/D" if challenge else "QUICK MCQ")
    translation=translated_question(q)
    if translation:
        fit(d,64,520,q.stem,872,138,(47,43,40,37,34),NAVY,True,1.18)
        hindi_fit(d,64,676,translation[0],872,100,(35,32,30,28),NAVY)
    else:fit(d,64,520,q.stem,872,248,(56,51,46,41,37),NAVY,True,1.18)
    for i,opt in enumerate(q.options):
        y=796+i*120
        t.rr(d,(64,y,944,y+102),18,WHITE,LINE,2)
        t.rr(d,(85,y+22,150,y+80),12,"#ECEDE7")
        t.tx(d,(117,y+51),"ABCD"[i],32,NAVY,True,"mm")
        if translation and translation[1]:
            fit(d,172,y+12,opt,748,40,(33,30,28),NAVY,True,1.12)
            hindi_fit(d,172,y+56,translation[1][i],748,40,(29,27,25),MUTED)
        else:fit(d,172,y+23,opt,748,75,(37,34,31,28),NAVY,True,1.12)
    seconds=CHALLENGE_SECONDS if challenge else QUESTION_SECONDS
    if remaining is None or not 1<=remaining<=seconds:raise ValueError("Invalid countdown.")
    t.rr(d,(64,1320,944,1502),22,NAVY)
    t.tx(d,(96,1354),"TIME LEFT",25,WHITE,True)
    t.tx(d,(96,1391),f"00:{remaining:02d}",53,AMBER,True)
    if challenge:
        fit(d,340,1354,"Comment A, B, C or D!",568,51,(32,30,27),WHITE,True,1.15)
    t.rr(d,(340,1412,908,1433),10,"#4B5F6B")
    t.rr(d,(340,1412,340+max(15,round(568*remaining/seconds)),1433),10,AMBER)
    return im

def answer_frame(q,unanswered=None):
    im,d=base(q,"ANSWER REVEAL")
    t.rr(d,(64,521,944,744),23,MINT)
    t.tx(d,(93,549),f"CORRECT ANSWER  {q.answer}",29,GREEN,True)
    fit(d,93,608,q.correct,816,117,(57,51,46,40,34),NAVY,True,1.16)
    t.tx(d,(64,795),"STEP-BY-STEP CALCULATION" if q.calculation else "IN SIMPLE ENGLISH",27,AMBER_DARK,True)
    hindi=hindi_answer(q)
    show_hindi=bool(hindi and does_not_disclose(hindi,unanswered))
    if q.calculation:
        calculation_panel(d,q,64,848,872,355 if show_hindi else 452,(43,40,37,34,32,30),NAVY)
    else:
        detail=answer_detail(q)
        if not does_not_disclose(detail,unanswered):detail=q.explanation
        fit(d,64,848,detail,872,335 if show_hindi else 452,(44,40,37,34,32),NAVY,False,1.26)
    if show_hindi:
        hindi_fit(d,64,1218 if q.calculation else 1198,hindi,872,85 if q.calculation else 105,(36,34,32,30,28),GREEN,True)
    t.rr(d,(64,1330,944,1540),22,NAVY)
    t.tx(d,(93,1357),"QUICK REVISION",26,AMBER,True)
    fit(d,93,1410,q.tip,821,114,(36,33,30,28),WHITE,True,1.22)
    return im

def concept_frame(q,section,headline,copy,extra=None,worked=False,hindi_text=None):
    im,d=base(q,section)
    fit(d,64,518,headline,880,220,(57,52,46,40,36),NAVY,True,1.18)
    t.rr(d,(64,775,944,1314),25,WHITE,LINE,2)
    if worked and q.calculation:
        calculation_panel(d,q,92,823,822,440,(44,40,37,34,32,30),NAVY)
    elif hindi_text:
        fit(d,92,811,copy,822,220,(44,40,36,33,30),NAVY,False,1.22)
        hindi_fit(d,92,1055,hindi_text,822,228,(38,35,32,30),GREEN)
    else:
        fit(d,92,823,copy,822,440,(48,44,40,36,33,30),NAVY,False,1.26)
    if extra:
        t.rr(d,(64,1350,944,1546),21,MINT)
        fit(d,90,1390,extra,828,139,(38,34,31,28),GREEN,True,1.23)
    return im

def promo_frame(prompt="Comment Q2: A, B, C or D!",save_tip=False):
    im,d=base()
    t.rr(d,(64,302,944,653),22,WHITE,LINE,2)
    paste_logo(im,448,326,112)
    width=wordmark_width(d,78); wordmark(d,(1008-width)/2,461,78)
    t.tx(d,(504,564),"FREE SSC EXAM PREPARATION",30,NAVY,True,"mt")
    t.rr(d,(64,677,944,783),22,WORDMARK_NAVY)
    t.tx(d,(504,706),DOMAIN,45,WHITE,True,"mt")
    t.tx(d,(504,814),current_handle(),35,NAVY,True,"mt")
    counts=published_ssc_counts()
    t.rr(d,(64,883,944,1005),20,MINT)
    count_label=f"{counts[0]:,} SSC questions  ·  {counts[1]} full mocks" if counts else "Free MCQs & full mock tests"
    fit(d,92,918,count_label,820,63,(40,36,33),GREEN,True,1.18)
    for i,(ico,label) in enumerate([("book","Free full mock tests"),("calendar","Daily study streak · weekly activity"),("chart","Accuracy · performance · mock history")]):
        y=1025+i*82
        t.rr(d,(64,y,944,y+69),16,WHITE,LINE,2)
        t.icon(d,85,y+16,ico,34,WORDMARK_NAVY,3)
        fit(d,140,y+15,label,770,42,(33,30,27),NAVY,True,1.15)
    t.rr(d,(64,1293,944,1548),22,NAVY)
    fit(d,93,1320,prompt,822,65,(34,31,29),WHITE,True,1.16)
    fit(d,93,1399,"Save this for your next revision.",822,62,(34,31,29),AMBER,True,1.16)
    fit(d,93,1467,"Follow for free daily practice.",822,60,(34,31,29),WHITE,True,1.16)
    return im

def timed_plan(qs):
    if len(qs)!=2 or not quiz_pair_distinct(qs[0],qs[1]):
        raise ValueError("Expected two distinct reviewed MCQs from different topics in the same subject.")
    frames=[question_frame(qs[0],n) for n in range(QUESTION_SECONDS,0,-1)]
    frames.append(answer_frame(qs[0],qs[1]))
    frames.extend(question_frame(qs[1],n,challenge=True) for n in range(CHALLENGE_SECONDS,0,-1))
    frames.append(promo_frame(save_tip=True))
    return Plan("mcq_reel",frames,[1]*QUESTION_SECONDS+[ANSWER_SECONDS]+[1]*CHALLENGE_SECONDS+[PROMO_SECONDS])

def concept_plan(qs):
    if len(qs)!=1:raise ValueError("Expected one reviewed concept example.")
    q=qs[0];intro,rule=RULES[q.topic];lesson=LESSONS[q.topic]
    upgraded=accepted(q) and bool(q.evidence)
    if upgraded:
        # Teach the actual tested relationship, not generic study advice.
        intro=q.tip
        rule=q.explanation
    frames=[concept_frame(q,"TODAY’S CONCEPT",q.topic,intro,hindi_text=(q.hindi_explanation or None) if upgraded else lesson.hindi_short or None),
            concept_frame(q,"EASY METHOD","The rule to remember",rule,hindi_text=None if upgraded else lesson.hindi or None),
            concept_frame(q,"WORKED EXAMPLE",q.stem,q.explanation,f"Answer: {q.correct}",worked=True),
            concept_frame(q,"QUICK REVISION" if upgraded else "COMMON MISTAKE","Before the exam",q.tip if upgraded else lesson.mistake,hindi_text=(q.hindi_explanation or None) if upgraded else lesson.hindi_short or None),
            promo_frame("Comment one rule about "+q.topic.lower()+".")]
    return Plan("concept_reel",frames,[11,12,17,12,4])

def synth_audio(path,seconds,timed):
    # New original soft mallet accompaniment, no external samples or melodies.
    # Discrete dry ticks run only during the approved question countdown.
    samples=array("f",[0.0])*(RATE*seconds)
    def add(at,duration,hz,volume,decay,harmonic=0.0):
        start=round(at*RATE)
        for j in range(min(round(duration*RATE),len(samples)-start)):
            z=j/RATE
            env=min(1,z/.009)*min(1,(duration-z)/.02)*math.exp(-z*decay)
            samples[start+j]+=volume*env*(math.sin(2*math.pi*hz*z)+harmonic*math.sin(4*math.pi*hz*z))
    chords=((48,55,62),(45,52,60),(50,57,65),(43,50,59))
    for i,at in enumerate(range(0,seconds,3)):
        for k,midi in enumerate(chords[i%len(chords)]):
            add(at+k*.47,1.5,440*2**((midi-69)/12),.055,2.4,.12)
    if timed:
        for start,length in ((0,QUESTION_SECONDS),(QUESTION_SECONDS+ANSWER_SECONDS,CHALLENGE_SECONDS)):
            for second in range(start,start+length): add(second+.03,.075,1120,.17,48,.15)
            for second in range(start+length-3,start+length):add(second+.53,.07,1120,.13,52,.12)
        # Only Q1 gets a reveal chime. Q2 remains an unanswered challenge.
        add(QUESTION_SECONDS,.45,784,.115,9,.18)
    peak=max(abs(s) for s in samples);scale=min(1,.72/max(peak,.001))
    pcm=array("h",(round(v*scale*32767*min(1,(len(samples)-i)/(RATE*.30))) for i,v in enumerate(samples)))
    with wave.open(str(path),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(RATE);out.writeframes(pcm.tobytes())

def encode(plan,folder):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    wanted=MCQ_SECONDS if plan.kind=="mcq_reel" else CONCEPT_SECONDS
    if plan.seconds!=wanted or len(plan.frames)!=len(plan.durations) or any(im.size!=(W,H) for im in plan.frames):
        raise RuntimeError("Reel timeline or resolution invalid.")
    plan.frames[0].save(folder/"cover.jpg",quality=93,subsampling=0)
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td); lines=[]
        for i,(frame,duration) in enumerate(zip(plan.frames,plan.durations)):
            name=f"{i:02}.png";frame.save(tmp/name)
            lines.extend([f"file '{name}'",f"duration {duration}"])
        lines.append(f"file '{len(plan.frames)-1:02}.png'")
        (tmp/"frames.txt").write_text("\n".join(lines)+"\n")
        synth_audio(tmp/"audio.wav",wanted,plan.kind=="mcq_reel")
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","1","-i",str(tmp/"frames.txt"),
             "-i",str(tmp/"audio.wav"),"-vf",f"fps={FPS}","-c:v","libx264","-preset","veryfast","-crf","23",
             "-pix_fmt","yuv420p","-flags","+cgop","-g","60","-maxrate","8M","-bufsize","16M",
             "-c:a","aac","-ar",str(RATE),"-b:a","128k","-movflags","+faststart","-t",str(wanted),
             "-threads","2",str(folder/"reel.mp4")]
        try:subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=240)
        except (subprocess.SubprocessError,OSError):raise RuntimeError("Reel encoding failed.") from None
    return verify_video(folder,wanted)

def verify_video(folder,wanted):
    folder=Path(folder); path=folder/"reel.mp4";cover=folder/"cover.jpg"
    if not path.is_file() or not cover.is_file() or path.stat().st_size>95_000_000:
        raise RuntimeError("Reel files invalid.")
    try:
        info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],timeout=20))
        video=[s for s in info["streams"] if s["codec_type"]=="video"]
        audio=[s for s in info["streams"] if s["codec_type"]=="audio"]
        if len(video)!=1 or len(audio)!=1 or (video[0]["width"],video[0]["height"])!=(W,H) or video[0]["codec_name"]!="h264" or audio[0]["codec_name"]!="aac" or video[0]["r_frame_rate"]!="30/1" or abs(float(info["format"]["duration"])-wanted)>.15:raise ValueError()
        with Image.open(cover) as im:
            if im.size!=(W,H) or im.format!="JPEG":raise ValueError()
            im.verify()
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError):raise RuntimeError("Reel codec, timeline or cover verification failed.") from None
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (path,cover)}

def reel_caption(qs,kind):
    what=(f"Learn the concept, rule, worked example and memory trick. Comment one {qs[0].topic.lower()} rule you will remember." if kind=="concept_reel" else f"You have {QUESTION_SECONDS} seconds to solve the first question. Read the explanation, then use {CHALLENGE_SECONDS} seconds for your turn: comment A, B, C or D for the second question. Save this for your next revision.")
    provenance="Spaced revision" if any(q.revision_of for q in qs) else "Original practice"
    lesson=LESSONS[qs[0].topic];bonus=qs[1] if kind=="mcq_reel" and len(qs)>1 else None
    notes=revealed_answer_notes(qs[:1],bonus)
    additional=(qs[0].tip+("\nआसान हिंदी: "+qs[0].hindi_explanation if qs[0].hindi_explanation else "")) if accepted(qs[0]) else lesson.mistake+("\nआसान हिंदी: "+lesson.hindi if lesson.hindi else "")
    if does_not_disclose(additional,bonus):notes+="\n\n"+additional
    citation=source_reference(qs[0]);citation=citation if does_not_disclose(citation,bonus) else "Topic reference: official SSC syllabus."
    return f"SSC CGL-style {qs[0].topic} | {provenance} on an SSC syllabus topic\n\n{what}\n\n{notes}\n\n{citation}\n\nFollow {current_handle()} for daily practice. Visit {DOMAIN} for the {NAME} study workspace. Try free SSC chapter practice and mock tests.\n\n#SSC #SSCCGL #SSCCHSL #JustMockAI #ExamPreparation"
