"""Held VAD-delimited mixed-language comparison on newly synthesized technical speech.
No provider, user media, uploaded audio, auto fallback or production setting change.
"""
from __future__ import annotations
import argparse,json,math,os,time,wave
from numbers import Integral
from pathlib import Path
from social_pipeline.actual_asr import MODEL_LOCK_SHA,preflight_model,align_measured_words,Held,digest,file_hash
from social_pipeline.asr_mixed_fixture import synthetic_fixture,SCRIPT,SECTIONS,ALIASES,ALIAS_SHA
RATE=16000
def validate_chunks(raw,total):
    if type(raw) is not list or not 1<=len(raw)<=20:raise Held("VAD_CHUNK_COUNT_INVALID")
    previous=0;out=[]
    for row in raw:
        if type(row) is not dict or set(row)!={"start","end"} or any(not isinstance(row[x],Integral) or isinstance(row[x],bool) for x in ("start","end")):
            raise Held("VAD_CHUNK_SHAPE_INVALID")
        a,b=int(row["start"]),int(row["end"])
        if not previous<=a<b<=total or b-a<RATE//10:raise Held("VAD_CHUNK_BOUNDS_INVALID")
        out.append((a,b));previous=b
    return out

def source_languages(chunks,english_end,hindi_start):
    # Known source-language provenance for the synthetic recording ONLY.
    # Detect chunks from audio first. Label only wholly within a source/gap
    # side, never slice to expected words or infer precise speech alignment.
    midpoint=(english_end+hindi_start)/2
    return ["en" if b<=midpoint else "hi" if a>=midpoint else None for a,b in chunks]

def offsets(words,start,end):
    offset=start/RATE;limit=(end-start)/RATE;result=[]
    for w in words:
        a,b=float(w.start),float(w.end);prob=float(w.probability)
        if not all(math.isfinite(x) for x in (a,b,prob)) or not 0<=a<=b<=limit+.001 or not 0<=prob<=1:
            raise Held("CHUNK_WORD_OUTSIDE_ACTUAL_AUDIO")
        # Preserve exact measured times (even zero-duration words, later hold).
        result.append({"text":w.word,"start":a+offset,"end":b+offset,"probability":prob})
    return result

def compare(model_dir,output):
    model=preflight_model(model_dir,MODEL_LOCK_SHA)
    p=Path(output);audio,duration=synthetic_fixture(p);sha=file_hash(audio)
    # Language boundary from actual file lengths and actual PCM zero gap,
    # not reference word timestamps. Validate mixed bytes match provenance.
    def read(path):
        with wave.open(str(path),"rb") as w:
            if (w.getnchannels(),w.getsampwidth(),w.getcomptype())!=(1,2,"NONE"):raise Held("FIXTURE_PCM_INVALID")
            count=w.getnframes();return w.getframerate(),w.readframes(count)
    erate,en=read(p/"en.wav");hrate,hi=read(p/"hi.wav");mrate,mix=read(audio)
    if not erate==hrate==mrate or not (len(mix)>=len(en)+len(hi) and mix.startswith(en) and mix.endswith(hi)):raise Held("FIXTURE_PROVENANCE_INVALID")
    gap=mix[len(en):len(mix)-len(hi)]
    if not gap or any(gap):raise Held("FIXTURE_SILENCE_NOT_ZERO")
    english_end=len(en)/2/erate;hindi_start=(len(en)+len(gap))/2/erate
    os.environ["HF_HUB_OFFLINE"]="1";os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"
    from faster_whisper import WhisperModel
    from faster_whisper.audio import decode_audio
    from faster_whisper.vad import get_speech_timestamps,VadOptions
    signal=decode_audio(str(audio),sampling_rate=RATE)
    # Fixed VAD silence/padding settings, no expected-script or timestamps used.
    raw=get_speech_timestamps(signal,VadOptions(threshold=.5,min_silence_duration_ms=350,speech_pad_ms=100,min_speech_duration_ms=100),sampling_rate=RATE)
    chunks=validate_chunks(raw,len(signal));langs=source_languages(chunks,english_end*RATE,hindi_start*RATE)
    engine=WhisperModel(str(Path(model_dir).resolve()),device="cpu",compute_type="int8",cpu_threads=2,local_files_only=True)
    outcomes=[]
    for explicit in (False,True):
        result={"mode":"vad-chunk-source-language" if explicit else "vad-chunk-auto-language","actual_words":[],"chunks":[]}
        if explicit and (None in langs or "en" not in langs or "hi" not in langs):
            result.update({"actual_asr_executed":False,"alignment":"HOLD","reason":"VAD_SOURCE_LANGUAGE_NOT_SEPARATED"})
            outcomes.append(result);continue
        started=time.monotonic()
        try:
            for i,(a,b) in enumerate(chunks):
                # Feed exact measured audio slice only; no expected text prompt
                # and no second VAD pass shifting the absolute timeline.
                seg,info=engine.transcribe(signal[a:b],language=langs[i] if explicit else None,
                    task="transcribe",beam_size=5,word_timestamps=True,vad_filter=False,condition_on_previous_text=False)
                words=[]
                for s in seg:words.extend(s.words or ())
                if not words:raise Held("VAD_CHUNK_ASR_EMPTY")
                result["actual_words"].extend(offsets(words,a,b))
                result["chunks"].append({"sample_start":a,"sample_end":b,"language_reported":info.language,
                                         "source_language":langs[i] if explicit else None})
            result["actual_asr_executed"]=True
            if file_hash(audio)!=sha:raise Held("FIXTURE_AUDIO_CHANGED")
            r=align_measured_words(SCRIPT,SECTIONS,result["actual_words"],duration,aliases=ALIASES,expected_aliases_sha256=ALIAS_SHA)
            result.update({"alignment":"PASS","measured_phrases":r["phrases"]})
        except Held as e:result.update({"alignment":"HOLD","reason":str(e)})
        result["elapsed_seconds"]=round(time.monotonic()-started,3)
        outcomes.append(result)
    proof={"fixture_only":True,"source":"new local synthetic eSpeak EN and HI. Not Kore or real user audio.",
           "audio_sha256":sha,"duration_seconds":duration,"script_sha256":digest(SCRIPT.encode()),
           "model_lock_sha256":model["model_lock_sha256"],"aliases_sha256":ALIAS_SHA,
           "vad_rate":RATE,"vad_parameters":{"threshold":.5,"min_silence_duration_ms":350,"speech_pad_ms":100,"min_speech_duration_ms":100},
           "detected_chunks":chunks,"actual_source_gap_seconds":[english_end,hindi_start],"modes":outcomes,
           "human_listening_reviewed":False,"publication_allowed":False,"production_mode_changed":False}
    (p/"vad-mixed-proof.json").write_text(json.dumps(proof,ensure_ascii=False,indent=2))
    print(json.dumps(proof,ensure_ascii=False))
    return proof
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--model-dir",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();compare(a.model_dir,a.output)
