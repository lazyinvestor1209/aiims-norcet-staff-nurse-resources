"""Daily preview-only nursing quiz Reel renderer. No network, secrets or publishing."""
import argparse, datetime as dt, hashlib, json, math, re, subprocess, wave
from array import array
from pathlib import Path
import nursing_brand as nursing
from PIL import ImageDraw
from question_bank import load_bank, normalized_stem, fingerprint
from fact_bank import REL as FACTS, SOURCES as FACT_SOURCES
from verified_pyq import ROWS as VERIFIED_ROWS
from publisher import historical_stems, near_duplicate, fresh_state, stats_for
import reel_preview as design
from paired_topics import reserved_pair_ids, reserved_pair_hashes, reserved_pair_stems

ROOT=Path(__file__).resolve().parents[1]
W,H,FPS=1080,1920,30
QUESTION_SECONDS=15
ANSWER_SECONDS=15
SECOND_QUESTION_SECONDS=15
PROMO_SECONDS=8
SECONDS=QUESTION_SECONDS+ANSWER_SECONDS+SECOND_QUESTION_SECONDS+PROMO_SECONDS
SECOND_START=QUESTION_SECONDS+ANSWER_SECONDS
PROMO_START=SECOND_START+SECOND_QUESTION_SECONDS
WARM_CTA="Save this for your next revision; follow for free daily nursing practice"
AUDIO_RATE=48000
AUDIO_DESCRIPTION="Original programmed soft tonal mallet/piano harmony, two crisp accelerating countdowns, one bright answer reveal and gentle promotional outro; no sampled music, noise or rain"
PREVIEW_FIRST="fact:neuro-cns"
FIRST_DATE=dt.date(2026,12,29)
NAVY,BLUE,DEEP,BG,WHITE,MUTED,BORDER,GREEN,MINT=(design.NAVY,design.BLUE,design.DEEP,design.BG,design.WHITE,design.MUTED,design.BORDER,design.GREEN,design.MINT)
tx,tw,wrap,text_block,rr=(design.tx,design.tw,design.wrap,design.text_block,design.rr)

def question_frame(base,q,remaining,second=False):
    im=base.copy();d=ImageDraw.Draw(im);design.header(im,d,q.subject.upper()+"   •   "+q.difficulty.upper())
    tx(d,(86,386),"YOUR TURN • QUESTION 2 • 15 SEC" if second else "NORCET-STYLE PRACTICE • 15 SEC",26,BLUE,True)
    # Keep the approved layout, adapt type only if a new question is longer.
    chosen=None
    for size in (49,46,43,40,37):
        lines=wrap(d,q.stem,size,908,True)
        if len(lines)*size*1.18<=295 and all(tw(d,line,size,True)<=908 for line in lines):
            chosen=size;break
    if chosen is None: raise ValueError("Stem exceeds safe question region.")
    text_block(d,86,440,q.stem,chosen,908,NAVY,True,1.18,max_y=735)
    y=760
    for i,opt in enumerate(q.options):
        rr(d,(86,y,994,y+117),22,WHITE,BORDER,3);rr(d,(108,y+27,175,y+94),18,BG)
        tx(d,(141,y+60),"ABCD"[i],36,BLUE,True,"mm")
        size=next((z for z in (37,34,31,28) if len(wrap(d,opt,z,760,True))*z*1.18<=95
                   and all(tw(d,line,z,True)<=760 for line in wrap(d,opt,z,760,True))),None)
        if size is None: raise ValueError("Option exceeds safe row.")
        h=round(len(wrap(d,opt,size,760,True))*size*1.18)
        text_block(d,197,y+(117-h)//2,opt,size,760,NAVY,True,1.18)
        y+=135
    rr(d,(86,1330,994,1455),23,DEEP);tx(d,(111,1360),"Your turn — comment A / B / C / D" if second else "Comment A / B / C / D",28 if second else 36,WHITE,True)
    rr(d,(820,1346,972,1439),28,MINT);tx(d,(896,1392),str(remaining),54,GREEN,True,"mm")
    design.footer(d);return im

def answer_frame(base,q):
    im=base.copy();d=ImageDraw.Draw(im);design.header(im,d,"QUESTION 1 ANSWER   •   "+q.difficulty.upper())
    rr(d,(86,425,994,1429),32,DEEP);rr(d,(117,471,963,739),25,MINT)
    tx(d,(149,499),"1  CORRECT ANSWER  "+q.letter,30,GREEN,True)
    answer=q.options["ABCD".index(q.letter)]
    size=next((z for z in (56,50,44,38) if len(wrap(d,answer,z,770,True))*z*1.15<=159
               and all(tw(d,line,z,True)<=770 for line in wrap(d,answer,z,770,True))),None)
    if size is None: raise ValueError("Correct answer exceeds safe region.")
    text_block(d,149,566,answer,size,770,NAVY,True,1.15,max_y=725)
    tx(d,(123,796),"2  WHY THIS IS RIGHT",31,"#B9F4DF",True)
    size=next((z for z in (47,43,39,35,32) if len(wrap(d,q.explanation,z,821))*z*1.23<=310
               and all(tw(d,line,z)<=821 for line in wrap(d,q.explanation,z,821))),None)
    if size is None: raise ValueError("Explanation exceeds safe region.")
    text_block(d,123,850,q.explanation,size,821,WHITE,False,1.23,max_y=1160)
    rr(d,(111,1190,969,1332),21,"#245C89","#5489B2",2)
    tx(d,(132,1204),"3  REMEMBER THIS",26,"#B9F4DF",True)
    tip_size=next((z for z in (35,32,29,26) if len(wrap(d,q.tip,z,810,True))*z*1.17<=84
                   and all(tw(d,line,z,True)<=810 for line in wrap(d,q.tip,z,810,True))),None)
    if tip_size is None:raise ValueError("Memory cue exceeds safe region.")
    text_block(d,132,1245,q.tip,tip_size,810,WHITE,True,1.17,max_y=1330)
    ref_label="CDC guidance" if "cdc.gov" in q.evidence[0] else "NIH/NCI SEER educational guidance"
    tx(d,(123,1361),"Source: "+ref_label,26,"#D1EDFF")
    design.footer(d);return im

def candidates(root,ledger,base=None,allow_reserved_id=None,allow_medium=False):
    # The fact bank is the curated original, explicitly sourced reserve, not an
    # unchecked generator. A reused stem/ID, reserved PYQ or malformed row is ineligible.
    bank=load_bank(root)
    history=historical_stems(ledger,bank)
    history.update(normalized_stem(row["stem"]) for row in VERIFIED_ROWS)
    ids=set(ledger.get("used_ids",[])); hashes=set(ledger.get("used_stems",[]))
    if allow_reserved_id is None:
        from paired_topics import future_pair_ids
        ids.update(future_pair_ids(ledger))
    # Allow only the specifically requested same-day reservation; all published
    # IDs remain in used_ids and can never be made eligible by the override.
    for entry in ledger.get("slots",{}).values():
        if entry.get("paired_question_id") and entry["paired_question_id"] != allow_reserved_id:
            ids.add(entry["paired_question_id"])
            if entry.get("paired_stem_hash"): hashes.add(entry["paired_stem_hash"])
            if entry.get("paired_stem_text"): history.add(entry["paired_stem_text"])
    allowed=set(FACT_SOURCES.values())
    base=design.background() if base is None else base
    for q in bank:
        if not (q.path==FACTS.as_posix() and q.id.startswith("fact:")
                and q.difficulty in (("Easy","Medium") if allow_medium else ("Easy",)) and q.label=="NORCET-style practice"
                and q.exam=="NORCET-style practice" and q.evidence
                and all(ref in allowed for ref in q.evidence)
                and q.letter in "ABCD" and len(q.options)==4):
            continue
        stem=normalized_stem(q.stem)
        if q.id in ids or q.stem_hash in hashes or any(near_duplicate(stem,x) for x in history):
            continue
        try:
            question_frame(base,q,QUESTION_SECONDS); answer_frame(base,q)
        except (RuntimeError,ValueError,AssertionError):
            continue
        yield q

def select_daily_question(root,ledger,day,preferred_id=None):
    root=Path(root); day=day if isinstance(day,dt.date) else dt.date.fromisoformat(str(day))
    eligible=list(candidates(root,ledger))
    if not eligible:
        print("DAILY_REEL_RESERVE_LOW: 0 eligible reviewed Easy facts; no publication.",flush=True)
        raise RuntimeError("No unused reviewed Easy fact fits the Reel.")
    if preferred_id or day==FIRST_DATE:
        target=preferred_id or PREVIEW_FIRST
        match=next((q for q in eligible if q.id==target),None)
        if match:return match
        if preferred_id: raise RuntimeError("Requested preview fact is unavailable or already used.")
    # Rotate among subjects; only explicitly reviewed Easy questions are eligible.
    subjects=sorted({q.subject for q in eligible})
    start=day.toordinal()%len(subjects); rotation=subjects[start:]+subjects[:start]
    return min(eligible,key=lambda q:(rotation.index(q.subject),
        hashlib.sha256((day.isoformat()+"|"+q.id).encode()).hexdigest()))

def distinct_second(first,second):
    """Keep teaching objectives in different reviewed subjects and prevent cross-clues."""
    if (first.id==second.id or first.stem_hash==second.stem_hash
            or first.subject==second.subject
            or near_duplicate(normalized_stem(first.stem),normalized_stem(second.stem))):
        return False
    answer=normalized_stem(second.options["ABCD".index(second.letter)])
    revealed=normalized_stem(" ".join((first.id,first.subject,first.stem,*first.options,first.explanation,first.tip,*first.evidence)))
    return bool(answer) and (" "+answer+" ") not in (" "+revealed+" ")

def select_second_question(root,ledger,day,first,preferred_id=None):
    # A second prompt may NEVER consume another concept's reservation.
    eligible=[q for q in candidates(root,ledger,allow_medium=True) if distinct_second(first,q)]
    if preferred_id:
        match=next((q for q in eligible if q.id==preferred_id),None)
        if match:return match
        raise RuntimeError("Requested second question is unavailable or not distinct.")
    if not eligible:
        raise RuntimeError("DAILY_REEL_RESERVE_LOW: no distinct unreserved second reviewed fact.")
    prefer_medium=day.toordinal()%4==0
    return min(eligible,key=lambda q:(q.difficulty!=("Medium" if prefer_medium else "Easy"),
        hashlib.sha256((day.isoformat()+"|second|"+first.id+"|"+q.id).encode()).hexdigest()))

def public_second_evidence(q):
    # Unanswered options only. Fact IDs can encode the answer, so do not expose them.
    # No answer key, explanation or source link is
    # exposed in the Reel evidence for this question.
    return {"stem":q.stem,"stem_hash":q.stem_hash,"options":list(q.options),
            "subject":q.subject,"difficulty":q.difficulty}

def daily_promo(base,day,prompt=None):
    im=base.copy();d=ImageDraw.Draw(im);design.header(im,d,"YOUR FREE STUDY PARTNER")
    rr(d,(86,385,994,625),28,WHITE,BORDER,2)
    design.theme.nursing_paste_logo(im,117,410,106)
    design.theme.nursing_wordmark(d,245,428,64,max_x=958)
    tx(d,(249,510),"Make every day count.",40,NAVY,True)
    tx(d,(122,570),"Free nursing exam preparation",34,BLUE,True)
    rr(d,(86,650,994,898),27,DEEP)
    stats=stats_for(day)
    if stats and stats.get("question_metric")=="unique_scoreable":
        if stats.get("mock_metric")=="active_mock_sets" and isinstance(stats.get("mock_sets"),int):
            tx(d,(120,675),stats["questions"],66,WHITE,True)
            tx(d,(122,756),"Unique questions",29,"#D1EDFF",True)
            tx(d,(590,675),"100+" if stats["mock_sets"]>=100 else str(stats["mock_sets"]),66,WHITE,True)
            tx(d,(592,756),"FREE MOCK TESTS",29,"#D1EDFF",True)
            tx(d,(122,829),"Topic-wise + full mocks",32,"#D1EDFF",True)
        else:
            tx(d,(120,675),stats["questions"],66,WHITE,True)
            tx(d,(122,756),"Unique practice and mock questions",29,"#D1EDFF",True)
    else:
        tx(d,(120,700),"Free MCQs and mock tests",52,WHITE,True)
        tx(d,(122,792),"Chapter/topic + full-syllabus practice",31,"#D1EDFF",True)
    for i,label in enumerate(("Free full and chapter/topic mocks","Daily study streaks","Accuracy and performance","Daily and weekly study history")):
        y=920+i*73
        rr(d,(86,y,994,y+63),17,WHITE,BORDER,2)
        rr(d,(108,y+10,151,y+53),12,MINT)
        design.theme.icon(d,116,y+20,"check",26,GREEN,4)
        tx(d,(176,y+15),label,32,NAVY,True)
    rr(d,(86,1230,994,1455),25,MINT)
    tx(d,(121,1250),"Start practising for FREE",43,GREEN,True)
    size=next(z for z in (36,34,32,30,28) if len(wrap(d,WARM_CTA,z,810,True))*z*1.18<=115)
    text_block(d,121,1310,WARM_CTA,size,810,GREEN,True,1.18,max_y=1425)
    tail=prompt or "Link in bio"
    tail_size=next((z for z in (26,24) if tw(d,tail,z,True)<=810),None)
    if tail_size is None:tail,tail_size="Comment one key point below.",24
    tx(d,(121,1423),tail,tail_size,GREEN,True)
    design.footer(d);return im

def daily_caption(q,second):
    from nursing_copy import answered_question
    return (f"NORCET-style nursing MCQ • {q.difficulty} | {q.subject}\n\n"
            +answered_question(q,1,include_stem=True,include_sources=True)+"\n\n"
            +"Your turn — comment A, B, C or D for question 2. No answer reveal for question 2.\n"
            +f"{WARM_CTA}. Free nursing mock tests: {nursing.URL} (link in bio). Follow {nursing.handle()} for more.\n"
            +"Original exam-pattern practice, not an official PYQ.\n"
            +"#NORCET #StaffNurse #NursingOfficer "+nursing.HASHTAG)

def evidence_for(root,q,second):
    return {"id":q.id,"stem":q.stem,"stem_hash":q.stem_hash,"source":q.path,"path":q.path,
            "source_blob":design.git_blob((Path(root)/q.path).read_bytes()),"source_locator":q.id,
            "options":list(q.options),"letter":q.letter,"correct_answer":q.options["ABCD".index(q.letter)],
            "explanation":q.explanation,"difficulty":q.difficulty,"reference":q.evidence[0],"references":list(q.evidence),
            "exam":q.exam,"label":q.label,"subject":q.subject,"duration_seconds":SECONDS,
            "question_seconds":QUESTION_SECONDS,"answer_reveal_seconds":QUESTION_SECONDS,"answer_seconds":ANSWER_SECONDS,
            "second_question":public_second_evidence(second),"second_question_start_seconds":SECOND_START,
            "second_question_seconds":SECOND_QUESTION_SECONDS,"second_answer_revealed":False,"promo_seconds":PROMO_SECONDS,
            "audio":AUDIO_DESCRIPTION}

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
        (12.0,(43,50,57,58)),(15.0,(53,60,65,69)),(18.5,(48,55,62,64)),
        (22.0,(46,53,60,62)),(25.0,(48,55,60,64)),(28.0,(53,60,65,69)),
        (30.0,(50,57,64,65)),(33.0,(46,53,57,62)),(36.0,(43,50,57,58)),(39.0,(45,52,59,62)),
        (42.0,(43,50,57,58)),(45.0,(46,53,60,62)),(48.0,(48,55,60,64)),
    ]
    for at,notes in harmony:
        mallet(at+.08,notes[0],1.9,.074)
        mallet(at+.50,notes[1],1.45,.062)
        mallet(at+1.00,notes[2],1.32,.054)
        mallet(at+1.55,notes[3],1.32,.049)
        # A soft paired harmonic accent fills the gap between phrases.
        mallet(at+2.15,notes[1],.85,.035)
        mallet(at+2.15,notes[3],.85,.032)

    # 15 second countdown, accelerating during the last three seconds.
    for at in (0.06,1.06,2.06,3.06,4.06,5.06,6.06,7.06,8.06,9.06,10.06,11.06,12.06,
               12.56,13.06,13.56,14.06,14.39,14.72,14.92):
        add(at,.085,.23,"tick")
    for at in (.04,3.04,6.04,9.04,12.04,13.54,14.04):
        add(at,.16,.24,"beat")
    add(15.00,.28,.32,"bright")
    add(15.15,.22,.20,"bright")
    for at in (0.06,1.06,2.06,3.06,4.06,5.06,6.06,7.06,8.06,9.06,10.06,11.06,12.06,
               12.56,13.06,13.56,14.06,14.39,14.72,14.92):
        add(SECOND_START+at,.085,.23,"tick")
    for at in (.04,3.04,6.04,9.04,12.04,13.54,14.04):
        add(SECOND_START+at,.16,.24,"beat")
    # No second answer reveal cue; just the branded transition.
    add(PROMO_START,.16,.18,"beat")

    # Smooth tail and genuine headroom even where accents overlap.
    for i in range(len(signal)):
        signal[i]*=min(1,(len(signal)-i)/(AUDIO_RATE*.35))
    peak=max(abs(x) for x in signal)
    scale=min(1,.63/peak) if peak else 1
    out=array("h",(round(s*scale*32767) for s in signal))
    with wave.open(str(path),"wb") as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(AUDIO_RATE);wav.writeframes(out.tobytes())


def render_daily_reel(output,root=ROOT,ledger=None,day=None,question=None,draft=None,second=None):
    root=Path(root);ledger=fresh_state() if ledger is None else ledger
    day=dt.date.today() if day is None else day
    if question is None: q=select_daily_question(root,ledger,day)
    else: q=next((c for c in candidates(root,ledger,allow_reserved_id=question.id) if c==question),None)
    if q is None: raise RuntimeError("Selected question is not currently eligible.")
    anchor=q
    if draft is not None:
        from gemini_mcq import bound_to_source
        if not bound_to_source(anchor,draft): raise RuntimeError("AI draft not bound to exact reviewed source.")
        q=draft
    second=select_second_question(root,ledger,day,anchor,second.id if second is not None else None)
    if not distinct_second(q,second):raise RuntimeError("First question reveals or overlaps the second.")
    evidence=evidence_for(root,q,second);out=Path(output);out.mkdir(parents=True,exist_ok=True)
    if draft is not None:
        evidence["source_stem_hash"]=anchor.stem_hash
    base=design.background()
    frames=[question_frame(base,q,QUESTION_SECONDS-i) for i in range(QUESTION_SECONDS)]+[answer_frame(base,q)]+[question_frame(base,second,SECOND_QUESTION_SECONDS-i,second=True) for i in range(SECOND_QUESTION_SECONDS)]+[daily_promo(base,day)]
    frame_counts=[FPS]*QUESTION_SECONDS+[FPS*ANSWER_SECONDS]+[FPS]*SECOND_QUESTION_SECONDS+[FPS*PROMO_SECONDS]
    frames[0].save(out/"cover.jpg",quality=93,subsampling=0)
    audio=out/"sound.wav";synth_audio(audio)
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
             "-r",str(FPS),"-i","pipe:0","-i",str(audio),"-c:v","libx264","-preset","fast","-crf","21","-pix_fmt","yuv420p",
             "-flags","+cgop","-g","60","-maxrate","8M","-bufsize","16M","-c:a","aac","-ar",str(AUDIO_RATE),"-b:a","128k",
             "-movflags","+faststart","-use_editlist","0","-t",str(SECONDS),str(out/"reel.mp4")]
    proc=subprocess.Popen(command,stdin=subprocess.PIPE)
    try:
        for frame,n in zip(frames,frame_counts):
            raw=frame.tobytes()
            for _ in range(n): proc.stdin.write(raw)
        proc.stdin.close()
        if proc.wait()!=0: raise RuntimeError("FFmpeg failed.")
    except BaseException:
        if proc.poll() is None:proc.kill();proc.wait()
        raise
    audio.unlink()
    caption=daily_caption(q,second)
    (out/"caption.txt").write_text(caption+"\n",encoding="utf-8")
    (out/"evidence.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return evidence

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--output",default="daily-reel-preview");p.add_argument("--ledger",type=Path)
    p.add_argument("--date",type=dt.date.fromisoformat,default=dt.date.today());p.add_argument("--preferred-id")
    args=p.parse_args();ledger=json.loads(args.ledger.read_text()) if args.ledger else fresh_state()
    q=select_daily_question(args.root,ledger,args.date,args.preferred_id)
    print(json.dumps(render_daily_reel(args.output,args.root,ledger,args.date,q),ensure_ascii=False))
if __name__=="__main__": main()
