"""Held technical English→Hindi ASR comparison. Synthetic local speech, never Kore or publish.
No provider, user media, uploads or production runtime changes.
"""
from __future__ import annotations
import argparse,json,os,subprocess,time,wave
from pathlib import Path
from social_pipeline.actual_asr import (MODEL_LOCK_SHA,preflight_model,align_measured_words,
                                        Held,canonical,digest,file_hash,tokens)
SECTIONS=("SSC. What is two plus three?","इसका जवाब पाँच है, छह नहीं।")
SCRIPT=" ".join(SECTIONS)
# Explicit same-meaning variants, not tolerance for wrong number or missing negation.
ALIASES=(("SSC","S S C"),("SSC","एस एस सी"),("SSC","एसएससी"),
         ("two","2"),("three","3"),("पाँच","5"),("पाँच","पांच"),
         ("छह","6"),("छह","छः"),("छह","छ:"))
ALIAS_SHA=digest(canonical(list(ALIASES)))

def synthetic_fixture(directory):
    p=Path(directory);p.mkdir(parents=True,exist_ok=False)
    en,hi=p/"en.wav",p/"hi.wav"
    for lang,f,phrase in (("en-us",en,"S S C. What is two plus three?"),("hi",hi,SECTIONS[1])):
        subprocess.run(["espeak-ng","-v",lang,"-s","140","-w",str(f),phrase],check=True,timeout=20,
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    parts=[];rate=None
    for f in (en,hi):
        with wave.open(str(f),"rb") as w:
            if w.getnchannels()!=1 or w.getsampwidth()!=2 or w.getcomptype()!="NONE":raise Held("FIXTURE_PCM_INVALID")
            if rate is None:rate=w.getframerate()
            if w.getframerate()!=rate:raise Held("FIXTURE_SAMPLE_RATE_MISMATCH")
            parts.append(w.readframes(w.getnframes()))
    # 0.55s natural transition gap, no post-ASR realignment or transcript-dependent slicing.
    gap=b"\x00\x00"*round(rate*.55);a=p/"mixed.wav"
    with wave.open(str(a),"wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(parts[0]+gap+parts[1])
    return a,(len(parts[0])+len(gap)+len(parts[1]))/(2*rate)

def compare(model_dir,output):
    model=preflight_model(model_dir,MODEL_LOCK_SHA)
    a,duration=synthetic_fixture(output)
    os.environ["HF_HUB_OFFLINE"]="1";os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"
    from faster_whisper import WhisperModel
    engine=WhisperModel(str(Path(model_dir).resolve()),device="cpu",compute_type="int8",cpu_threads=2,local_files_only=True)
    sha=file_hash(a);results=[]
    for per_segment in (False,True):
        started=time.monotonic()
        segments,info=engine.transcribe(str(a),task="transcribe",beam_size=5,word_timestamps=True,vad_filter=True,
                                         condition_on_previous_text=False,multilingual=per_segment)
        words=[]
        for seg in segments:
            for w in seg.words or ():
                words.append({"text":w.word,"start":float(w.start),"end":float(w.end),"probability":float(w.probability)})
        if file_hash(a)!=sha:raise Held("FIXTURE_AUDIO_CHANGED")
        if not words:raise Held("FIXTURE_ACTUAL_ASR_EMPTY")
        # Preserve actual measured words even on HOLD. No alias learned from the output,
        # no mode switching to get a pass, no expected text supplied to the model.
        result={"mode":"per-segment-language-detection" if per_segment else "default-auto-language",
                "actual_asr_executed":True,"initial_language_reported":info.language,
                "actual_words":words,"elapsed_seconds":round(time.monotonic()-started,3)}
        try:
            alignment=align_measured_words(SCRIPT,SECTIONS,words,duration,aliases=ALIASES,expected_aliases_sha256=ALIAS_SHA)
            result.update({"alignment":"PASS","measured_phrases":alignment["phrases"]})
        except Held as e:result.update({"alignment":"HOLD","reason":str(e)})
        results.append(result)
    proof={"schema":1,"fixture_only":True,"source":"local synthetic eSpeak English and Hindi speech; not user data or approved Kore",
           "script":SCRIPT,"script_sha256":digest(SCRIPT.encode()),"audio_sha256":sha,"duration_seconds":duration,
           "model":model,"aliases":ALIASES,"aliases_sha256":ALIAS_SHA,"modes":results,
           "human_listening_reviewed":False,"publication_allowed":False,"production_mode_changed":False}
    (Path(output)/"mixed-proof.json").write_text(json.dumps(proof,ensure_ascii=False,indent=2))
    print(json.dumps(proof,ensure_ascii=False))
    return proof

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--model-dir",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();compare(a.model_dir,a.output)
