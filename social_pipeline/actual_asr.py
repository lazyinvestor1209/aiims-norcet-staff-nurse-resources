"""Actual local multilingual speech measurement, held adapter; no TTS or publication."""
from __future__ import annotations
import argparse, hashlib, importlib.metadata, json, math, os, re, shutil, unicodedata, wave
from functools import lru_cache
from pathlib import Path

MODEL_REPO="Systran/faster-whisper-small"
MODEL_REV="536b0662742c02347bc0e980a01041f333bce120"
MODEL_BIN_SHA="3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671"
MODEL_LOCK_SHA="1153ff1eba7b17345c2b8d2e4841f3aa0eb1a9927c3f7c5daef81b9a762993d0" # actual verified fixed snapshot run 53244539716
MODEL_FILES=("config.json","model.bin","tokenizer.json","vocabulary.txt")
FW_VERSION="1.2.1"
MAX_AUDIO_SECONDS=120
class Held(ValueError):pass

def req(condition,reason):
    if not condition: raise Held(reason)
def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")
def digest(x): return hashlib.sha256(x).hexdigest()
def is_sha(x): return type(x) is str and re.fullmatch("[0-9a-f]{64}",x) is not None
def file_hash(path,algorithm="sha256",header=b""):
    h=hashlib.new(algorithm);h.update(header)
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def regular(path):
    p=Path(path)
    req(p.is_file() and not p.is_symlink(),"REGULAR_FILE_REQUIRED")
    return p
def verified_version():
    try:v=importlib.metadata.version("faster-whisper")
    except importlib.metadata.PackageNotFoundError:raise Held("LOCAL_ASR_NOT_INSTALLED") from None
    req(v==FW_VERSION,"LOCAL_ASR_VERSION_UNREVIEWED")
    return v
def prepare_model(model_dir):
    """Explicit public download preflight only. Verify fixed revision metadata and each blob.
    Credentials are never requested or sent; use no remote model execution.
    The returned lock digest is pinned independently by the caller for this run.
    """
    verified_version()
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"]="1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"
    from huggingface_hub import HfApi,hf_hub_download
    root=Path(model_dir)
    req(not root.exists() and not root.is_symlink(),"MODEL_DIRECTORY_ALREADY_EXISTS")
    info=HfApi(endpoint="https://huggingface.co",token=False).model_info(MODEL_REPO,revision=MODEL_REV,files_metadata=True,token=False)
    req(info.sha==MODEL_REV,"MODEL_REVISION_CHANGED")
    siblings={s.rfilename:s for s in info.siblings}
    root.mkdir(parents=True,exist_ok=False)
    files={}
    for name in MODEL_FILES:
        meta=siblings.get(name)
        req(meta is not None and type(meta.size) is int and 0<meta.size<600_000_000,"MODEL_METADATA_INVALID")
        source=Path(hf_hub_download(repo_id=MODEL_REPO,filename=name,revision=MODEL_REV,repo_type="model",token=False,endpoint="https://huggingface.co"))
        final=root/name
        with source.open("rb") as inp, final.open("xb") as out:shutil.copyfileobj(inp,out)
        size=final.stat().st_size;sha=file_hash(final)
        req(size==meta.size,"MODEL_FILE_SIZE_MISMATCH")
        if name=="model.bin":
            lfs_sha=getattr(meta.lfs,"sha256",None)
            req(sha==MODEL_BIN_SHA==lfs_sha,"MODEL_BIN_HASH_MISMATCH")
        else:
            blob=file_hash(final,"sha1",f"blob {size}\\0".replace("\\0","\0").encode("ascii"))
            req(blob==meta.blob_id,"MODEL_GIT_BLOB_MISMATCH")
        files[name]={"sha256":sha,"bytes":size,"git_blob":meta.blob_id}
    lock={"schema":1,"model":MODEL_REPO,"revision":MODEL_REV,"faster_whisper":FW_VERSION,"files":files}
    data=canonical(lock)
    with (root/"model-lock.json").open("xb") as f:f.write(data)
    return preflight_model(root,digest(data))

def preflight_model(model_dir,expected_model_lock_sha256):
    """Verify all local file bytes against exact reviewed/current-job lock before TTS."""
    verified_version()
    req(is_sha(expected_model_lock_sha256) and expected_model_lock_sha256==MODEL_LOCK_SHA,"REVIEWED_MODEL_LOCK_SHA_REQUIRED")
    root=Path(model_dir);req(root.is_dir() and not root.is_symlink(),"MODEL_DIRECTORY_REQUIRED")
    lp=regular(root/"model-lock.json")
    req(lp.stat().st_size<=8192,"MODEL_LOCK_TOO_LARGE")
    raw=lp.read_bytes();req(digest(raw)==expected_model_lock_sha256,"MODEL_LOCK_MISMATCH")
    lock=json.loads(raw)
    req(type(lock) is dict and set(lock)=={"schema","model","revision","faster_whisper","files"} and lock["schema"]==1
        and lock["model"]==MODEL_REPO and lock["revision"]==MODEL_REV and lock["faster_whisper"]==FW_VERSION
        and type(lock["files"]) is dict and set(lock["files"])==set(MODEL_FILES) and raw==canonical(lock),"MODEL_LOCK_INVALID")
    req(set(p.name for p in root.iterdir())==set(MODEL_FILES)|{"model-lock.json"},"MODEL_DIRECTORY_UNEXPECTED_FILES")
    for name in MODEL_FILES:
        f=regular(root/name);m=lock["files"][name]
        req(type(m) is dict and set(m)=={"sha256","bytes","git_blob"} and is_sha(m["sha256"])
            and type(m["bytes"]) is int and 0<m["bytes"]<600_000_000 and f.stat().st_size==m["bytes"]
            and file_hash(f)==m["sha256"],"MODEL_FILE_MISMATCH")
        if name=="model.bin":req(m["sha256"]==MODEL_BIN_SHA,"MODEL_BIN_HASH_MISMATCH")
        else:
            hdr=("blob "+str(m["bytes"])+"\0").encode("ascii")
            req(file_hash(f,"sha1",hdr)==m["git_blob"],"MODEL_GIT_BLOB_MISMATCH")
    return {"model":MODEL_REPO,"revision":MODEL_REV,"model_lock_sha256":expected_model_lock_sha256,"files":lock["files"],"faster_whisper":FW_VERSION}

# Preserve signs, percentages, decimal/time/ratio separators and numeric currency.
# Only conventional Western/Indian thousands grouping may collapse.
_NUMERIC=re.compile(r"[+\-−±₹$]?(?:\d+(?:[.,:/]\d+)*|\.\d+)(?:[%％])?")
_WESTERN_GROUP=re.compile(r"[0-9]{1,3}(?:,[0-9]{3})+")
_INDIAN_GROUP=re.compile(r"[0-9]{1,2}(?:,[0-9]{2})*,[0-9]{3}")
def numeric_normal(text):
    s=unicodedata.normalize("NFKC",text).replace("−","-")
    s="".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in s)
    # Apply only to contiguous integer group components, preserve decimals,
    # slash/ratio/time and malformed number grouping as distinct tokens.
    def group(m):
        v=m.group()
        return v.replace(",","") if _WESTERN_GROUP.fullmatch(v) or _INDIAN_GROUP.fullmatch(v) else v
    return re.sub(r"[0-9]+(?:,[0-9]+)+",group,s)

def spans(text):
    """Unicode words plus semantically significant numeric syntax; no fuzzy match."""
    req(type(text) is str,"SCRIPT_TEXT_INVALID")
    req(not any(unicodedata.category(x)[0]=="N" and not x.isdecimal() for x in text),"UNSUPPORTED_NUMERIC_NOTATION")
    out=[];i=0
    while i<len(text):
        ch=text[i];n=_NUMERIC.match(text,i)
        if n:
            out.append((numeric_normal(n.group()),i,n.end()));i=n.end();continue
        # Preserve standalone semantic symbols when they are part of a
        # numerical expression (even when spacing differs), not prose hyphens.
        left=text[:i].rstrip();right=text[i+1:].lstrip()
        left_num=bool(left) and left[-1].isdecimal();right_num=bool(right) and right[0].isdecimal()
        if ch in "%％₹$±∓<≤>≥=≠×*÷^√~∼°·→←↔" or unicodedata.category(ch)=="Sc" or (ch in "+-−–—" and (left_num or right_num)) or (ch in "./:" and left_num and right_num):
            out.append((numeric_normal(ch),i,i+1));i+=1;continue
        req(unicodedata.category(ch)!="Sm","UNSUPPORTED_MATH_NOTATION")
        if unicodedata.category(ch)[0] in "LMN":
            j=i+1
            while j<len(text) and unicodedata.category(text[j])[0] in "LMN" and not text[j].isdecimal():j+=1
            tok=normal(text[i:j])
            if tok:out.append((tok,i,j))
            i=j;continue
        i+=1
    return out
def normal(text):
    s=unicodedata.normalize("NFKC",text).casefold()
    return "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in s if unicodedata.category(c)[0] in "LMN")
def tokens(text):return tuple(x[0] for x in spans(text))

def prepare_aliases(aliases,expected_aliases_sha256):
    """Only explicit equivalent reviewed token spans, no blanket numbers or fuzzy deletion."""
    req(type(aliases) in (tuple,list) and len(aliases)<=64,"ALIASES_INVALID")
    rows=[]
    for a in aliases:
        req(type(a) in (tuple,list) and len(a)==2 and all(type(x) is str and 0<len(x)<=180 for x in a),"ALIAS_INVALID")
        p,q=map(tokens,a)
        req(1<=len(p)<=12 and 1<=len(q)<=12 and p!=q,"ALIAS_INVALID")
        rows.append((p,q))
    req(len(rows)==len(set(rows)),"ALIAS_DUPLICATE")
    raw=canonical(list(aliases))
    if aliases: req(is_sha(expected_aliases_sha256) and digest(raw)==expected_aliases_sha256,"REVIEWED_ALIAS_SHA_REQUIRED")
    else:req(expected_aliases_sha256 in (None,digest(raw)),"ALIAS_SHA_MISMATCH")
    return tuple(rows),digest(raw)

def align_measured_words(reviewed_script,section_texts,words,duration,*,aliases=(),expected_aliases_sha256=None):
    """Pure measured-token alignment. No actual ASR or human-listening claim here.
    Input words are exact observed ASR intervals, not estimated durations.
    """
    req(type(reviewed_script) is str and 1<=len(reviewed_script)<=4000,"SCRIPT_INVALID")
    sections=(reviewed_script,) if section_texts is None else section_texts
    req(type(sections) in (tuple,list) and 1<=len(sections)<=12
        and all(type(x) is str and x.strip() for x in sections) and " ".join(sections)==reviewed_script,"SECTION_SCRIPT_MISMATCH")
    req(type(duration) in (float,int) and math.isfinite(duration) and 0<duration<=MAX_AUDIO_SECONDS,"DURATION_INVALID")
    req(type(words) in (tuple,list) and 1<=len(words)<=800,"ASR_WORDS_INVALID")
    heard=[];wordmap=[];previous=0.0
    for j,w in enumerate(words):
        req(type(w) is dict and set(w)=={"text","start","end","probability"} and type(w["text"]) is str
            and all(type(w[k]) in (float,int) and math.isfinite(w[k]) for k in ("start","end","probability"))
            and previous<=w["start"]<w["end"]<=duration+0.001 and 0<=w["probability"]<=1,"ASR_INTERVAL_INVALID")
        previous=w["end"]
        # ASR may emit an operator as its own timed word. Do not let
        # per-word tokenization silently discard a sign or decimal separator
        # that only becomes meaningful beside a neighbouring numeric word.
        mark=w["text"].strip()
        if mark in ("-","−","–","—","+",".","/",":"):
            p=words[j-1] if j else {};n=words[j+1] if j+1<len(words) else {}
            left=p.get("text","").strip() if type(p) is dict and type(p.get("text")) is str else ""
            right=n.get("text","").strip() if type(n) is dict and type(n.get("text")) is str else ""
            lnum=bool(left) and left[-1].isdecimal();rnum=bool(right) and right[0].isdecimal()
            req(not ((mark in ("-","−","–","—","+") and (lnum or rnum))
                     or (mark=="." and rnum) or (mark in ("/",":") and lnum and rnum)),"ASR_AMBIGUOUS_STANDALONE_NUMERIC_OPERATOR")
        for t in tokens(w["text"]):
            req(w["probability"]>=.10,"ASR_LOW_TOKEN_CONFIDENCE")
            heard.append(t);wordmap.append(j)
    expected=[];locations=[]
    for sec,text in enumerate(sections):
        for t,a,b in spans(text):expected.append(t);locations.append((sec,a,b))
    req(1<=len(expected)<=500 and 1<=len(heard)<=600,"TOKEN_COUNT_INVALID")
    allowed,alias_sha=prepare_aliases(aliases,expected_aliases_sha256)
    # Unique monotonic exact token path. Explicit aliases may change count but no skipped/reordered words.
    @lru_cache(None)
    def solve(i,j):
        if i==len(expected) and j==len(heard):return ((),)
        choices=[]
        if i<len(expected) and j<len(heard) and expected[i]==heard[j]:choices.append((1,1))
        for p,q in allowed:
            if tuple(expected[i:i+len(p)])==p and tuple(heard[j:j+len(q)])==q:choices.append((len(p),len(q)))
        paths=[]
        for a,b in set(choices):
            # Group observed ASR words atomically to avoid assigning one timestamp to separate spans.
            if j>0 and j<len(wordmap) and wordmap[j]==wordmap[j-1] and (a,b)!=(1,1):continue
            if i+a>len(expected) or j+b>len(heard):continue
            if locations[i][0]!=locations[i+a-1][0]:continue
            for rest in solve(i+a,j+b):
                paths.append(((i,i+a,j,j+b),)+rest)
                if len(paths)>1:return tuple(paths)
        return tuple(paths)
    matches=solve(0,0);req(len(matches)==1,"ASR_TRANSCRIPT_MISMATCH_OR_AMBIGUOUS")
    chunks=[]
    for a,b,c,d in matches[0]:
        sec=locations[a][0];start=words[wordmap[c]]["start"];end=words[wordmap[d-1]]["end"]
        item=(sec,a,b,start,end)
        if chunks and chunks[-1][0]==sec and start<chunks[-1][4]:
            p=chunks.pop();item=(sec,p[1],b,p[3],max(p[4],end))
        chunks.append(item)
    # Phrases consist only of observed contiguous matched spans, never interpolated word timing.
    phrases=[];section_result=[]
    for sec,text in enumerate(sections):
        groups=[x for x in chunks if x[0]==sec];req(groups,"SECTION_ASR_EMPTY")
        section_result.append({"text":text,"start":groups[0][3],"end":groups[-1][4]})
        buf=[]
        def emit():
            if not buf:return
            a,b=buf[0][1],buf[-1][2]
            phrase=text[locations[a][1]:locations[b-1][2]]
            phrases.append({"text":phrase,"start":buf[0][3],"end":buf[-1][4]})
            buf.clear()
        for x in groups:
            if buf and (x[2]-buf[0][1]>6 or x[4]-buf[0][3]>3.0 or x[3]-buf[-1][4]>.45):emit()
            buf.append(x)
        emit()
    req(all(x["start"]<x["end"] for x in phrases) and all(a["end"]<=b["start"] for a,b in zip(phrases,phrases[1:])),"PHRASE_WINDOWS_OVERLAP")
    return {"words":list(words),"phrases":phrases,"sections":section_result,"duration_seconds":duration,
            "expected_tokens":len(expected),"observed_tokens":len(heard),"aliases_sha256":alias_sha,
            "alignment_passed":True,"human_listening_reviewed":False,"publication_allowed":False}

def measure_actual_audio(audio_path,expected_audio_sha256,reviewed_script,expected_script_sha256,model_dir,*,expected_model_lock_sha256):
    """Actual CPU INT8 inference of exact WAV bytes; no expected text prompting."""
    req(is_sha(expected_audio_sha256) and is_sha(expected_script_sha256) and type(reviewed_script) is str
        and digest(reviewed_script.encode("utf8"))==expected_script_sha256,"AUDIO_OR_SCRIPT_PIN_INVALID")
    p=regular(audio_path);req(0<p.stat().st_size<=30_000_000 and file_hash(p)==expected_audio_sha256,"AUDIO_HASH_MISMATCH")
    with wave.open(str(p),"rb") as f:
        rate=f.getframerate();count=f.getnframes()
        req(f.getcomptype()=="NONE" and f.getnchannels()==1 and f.getsampwidth()==2 and 16000<=rate<=48000
            and 0<count<=rate*MAX_AUDIO_SECONDS,"PCM_WAV_REQUIRED")
        pcm=f.readframes(count);req(len(pcm)==2*count,"PCM_TRUNCATED")
    duration=count/rate
    model_info=preflight_model(model_dir,expected_model_lock_sha256)
    os.environ["HF_HUB_OFFLINE"]="1";os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"
    from faster_whisper import WhisperModel
    model=WhisperModel(str(Path(model_dir).resolve()),device="cpu",compute_type="int8",cpu_threads=2,local_files_only=True)
    segments,info=model.transcribe(str(p),task="transcribe",beam_size=5,word_timestamps=True,vad_filter=True,condition_on_previous_text=False)
    words=[]
    for seg in segments:
        for word in seg.words or ():
            words.append({"text":word.word,"start":float(word.start),"end":float(word.end),"probability":float(word.probability)})
            req(len(words)<=800,"ASR_WORD_LIMIT")
    req(file_hash(p)==expected_audio_sha256,"AUDIO_CHANGED_DURING_ASR")
    # PCM level measurement and VAD speech duration are actual signal checks,
    # not intelligibility or pronunciation judgments.
    from array import array
    import sys
    samples=array("h");samples.frombytes(pcm)
    if sys.byteorder!="little":samples.byteswap()
    peak=max(abs(x) for x in samples)/32768
    rms=math.sqrt(sum(x*x for x in samples)/len(samples))/32768
    vad=float(info.duration_after_vad)
    # Non-finite recognizer numbers cannot be serialized or used as timings.
    for w in words:
        for k in ("start","end","probability"):
            if not math.isfinite(w[k]):w[k]=None
    return {"schema":1,"audio_sha256":expected_audio_sha256,"script_sha256":expected_script_sha256,
            "actual_asr_executed":True,"language_reported":info.language,"model":model_info,
            "engine":"faster-whisper-cpu-int8","words":words,"duration_seconds":duration,
            "pcm_peak":peak,"pcm_rms":rms,"vad_speech_seconds":vad if math.isfinite(vad) else None,
            "word_timestamps_measured":bool(words)}

def align_audio(audio_path,expected_audio_sha256,reviewed_script,expected_script_sha256,model_dir,*,expected_model_lock_sha256,
                section_texts=None,aliases=(),expected_aliases_sha256=None):
    """Strict diagnostic: any transcript mismatch still holds; no change to existing API."""
    measured=measure_actual_audio(audio_path,expected_audio_sha256,reviewed_script,expected_script_sha256,model_dir,
                                  expected_model_lock_sha256=expected_model_lock_sha256)
    result=align_measured_words(reviewed_script,section_texts,measured["words"],measured["duration_seconds"],
                                aliases=aliases,expected_aliases_sha256=expected_aliases_sha256)
    result.update(measured)
    return result

def align_audio_graded(audio_path,expected_audio_sha256,reviewed_script,expected_script_sha256,model_dir,*,expected_model_lock_sha256,
                       section_texts=None,aliases=(),expected_aliases_sha256=None,provider_receipt_sha256,provider_transcript_sha256):
    """One actual local inference; graded captions and independent listening hold."""
    from social_pipeline.graded_asr import grade_measured
    req(is_sha(provider_receipt_sha256) and provider_transcript_sha256==expected_script_sha256 and is_sha(provider_transcript_sha256),
        "VERIFIED_PROVIDER_TRANSCRIPT_RECEIPT_REQUIRED")
    # Validate reviewed text/aliases before the actual local inference.
    prepare_aliases(aliases,expected_aliases_sha256)
    req(section_texts is None or (type(section_texts) in (tuple,list) and " ".join(section_texts)==reviewed_script),"SECTION_SCRIPT_MISMATCH")
    measured=measure_actual_audio(audio_path,expected_audio_sha256,reviewed_script,expected_script_sha256,model_dir,
                                  expected_model_lock_sha256=expected_model_lock_sha256)
    result=grade_measured(reviewed_script,section_texts,measured,aliases=aliases,expected_aliases_sha256=expected_aliases_sha256)
    result.update({"provider_receipt_sha256":provider_receipt_sha256,"provider_transcript_sha256":provider_transcript_sha256})
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--prepare-model",type=Path,required=True)
    a=p.parse_args();print(json.dumps(prepare_model(a.prepare_model),sort_keys=True))
