"""Held visual/audio assembly of approved pressure-injury source (no provider/network).
Audio must be an actual checked Kore asset and measured section markers. Render each
native frame at a measured location on the corresponding 2-second baked pose track.
No arbitrary fixed speech timing, no music or publication.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json,math,subprocess,wave
from pathlib import Path
EXPECTED_SCRIPT="d463a726599f3bfb11361801f1715dd3aa09e73c513eedf66f05601a801d34a1"
EXPECTED_SOURCE="nursing-pressure-injury-evergreen-v1"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def validate_timing(m,asr,duration,input_audio_sha):
    if m.get("source_identity")!=EXPECTED_SOURCE or m.get("transcript_sha256")!=EXPECTED_SCRIPT:
        raise ValueError("wrong source identity or transcript")
    if asr.get("actual_asr_executed") is not True or asr.get("speech_presence_verified") is not True or asr.get("critical_fact_mismatch") is not False:
        raise ValueError("actual measured ASR and no critical fact mismatch required")
    if asr.get("script_sha256")!=EXPECTED_SCRIPT or asr.get("audio_sha256")!=input_audio_sha:
        raise ValueError("ASR does not match exact narration")
    if m.get("audio_sha256")!=input_audio_sha or m.get("timing_reviewed") is not True:
        raise ValueError("measured source-specific beat timing is required")
    ts=m.get("section_starts")
    if type(ts)!=list or len(ts)!=5 or any(type(x) not in (int,float) or not math.isfinite(x) for x in ts):
        raise ValueError("five measured beat starts required")
    if ts[0]<0 or ts[0]>.50 or any(b-a<2 for a,b in zip(ts,ts[1:]+[duration])):
        raise ValueError("ordered non-overlapping scene times required")
    if not 20<duration<=75:raise ValueError("unexpected voice duration")
    return [0.,*ts[1:],duration]
def sample_baked_seconds(t,bounds):
    idx=max(0,min(4,bisect.bisect_right(bounds,t)-1))
    u=min(1,max(0,(t-bounds[idx])/(bounds[idx+1]-bounds[idx])))
    # Blender GLB sampled at frame 1/24 through 240/24: hard cut
    # between tracks, never interpolate camera across physically separate scenes.
    return (idx*48+1+47*u)/24
def timestamp(t):
    cs=round(100*t);return f"{cs//360000}:{(cs//6000)%60:02d}:{(cs//100)%60:02d}.{cs%100:02d}"
def verified_caption_ass(asr,duration):
    if asr.get("word_timestamps_measured") is not True:raise ValueError("no fake captions")
    phrases=asr.get("verified_phrases",[]);last=0.;lines=[]
    for p in phrases:
        a,z=p.get("start"),p.get("end");s=str(p.get("text","")).strip()
        if type(a) not in (int,float) or type(z) not in (int,float) or not 0<=a<z<=duration+.05 or a<last or not s:continue
        if len(s)>95 or any(x in s for x in "{}\\\n\r"):continue
        lines.append(f"Dialogue: 0,{timestamp(a)},{timestamp(z)},Caption,,0,0,0,,{s}")
        last=z
    header="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Noto Sans Devanagari,39,&H00E6FFFF,&H00FFFFFF,&H000D2027,&H500D2027,-1,0,0,0,100,100,0,0,1,3,1,2,58,72,260,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    return header+"\n".join(lines)+"\n",len(lines)
def main():
    import numpy as np
    a=argparse.ArgumentParser()
    a.add_argument("--glb",type=Path,required=True);a.add_argument("--audio",type=Path,required=True)
    a.add_argument("--asr",type=Path,required=True);a.add_argument("--timing",type=Path,required=True)
    a.add_argument("--out",type=Path,required=True);a.add_argument("--width",type=int,choices=(720,1080),default=720)
    a.add_argument("--fps",type=int,choices=(12,24),default=24)
    v=a.parse_args()
    # Requires source-only existing project-local mixer; no provider execution.
    from social_motion.scene_cue_mix import mix_scene_cues
    from .gltf_egl import Raster,GLB
    import time
    asr=json.loads(v.asr.read_text());timing=json.loads(v.timing.read_text());audio_sha=sha(v.audio)
    visual=json.loads((v.glb.parent/"render-receipt.json").read_text())
    if visual.get("asset_sha256")!=sha(v.glb) or visual.get("duration_frames")!=240 or visual.get("fps")!=24 or visual.get("preview_only") is not True or visual.get("publication_allowed") is not False:
        raise ValueError("exact five-shot held native asset receipt required")
    # Validate actual source bytes with ASR first; resample exact raw WAV to 48 kHz mono
    # without speed/pitch editing or guessed speech boundaries.
    with wave.open(str(v.audio),"rb") as f:
        original_duration=f.getnframes()/f.getframerate()
    raw=subprocess.check_output(["ffmpeg","-hide_banner","-loglevel","error","-i",str(v.audio),"-ac","1","-ar","48000","-f","s16le","-"],timeout=30)
    voice=np.frombuffer(raw,dtype="<i2").astype(np.float32)/32768
    duration=len(voice)/48000
    if abs(duration-original_duration)>.04:raise ValueError("voice conversion changed duration")
    bounds=validate_timing(timing,asr,duration,audio_sha)
    v.out.mkdir(exist_ok=False,parents=True)
    cues=[{"kind":"pop","at":.05,"purpose":"hook"},{"kind":"swish","at":max(.25,bounds[1]-.25),"purpose":"scene_transition"},{"kind":"clap","at":bounds[2],"purpose":"key_point"},{"kind":"swish","at":max(bounds[2]+.3,bounds[3]-.25),"purpose":"scene_transition"},{"kind":"tap","at":bounds[4],"purpose":"document_reveal"}]
    pcm,mix_receipt=mix_scene_cues(voice,cues,ambient_context="clinical_non_alarm")
    with wave.open(str(v.out/"mixed.wav"),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(48000)
        f.writeframes(np.round(pcm*32767).astype("<i2").tobytes())
    ass,count=verified_caption_ass(asr,duration)
    (v.out/"measured.ass").write_text(ass,encoding="utf8")
    # Stream native raster frames directly to FFmpeg (bounded memory; no still panoramas).
    r=Raster(GLB(v.glb),v.width);frames=math.ceil(duration*v.fps);start=time.monotonic()
    # Working directory controls the safe, constant ASS filename.
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{r.w}x{r.h}","-r",str(v.fps),"-i","pipe:0","-i","mixed.wav"]
    if count:cmd+=["-vf","ass=measured.ass"]
    cmd+=["-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart","draft.mp4"]
    proc=subprocess.Popen(cmd,cwd=v.out,stdin=subprocess.PIPE)
    try:
        for n in range(frames):
            im=r.render(sample_baked_seconds(n/v.fps,bounds))
            proc.stdin.write(im.tobytes())
            if n%120==0:print(f"NATIVE {n}/{frames}",flush=True)
        proc.stdin.close()
        if proc.wait(timeout=120):raise RuntimeError("encoder failed")
    except BaseException:
        proc.kill();proc.wait();raise
    subprocess.run(["ffmpeg","-v","error","-i",str(v.out/"draft.mp4"),"-f","null","-"],check=True)
    (v.out/"receipt.json").write_text(json.dumps({"source_identity":EXPECTED_SOURCE,"script_sha256":EXPECTED_SCRIPT,"audio_sha256":audio_sha,"normalized_pcm_sha256":hashlib.sha256(raw).hexdigest(),"ASR_sha256":sha(v.asr),"asset_sha256":sha(v.glb),"output_sha256":sha(v.out/"draft.mp4"),"native":[r.w,r.h],"fps":v.fps,"frames":frames,"duration_seconds":duration,"native_render_and_encode_seconds":time.monotonic()-start,"section_bounds":bounds,"caption_count":count,"mix":mix_receipt,"actual_narration":True,"publication_allowed":False,"manual_listening_review_required":True},indent=2)+"\n")
if __name__=="__main__":main()
