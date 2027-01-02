"""Graded actual-ASR receipt policy: no TTS or publishing; no guessed captions."""
from __future__ import annotations
from difflib import SequenceMatcher
import math,re
from social_pipeline.actual_asr import (Held,req,spans,tokens,prepare_aliases,align_measured_words,digest,canonical)
CAPTION_CONFIDENCE=.78
CRITICAL_CONFIDENCE=.85
NEGATION={"not","no","never","without","नहीं","नही","मत","न","बिना"}
OPPOSITES=({"left","right"},{"increase","decrease"},{"positive","negative"},{"before","after"},
           {"above","below"},{"greater","less"},{"open","closed"},{"बढ़ना","घटना"},{"बायाँ","दायाँ"},
           {"पहले","बाद"},{"ऊपर","नीचे"},{"अधिक","कम"})
NUMBERS={}
for n,eng,hi in (
 (0,"zero","शून्य"),(1,"one","एक"),(2,"two","दो"),(3,"three","तीन"),(4,"four","चार"),(5,"five","पाँच पांच"),
 (6,"six","छह छः"),(7,"seven","सात"),(8,"eight","आठ"),(9,"nine","नौ"),(10,"ten","दस"),
 (11,"eleven","ग्यारह"),(12,"twelve","बारह"),(13,"thirteen","तेरह"),(14,"fourteen","चौदह"),(15,"fifteen","पंद्रह पन्द्रह"),
 (16,"sixteen","सोलह"),(17,"seventeen","सत्रह"),(18,"eighteen","अठारह"),(19,"nineteen","उन्नीस"),
 (20,"twenty","बीस"),(30,"thirty","तीस"),(31,"","इकतीस"),(40,"forty","चालीस"),(50,"fifty","पचास"),
 (60,"sixty","साठ"),(70,"seventy","सत्तर"),(80,"eighty","अस्सी"),(90,"ninety","नब्बे"),(100,"hundred","सौ"),
 (1000,"thousand","हजार हज़ार"),(100000,"lakh","लाख")):
    for k in (eng+" "+hi).split():NUMBERS[k]=str(n)
def num_value(t):
    if t in NUMBERS:return NUMBERS[t]
    return t if re.fullmatch(r"[+\-₹$±]?\d+(?:[.:/]\d+)*(?:%)?",t) else None

def _numeric_conflict(old,new):
    if len(old)!=1 or len(new)!=1:return False
    a,b=num_value(old[0]),num_value(new[0])
    if a is None or b is None or a==b:return False
    # Distinguish signed/unsigned and percent/decimal/ratio exactly. Do not
    # equate different notations without a reviewed alias.
    return True

def valid(w,duration):
    return (type(w) is dict and set(w)=={"text","start","end","probability"} and type(w["text"]) is str
        and all(type(w[k]) in (int,float) and math.isfinite(w[k]) for k in ("start","end","probability"))
        and 0<=w["start"]<w["end"]<=duration+.001 and 0<=w["probability"]<=1)
def _detached_numeric_operator(words):
    # Independently inspect actual recognizer word boundaries, even when
    # strict alignment stopped earlier at a malformed timing or a different
    # mismatch. A detached sign/decimal/ratio is not a captionable fragment.
    def text(i):
        w=words[i] if 0<=i<len(words) else None
        return w["text"].strip() if type(w) is dict and type(w.get("text")) is str else ""
    for i in range(len(words)):
        mark=text(i);left=text(i-1);right=text(i+1)
        lnum=bool(left) and left[-1].isdecimal();rnum=bool(right) and right[0].isdecimal()
        if ((mark in ("-","−","–","—","+") and (lnum or rnum))
            or (mark=="." and rnum) or (mark in ("/",":") and lnum and rnum)):
            return True
    return False
def _tokens_with_times(words,duration):
    out=[];prior=0.0
    for i,w in enumerate(words):
        ok=valid(w,duration)
        if ok and w["start"]<prior:ok=False
        if ok:prior=w["end"]
        try:ts=tokens(w["text"]) if type(w) is dict and type(w.get("text")) is str else ()
        except Held:ts=()
        # Unknown/invalid recognizer output is an explicit barrier, never
        # a deletion permitting an invented cross-word caption.
        if not ok or not ts:
            out.append(("\0invalid"+str(i),None,None,0.0))
            continue
        for t in ts:out.append((t,w["start"],w["end"],w["probability"]))
    return out

def _aliases_observed(observed,allowed,expected):
    out=[];i=0
    while i<len(observed):
        found=[]
        for p,q in allowed:
            if tuple(x[0] for x in observed[i:i+len(q)])!=q:continue
            if not any(tuple(expected[j:j+len(p)])==p for j in range(len(expected)-len(p)+1)):continue
            found.append((p,q))
        if len(found)==1:
            p,q=found[0];group=observed[i:i+len(q)]
            if all(g[1] is not None and g[2] is not None for g in group):
                out.extend((t,group[0][1],group[-1][2],min(g[3] for g in group)) for t in p);i+=len(q);continue
        # More than one alias interpretation is deliberately not resolved.
        out.append(observed[i]);i+=1
    return out
def _occurrences(seq,part):
    n=len(part);return sum(tuple(seq[i:i+n])==tuple(part) for i in range(len(seq)-n+1))

def _high(obs,lo,hi,threshold):
    return lo<hi and all(x[1] is not None and x[2] is not None and x[3]>=threshold for x in obs[lo:hi])
def _critical_mismatch(expected,observed,opcodes):
    heard=[x[0] for x in observed];reasons=[]
    for k,(tag,a,b,c,d) in enumerate(opcodes):
        if tag=="equal":continue
        old,new=expected[a:b],heard[c:d]
        # Credible material mismatch requires exact context on both sides,
        # high-confidence surrounding words, and high confidence of every
        # recognized changed token. End-of-utterance negation is a special
        # case only when all other tokens match with three preceding words.
        left=opcodes[k-1] if k else None;right=opcodes[k+1] if k+1<len(opcodes) else None
        l=bool(left and left[0]=="equal" and left[4]-left[3]>=1 and _high(observed,max(left[3],left[4]-2),left[4],CRITICAL_CONFIDENCE))
        rr=bool(right and right[0]=="equal" and right[4]-right[3]>=1 and _high(observed,right[3],min(right[4],right[3]+2),CRITICAL_CONFIDENCE))
        confident_new=(c==d or _high(observed,c,d,CRITICAL_CONFIDENCE))
        edge_context=(not right and l and left[4]-left[3]>=3 and _high(observed,left[4]-3,left[4],CRITICAL_CONFIDENCE) and left[1]==0 and left[3]==0) or (not left and rr and right[4]-right[3]>=3 and _high(observed,right[3],right[3]+3,CRITICAL_CONFIDENCE) and right[2]==len(expected) and right[4]==len(observed))
        anchored=(l and rr or edge_context) and confident_new
        terminal_negation=(tag=="delete" and d==len(observed) and b==len(expected) and l and left[4]-left[3]>=3
            and _high(observed,left[4]-3,left[4],CRITICAL_CONFIDENCE) and all(t in NEGATION for t in old))
        if (anchored and bool(set(old)&NEGATION)!=bool(set(new)&NEGATION)) or terminal_negation:
            reasons.append("HIGH_CONFIDENCE_NEGATION_CONTRADICTION_REVIEW")
        if anchored and _numeric_conflict(old,new):reasons.append("HIGH_CONFIDENCE_NUMBER_CONTRADICTION_REVIEW")
        if anchored and len(old)==len(new)==1 and old[0]!=new[0] and any({old[0],new[0]}==x for x in OPPOSITES):
            reasons.append("HIGH_CONFIDENCE_DIRECTION_OR_STATE_CONTRADICTION_REVIEW")
    return sorted(set(reasons))

def _partial_phrases(sections,loc,expected,obs,opcodes):
    heard=[x[0] for x in obs];out=[];unsafe_sections=set()
    # Do not isolate a seemingly affirmative phrase from a section whose
    # missing/unverified number, negation or direction could reverse it.
    material=lambda words:any(t in NEGATION or num_value(t) is not None or any(t in p for p in OPPOSITES) for t in words)
    for tag,a,b,c,d in opcodes:
        if tag!="equal" and (material(expected[a:b]) or material(heard[c:d])):
            touched={loc[i][0] for i in range(a,b)}
            if not touched:
                if a<len(loc):touched.add(loc[a][0])
                if a>0:touched.add(loc[a-1][0])
            unsafe_sections.update(touched)
    for tag,a,b,c,d in opcodes:
        if tag!="equal":continue
        n=b-a;i=0
        while i<n:
            if not _high(obs,c+i,c+i+1,CAPTION_CONFIDENCE):i+=1;continue
            j=i+1
            while (j<n and j-i<6 and loc[a+j][0]==loc[a+i][0]
                   and _high(obs,c+j,c+j+1,CAPTION_CONFIDENCE)
                   and obs[c+j][2]-obs[c+i][1]<=3.0 and obs[c+j][1]-obs[c+j-1][2]<=.45):
                j+=1
            # Never show only part of an observed multi-token word or alias.
            shared_left=c+i>0 and obs[c+i-1][1:] == obs[c+i][1:]
            shared_right=c+j<len(obs) and obs[c+j-1][1:] == obs[c+j][1:]
            p=expected[a+i:a+j]
            if j-i>=3 and loc[a+i][0] not in unsafe_sections and not shared_left and not shared_right and _occurrences(expected,p)==1 and _occurrences(heard,p)==1:
                sec=loc[a+i][0];first=loc[a+i][1];last=loc[a+j-1][2];start,end=obs[c+i][1],obs[c+j-1][2]
                if start<end and (not out or start>=out[-1]["end"]):
                    out.append({"text":sections[sec][first:last],"start":start,"end":end})
            i=j
    return out

def grade_measured(reviewed_script,section_texts,measured,*,aliases=(),expected_aliases_sha256=None):
    """Policy over measured actual inference. No proof can be created by this pure helper."""
    req(type(measured) is dict and measured.get("actual_asr_executed") is True,"ACTUAL_ASR_REQUIRED")
    req(type(reviewed_script) is str and 1<=len(reviewed_script)<=4000,"SCRIPT_INVALID")
    sections=(reviewed_script,) if section_texts is None else section_texts
    req(type(sections) in (tuple,list) and 1<=len(sections)<=12 and all(type(x) is str and x.strip() for x in sections)
        and " ".join(sections)==reviewed_script,"SECTION_SCRIPT_MISMATCH")
    duration=measured.get("duration_seconds");peak=measured.get("pcm_peak");rms=measured.get("pcm_rms");vad=measured.get("vad_speech_seconds")
    req(all(type(x) in (int,float) and math.isfinite(x) for x in (duration,peak,rms,vad)) and 0<duration<=120
        and .015<=peak<=1.0 and .0025<=rms<=peak and min(1.0,duration*.2)<=vad<=duration+.10,
        "AUDIBLE_SPEECH_VAD_REQUIRED")
    words=measured.get("words");req(type(words) is list and len(words)<=800,"ASR_WORDS_INVALID")
    allowed,alias_sha=prepare_aliases(aliases,expected_aliases_sha256)
    expected=[];loc=[]
    for sec,text in enumerate(sections):
        for t,a,b in spans(text):expected.append(t);loc.append((sec,a,b))
    req(1<=len(expected)<=500,"TOKEN_COUNT_INVALID")
    obs=_aliases_observed(_tokens_with_times(words,duration),allowed,expected)
    req(len(obs)<=1000,"ASR_TOKEN_LIMIT")
    heard=[x[0] for x in obs]
    opcodes=SequenceMatcher(None,expected,heard,autojunk=False).get_opcodes()
    critical=_critical_mismatch(expected,obs,opcodes)
    full=None;strict_reason=None
    try:full=align_measured_words(reviewed_script,section_texts,words,duration,aliases=aliases,expected_aliases_sha256=expected_aliases_sha256)
    except Held as e:strict_reason=str(e)
    if full is not None:
        critical=[] # Whole exact reviewed semantic path supersedes partial diff heuristics.
        verified=[]
        for p in full["phrases"]:
            overlaps=[w for w in words if valid(w,duration) and w["start"]<p["end"] and w["end"]>p["start"]]
            if overlaps and all(w["probability"]>=CAPTION_CONFIDENCE for w in overlaps):verified.append(p)
    else:verified=_partial_phrases(sections,loc,expected,obs,opcodes)
    detached=_detached_numeric_operator(words) or strict_reason=="ASR_AMBIGUOUS_STANDALONE_NUMERIC_OPERATOR"
    if critical or detached:verified=[]
    warning="ASR_CRITICAL_FACT_MISMATCH" if critical else (
        None if full is not None and len(verified)==len(full["phrases"]) else
        "ASR_PARTIAL_EXACT_PHRASES" if verified else "ASR_NO_VERIFIED_CAPTIONS")
    result=dict(measured)
    result.update({"alignment_passed":full is not None and not critical,"verified_phrases":verified,"phrases":verified,
        "sections":full["sections"] if full is not None and not critical else [],
        "speech_presence_verified":True,"observed_word_count":len(words),
        "word_timestamps_measured":any(valid(w,duration) for w in words),"warning_reason":warning,
        "strict_alignment_reason":strict_reason,"critical_fact_mismatch":bool(critical),"critical_reasons":critical,
        "caption_suppression_reason":"ASR_AMBIGUOUS_STANDALONE_NUMERIC_OPERATOR" if detached else None,
        "caption_policy":"exact_measured_high_confidence_only","aliases_sha256":alias_sha,
        "human_listening_reviewed":False,"human_listening_review_required":True,"publication_allowed":False})
    return result
