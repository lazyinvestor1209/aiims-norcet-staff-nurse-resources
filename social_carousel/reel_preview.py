"""Preview-only JustMockAI Nursing vertical quiz reel. No network, credentials, or publishing."""
import argparse, datetime as dt, hashlib, json, math, os, re, subprocess, unicodedata, wave
from array import array
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import approved_template as theme
import nursing_brand as nursing

ROOT=Path(__file__).resolve().parents[1]
SOURCE="Chapters/Infection-Control-and-Microbiology/MCQs/18S-Essential-Fungal-Infection-Basics-Easy-20-MCQs.md"
SOURCE_BLOB="415c91b9b60df53c9651361271da2b22e584b469"
SOURCE_LOCATOR="Q011"
STEM="Which recent medication exposure can make candidiasis more likely by disturbing the body's normal microbial balance?"
OPTIONS=("An appropriately used moisturiser","A prescribed saline nasal spray","Normal oral rehydration solution","A course of antibacterial antibiotics")
LETTER="D"
EXPLANATION="Antibiotics can disturb the body's normal bacterial balance, allowing Candida yeast to grow excessively. Do not stop prescribed antibiotics without clinical advice."
REFERENCE="https://www.cdc.gov/candidiasis/risk-factors/"
W,H,FPS,SECONDS=1080,1920,30,24
QUESTION_SECONDS=12
AUDIO_RATE=48000
NAVY="#162B42"; BLUE="#245EA7"; DEEP="#164F80"; BG="#E7F5FF"; WHITE="#FFFFFF"; MUTED="#465C73"; BORDER="#C8DEED"; GREEN="#127B61"; MINT="#B9F4DF"
def norm(s): return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",s).casefold()))
def fingerprint(s): return hashlib.sha256(norm(s).encode()).hexdigest()
def git_blob(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def validate_source(root,ledger=None):
    raw=(Path(root)/SOURCE).read_bytes()
    if git_blob(raw)!=SOURCE_BLOB: raise RuntimeError("Pinned clinical source changed; require independent review.")
    text=raw.decode("utf-8")
    match=re.search(r"^### Q011\. (.+?)\n(.*?)(?=^### Q012\.)",text,re.M|re.S)
    if not match or match.group(1)!=STEM or "**Difficulty:** Easy" not in match.group(2) or REFERENCE not in match.group(2):
        raise RuntimeError("Pinned question metadata mismatch.")
    before=match.group(2).split("<details",1)[0]
    options=tuple(m[1] for m in re.findall(r"^- \*\*([ABCD])\.\*\* (.+)$",before,re.M))
    if options!=OPTIONS or "**Correct: D. A course of antibacterial antibiotics**" not in match.group(2):
        raise RuntimeError("Pinned key/option mismatch.")
    qid=fingerprint(SOURCE+" "+STEM); key=fingerprint(STEM)
    if ledger is not None:
        if qid in ledger.get("used_ids",[]) or key in ledger.get("used_stems",[]) or norm(STEM) in ledger.get("used_stem_texts",[]):
            raise RuntimeError("Question already reserved or published.")
    return {"id":qid,"stem":STEM,"stem_hash":key,"source":SOURCE,"path":SOURCE,"source_blob":SOURCE_BLOB,
            "source_locator":SOURCE_LOCATOR,"options":list(OPTIONS),"letter":LETTER,"correct_answer":OPTIONS[3],
            "explanation":EXPLANATION,"difficulty":"Easy","reference":REFERENCE,"references":[REFERENCE],
            "exam":"NORCET-style practice","label":"Original exam-pattern practice, not a PYQ",
            "subject":"Infection Control and Microbiology","duration_seconds":SECONDS,"question_seconds":QUESTION_SECONDS,"answer_reveal_seconds":QUESTION_SECONDS,"answer_seconds":7,"audio":"Original programmed soft tonal mallet/piano harmony, crisp accelerating ticks, short bright reveal/outro; no sampled music, noise or rain"}

def tx(d,xy,s,size,color=NAVY,bold=False,anchor="lt"):
    d.text(xy,s,font=theme.F(size,bold),fill=color,anchor=anchor)
def tw(d,s,size,bold=False): return d.textlength(s,font=theme.F(size,bold))
def wrap(d,s,size,width,bold=False):
    lines=[]; line=""
    for word in s.split():
        test=(line+" "+word).strip()
        if line and tw(d,test,size,bold)>width: lines.append(line);line=word
        else: line=test
    if line: lines.append(line)
    return lines
def text_block(d,x,y,s,size,width,color=NAVY,bold=False,gap=1.18,max_y=None):
    lines=wrap(d,s,size,width,bold)
    if any(tw(d,line,size,bold)>width for line in lines): raise RuntimeError("Text too wide.")
    for i,l in enumerate(lines): tx(d,(x,y+round(i*size*gap)),l,size,color,bold)
    end=y+round(len(lines)*size*gap)
    if max_y is not None and end>max_y: raise RuntimeError("Text exceeds safe region.")
    return end
def rr(d,b,r,fill,outline=None,width=1): d.rounded_rectangle(b,radius=r,fill=fill,outline=outline,width=width)

def background():
    im=Image.new("RGB",(W,H));d=ImageDraw.Draw(im)
    for y in range(H):
        u=y/(H-1); d.line((0,y,W,y),fill=(round(247-30*u),round(252-14*u),255))
    return im

def header(im,d,tag):
    d.rectangle((0,0,W,12),fill=BLUE)
    theme.nursing_paste_logo(im,86,160,86)
    theme.nursing_wordmark(d,190,166,52,max_x=550)
    tx(d,(192,227),"N U R S I N G",21,MUTED,True)
    # Shared compact audience label across original educational quiz, answer,
    # concept, promotion and cover frames; never an official-question claim.
    label="NORCET • Staff Nurse"
    label_size=25
    label_width=round(tw(d,label,label_size,True))+38
    left=994-label_width
    if left<550:raise RuntimeError("Exam audience label exceeds header safe region.")
    rr(d,(left,190,994,238),19,"#DCEEFF",BORDER,2)
    tx(d,((left+994)//2,214),label,label_size,BLUE,True,"mm")
    rr(d,(86,285,994,348),25,"#DCEEFF")
    tx(d,(112,303),tag,27,BLUE,True)
def footer(d):
    d.line((86,1507,994,1507),fill=BORDER,width=3)
    tx(d,(86,1540),nursing.DOMAIN,33,BLUE,True)
    tx(d,(86,1592),nursing.handle(),28,MUTED,True)
def question_frame(base,remaining):
    im=base.copy();d=ImageDraw.Draw(im);header(im,d,"INFECTION CONTROL   •   EASY")
    tx(d,(86,386),"12 SECOND QUIZ",26,BLUE,True)
    text_block(d,86,440,STEM,49,908,NAVY,True,1.18,max_y=735)
    y=760
    for i,opt in enumerate(OPTIONS):
        rr(d,(86,y,994,y+117),22,WHITE,BORDER,3)
        rr(d,(108,y+27,175,y+94),18,BG)
        tx(d,(141,y+60),"ABCD"[i],36,BLUE,True,"mm")
        lines=wrap(d,opt,37,760,True)
        block_h=len(lines)*44
        if block_h>95: raise RuntimeError("Option exceeds safe row.")
        text_block(d,197,y+(117-block_h)//2,opt,37,760,NAVY,True,1.18)
        y+=135
    rr(d,(86,1330,994,1455),23,DEEP)
    tx(d,(111,1360),"Choose your answer",36,WHITE,True)
    rr(d,(820,1346,972,1439),28,MINT)
    tx(d,(896,1392),str(remaining),54,GREEN,True,"mm")
    footer(d);return im

def answer_frame(base):
    im=base.copy();d=ImageDraw.Draw(im);header(im,d,"ANSWER REVEAL   •   EASY")
    rr(d,(86,425,994,1429),32,DEEP)
    rr(d,(117,471,963,739),25,MINT)
    tx(d,(149,499),"CORRECT ANSWER  D",30,GREEN,True)
    text_block(d,149,566,OPTIONS[3],56,770,NAVY,True,1.15,max_y=725)
    tx(d,(123,796),"WHY?",31,"#B9F4DF",True)
    text_block(d,123,862,EXPLANATION,47,821,WHITE,False,1.27,max_y=1300)
    tx(d,(123,1339),"Source: CDC • Candidiasis risk factors",26,"#D1EDFF")
    footer(d);return im

def cta_frame(base,prompt="Comment A, B, C or D!"):
    im=base.copy();d=ImageDraw.Draw(im);header(im,d,"STUDY WITH JUSTMOCKAI")
    rr(d,(86,432,994,1046),32,DEEP)
    tx(d,(132,485),"Want more?",61,WHITE,True)
    text_block(d,132,598,"Free nursing MCQs and NORCET mock tests.",57,810,WHITE,True,1.22,max_y=895)
    tx(d,(132,953),"35,000+ unique practice & mock questions",32,"#D1EDFF",True)
    rr(d,(86,1103,994,1260),26,MINT)
    for size in (38,35,32,30,28):
        lines=wrap(d,prompt,size,810,True)
        if lines and all(tw(d,line,size,True)<=810 for line in lines) and len(lines)*size*1.18<=111:
            text_block(d,132,1125,prompt,size,810,GREEN,True,1.18,max_y=1245)
            break
    else:
        raise RuntimeError("Comment prompt cannot fit the safe promotion area.")
    tx(d,(540,1353),"Start for free • Link in bio",40,BLUE,True,"mm")
    footer(d);return im

def synth_audio(path):
    # Original programmed tonal mallet/piano texture with clean dry quiz ticks.
    # No sampled music, random noise, rain/hiss, reverb, or borrowed hook.
    signal=[0.0]*(AUDIO_RATE*SECONDS)
    def add(at,duration,volume,kind):
        start=round(at*AUDIO_RATE)
        for j in range(round(duration*AUDIO_RATE)):
            i=start+j
            if i>=len(signal): break
            t=j/AUDIO_RATE
            attack=min(1,t/.004)
            tail=min(1,(duration-t)/.012)
            if kind=="tick":
                tone=math.sin(2*math.pi*1040*t)+.25*math.sin(2*math.pi*1810*t)
                envelope=math.exp(-t*55)
            elif kind=="beat":
                tone=math.sin(2*math.pi*(105*t-145*t*t))
                envelope=math.exp(-t*18)
            else:
                tone=.72*math.sin(2*math.pi*820*t)+.24*math.sin(2*math.pi*1260*t)
                envelope=math.exp(-t*13)
            signal[i]+=volume*min(attack,tail)*envelope*tone

    def mallet(at,note,duration,volume):
        # Gentle sine/harmonic pluck with a softened attack and natural dry decay.
        # MIDI pitches specify our original arrangement, not an existing song.
        hz=440*2**((note-69)/12); start=round(at*AUDIO_RATE)
        for j in range(round(duration*AUDIO_RATE)):
            i=start+j
            if i>=len(signal): break
            t=j/AUDIO_RATE
            envelope=min(1,t/.025)*math.exp(-t*2.1)*min(1,(duration-t)/.15)
            tone=(math.sin(2*math.pi*hz*t)+.18*math.sin(4*math.pi*hz*t)
                  +.055*math.sin(6*math.pi*hz*t))
            signal[i]+=volume*envelope*tone

    # New original chord texture: short, spaced warm notes in three registers.
    # Gentle tension before reveal, then more open harmony. No copied melody.
    harmony=[
        (0.0,(50,57,64,65)),(3.0,(46,53,57,62)),
        (6.0,(43,50,57,58)),(9.0,(45,52,59,62)),
        (12.0,(53,60,65,69)),(15.5,(48,55,62,64)),
        (19.0,(46,53,60,62)),(21.5,(48,55,60,64)),
    ]
    for at,notes in harmony:
        mallet(at+.08,notes[0],1.9,.074)
        mallet(at+.50,notes[1],1.45,.062)
        mallet(at+1.00,notes[2],1.32,.054)
        mallet(at+1.55,notes[3],1.32,.049)
        # A soft paired harmonic accent fills the gap between phrases.
        mallet(at+2.15,notes[1],.85,.035)
        mallet(at+2.15,notes[3],.85,.032)

    # 12 second countdown, accelerating during the last three seconds.
    for at in (0.06,1.06,2.06,3.06,4.06,5.06,6.06,7.06,8.06,9.06,
               9.56,10.06,10.56,11.06,11.39,11.72,11.92):
        add(at,.085,.23,"tick")
    for at in (.04,3.04,6.04,9.04,10.54,11.04):
        add(at,.16,.24,"beat")
    add(12.00,.28,.32,"bright")
    add(12.15,.22,.20,"bright")
    add(19.00,.16,.23,"beat")
    add(19.14,.27,.26,"bright")

    # Smooth tail and genuine headroom even where accents overlap.
    for i in range(len(signal)):
        signal[i]*=min(1,(len(signal)-i)/(AUDIO_RATE*.35))
    peak=max(abs(x) for x in signal)
    scale=min(1,.63/peak) if peak else 1
    out=array("h",(round(s*scale*32767) for s in signal))
    with wave.open(str(path),"wb") as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(AUDIO_RATE);wav.writeframes(out.tobytes())

def render_reel(output,root=ROOT,ledger=None):
    evidence=validate_source(root,ledger)
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    base=background(); frames=[question_frame(base,QUESTION_SECONDS-i) for i in range(QUESTION_SECONDS)]+[answer_frame(base),cta_frame(base)]
    # Static full-screen frames change every countdown second; fast, native, reproducible.
    frame_counts=[FPS]*QUESTION_SECONDS+[FPS*7,FPS*5]
    frames[0].save(out/"cover.jpg",quality=93,subsampling=0)
    audio=out/"sound.wav";synth_audio(audio)
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
             "-i","pipe:0","-i",str(audio),"-c:v","libx264","-preset","fast","-crf","21","-pix_fmt","yuv420p","-flags","+cgop","-g","60","-maxrate","8M","-bufsize","16M",
             "-c:a","aac","-ar",str(AUDIO_RATE),"-b:a","128k","-movflags","+faststart","-use_editlist","0","-t",str(SECONDS),str(out/"reel.mp4")]
    proc=subprocess.Popen(command,stdin=subprocess.PIPE)
    try:
        for frame,n in zip(frames,frame_counts):
            raw=frame.tobytes()
            for _ in range(n): proc.stdin.write(raw)
        proc.stdin.close()
        if proc.wait()!=0: raise RuntimeError("FFmpeg failed.")
    except BaseException:
        if proc.poll() is None: proc.kill(); proc.wait()
        raise
    audio.unlink()
    caption=("NORCET-style nursing MCQ • Easy | Infection Control\n\n"
             "Which medicine can raise candidiasis risk? The correct answer is D: antibacterial antibiotics. "
             +EXPLANATION+f"\n\nSave this reel and share with a study friend. Follow {nursing.handle()} for more. Free nursing practice: {nursing.URL} (link in bio).\n"
             "Source: CDC candidiasis risk factors. Original exam-pattern practice, not an official PYQ.\n"
             "#NORCET #StaffNurse #NursingOfficer " + nursing.HASHTAG)
    (out/"caption.txt").write_text(caption+"\n",encoding="utf-8")
    (out/"evidence.json").write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return evidence

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",default="reel-preview");p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--ledger",type=Path,default=None,help="Optional durable ledger snapshot used only for local duplicate check")
    args=p.parse_args();ledger=json.loads(args.ledger.read_text()) if args.ledger else None
    print(json.dumps(render_reel(args.output,args.root,ledger),ensure_ascii=False))
if __name__=="__main__": main()
