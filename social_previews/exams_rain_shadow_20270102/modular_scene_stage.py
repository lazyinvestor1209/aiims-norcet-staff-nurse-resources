"""PR-only native modular geography scene stage (video-only internal assets).

Each clip stands alone for retry and immutable artifact verification; no TTS,
music, credentials, Meta or publish. Final speech-synchronized edit is separate.
"""
from __future__ import annotations
import argparse, hashlib, json, os, subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from social_previews.exams_rain_shadow_20270102 import terrain_context as terrain
ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/"manifest.json"
PINNED_MANIFEST="863d64d0e98b1983e8304e576cea1b740df57076"
PINNED_MECHANISM="07f7439e65d6b9828c7ae013acec86181feae2a5"
SOURCE_ID="exams.geo.western-ghats-rain-shadow.ncert.v1"
TRANSCRIPT_SHA="36f360624ef2d8718fb58895e2da39203ab381a1f101d1ec9d64acc0ee65ffde"
SCENES=("regional-context","mechanism-01","mechanism-02","mechanism-03","mechanism-04")
FPS=24;W=720;H=1280
class RenderError(RuntimeError):pass
def need(ok,msg):
    if not ok:raise RenderError(msg)
def hash_file(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def git_blob(p):
    data=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def manifest():
    need(git_blob(MANIFEST)==PINNED_MANIFEST and git_blob(ROOT/"renderer.py")==PINNED_MECHANISM,"REVIEWED_INPUT_DRIFT")
    m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    need(m["source_id"]==SOURCE_ID and m["source_reviewed"] is True and m["transcript_sha256"]==TRANSCRIPT_SHA 
         and hashlib.sha256(m["transcript"].encode()).hexdigest()==TRANSCRIPT_SHA
         and " ".join(x["script"] for x in m["sections"])==m["transcript"] and len(m["sections"])==4,"SOURCE_BINDING")
    return m
def json_write(p,v):
    raw=(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()
    with p.open("xb") as f:f.write(raw)
def ffprobe(path,frames):
    prob=json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams","-of","json",str(path)],timeout=120))
    st=prob["streams"]
    need(len(st)==1 and st[0]["codec_type"]=="video" and st[0]["codec_name"]=="h264" and st[0]["pix_fmt"]=="yuv420p" and 
         st[0]["width"]==W and st[0]["height"]==H and st[0]["r_frame_rate"]=="24/1" and int(st[0]["nb_read_frames"])==frames,"DECODED_FRAME_CONTRACT")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"],timeout=120,check=True)
    return {"native_dimensions":[W,H],"fps":FPS,"frame_count":frames,"duration_seconds":frames/FPS,
            "codec":"h264","pix_fmt":"yuv420p","decoded_full":True,"stream_count":1,"audio":False}
def encode(path,frames,frame):
    p=subprocess.Popen(["ffmpeg","-v","error","-n","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-an","-c:v","libx264","-threads","2","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(path)],
        stdin=subprocess.PIPE)
    try:
        for i in range(frames):
            im=frame(i/FPS);need(im.size==(W,H),"NATIVE_FRAME_SIZE")
            p.stdin.write(im.convert("RGB").tobytes())
        p.stdin.close();need(p.wait(timeout=120)==0,"ENCODE_FAILED")
    except BaseException:
        if p.poll() is None:p.kill();p.wait()
        raise
def decoded_frame(path,index):
    import io
    data=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-vf",f"select=eq(n\\,{index})","-frames:v","1","-f","image2pipe","-vcodec","png","-"],timeout=120)
    im=Image.open(io.BytesIO(data)).convert("RGB");need(im.size==(W,H),"CONTACT_FRAME_SIZE")
    return im
def clip_receipt(out,name,head,source,render,frames):
    p=out/"clip.mp4";info=ffprobe(p,frames)
    receipt={"schema":"ghats-native-clip/v1","scene":name,"head_sha":head,"source_id":SOURCE_ID,
             "approved_transcript_sha256":TRANSCRIPT_SHA,"source_manifest_blob":PINNED_MANIFEST,
             "native_mechanism_blob":PINNED_MECHANISM,"source":source,"renderer":render,
             **info,"clip_sha256":hash_file(p),"clip_bytes":p.stat().st_size,
             "actual_voice":False,"publication_authorized":False,"visual_timing":"native clip; final speech alignment not performed"}
    json_write(out/"receipt.json",receipt)
    return receipt
def render(name,out,head):
    need(name in SCENES and isinstance(head,str) and len(head)==40 and all(c in "0123456789abcdef" for c in head),"SCENE_SCOPE")
    need(not out.exists(),"OUTPUT_EXISTS");m=manifest();out.mkdir(parents=True)
    p=out/"clip.mp4"
    if name=="regional-context":
        # Exactly pinned public elevation bytes; no private Library input, credentials, boundary data or assets.
        tiles={k:terrain.tile_bytes(k) for k in terrain.PINNED}
        frame,receipt=terrain.build_renderer(tiles);frames=144
        source={"official_fact_url":m["official_url"],"regional_dem":receipt,"section_index":0}
        engine="original perspective-projected measured height mesh, regional physical context only"
    else:
        from social_previews.exams_rain_shadow_20270102 import renderer
        index=int(name[-2:])-1
        renderer.durations=(12,12,12,12)
        frame=lambda t:renderer.render_frame(index,t)
        frames=288;source={"section_index":index,"visual":m["sections"][index]["visual"],
                           "official_fact_url":m["official_url"],
                           "limitation":"illustrative original mechanism cross-section; not a measured map or weather simulation"}
        engine="reviewed original native procedural 3D cross-section, source-specific"
    encode(p,frames,frame)
    r=clip_receipt(out,name,head,source,engine,frames)
    print(json.dumps({k:r[k] for k in ("scene","frame_count","duration_seconds","clip_sha256","clip_bytes","actual_voice")},ensure_ascii=False))
def validate_single(root,name,head):
    m=manifest();folder=root/name
    need(folder.is_dir() and {p.name for p in folder.iterdir()}=={"clip.mp4","receipt.json"},"ARTIFACT_MEMBERS")
    rp=folder/"receipt.json";path=folder/"clip.mp4"
    need(rp.is_file() and not rp.is_symlink() and rp.stat().st_size<30000 and path.is_file() and not path.is_symlink() and 0<path.stat().st_size<50_000_000,"ARTIFACT_SIZE")
    r=json.loads(rp.read_text())
    n=144 if name=="regional-context" else 288
    need(r["schema"]=="ghats-native-clip/v1" and r["scene"]==name and r["head_sha"]==head and
         r["source_id"]==SOURCE_ID and r["approved_transcript_sha256"]==TRANSCRIPT_SHA and r["source_manifest_blob"]==PINNED_MANIFEST and
         r["native_mechanism_blob"]==PINNED_MECHANISM and r["clip_sha256"]==hash_file(path) and r["clip_bytes"]==path.stat().st_size and
         r["actual_voice"] is False and r["publication_authorized"] is False, "CLIP_RECEIPT_DRIFT")
    q=ffprobe(path,n)
    need(all(r[k]==v for k,v in q.items()),"CLIP_METADATA_DRIFT")
    if name=="regional-context":
        expected=[{"tile":k,"url":terrain.URL+k+".png","sha256":v[0],"bytes":v[1]} for k,v in terrain.PINNED.items()]
        need(r["source"]["regional_dem"]["tiles"]==expected and r["source"]["section_index"]==0,"MAP_SOURCE_DRIFT")
    else:
        i=int(name[-2:])-1
        need(r["source"]["section_index"]==i and r["source"]["visual"]==m["sections"][i]["visual"],"SECTION_DRIFT")
    return r,path
def aggregate(root,out,head):
    need(root.is_dir() and {p.name for p in root.iterdir()}==set(SCENES) and not out.exists(),"CLIP_SET_DRIFT")
    results=[]
    for name in SCENES:
        r,path=validate_single(root,name,head);results.append((r,path))
    out.mkdir(parents=True)
    # Actual decoded initial/mid/final frames. One row per clip; no enlarged crop.
    thumbw,thumbh=180,320;sheet=Image.new("RGB",(3*thumbw+36,5*(thumbh+40)+26),(17,26,40));draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",16)
    for row,(r,path) in enumerate(results):
        y=row*(thumbh+40)+12
        draw.text((12,y),r["scene"]+" • "+str(r["duration_seconds"])+"s",font=font,fill=(245,246,249))
        for col,idx in enumerate((0,r["frame_count"]//2,r["frame_count"]-1)):
            im=decoded_frame(path,idx).resize((thumbw,thumbh),Image.Resampling.LANCZOS)
            sheet.paste(im,(12+col*(thumbw+6),y+25))
    sheet.save(out/"contact.jpg",quality=92)
    summary={"schema":"ghats-modular-native-scene-set/v1","head_sha":head,"source_id":SOURCE_ID,
             "approved_transcript_sha256":TRANSCRIPT_SHA,"clip_count":len(results),
             "native_duration_before_audio_seconds":sum(r["duration_seconds"] for r,_ in results),
             "native_frames_before_audio":sum(r["frame_count"] for r,_ in results),
             "clips":[r for r,_ in results],"contact_sha256":hash_file(out/"contact.jpg"),
             "actual_voice":False,"publication_authorized":False,
             "limitations":"Internal visual-only clips; regional physical map plus conceptual cross-section; no final narration, subtitles, SFX or speech-aligned timing."}
    json_write(out/"scene-set.json",summary)
    print(json.dumps({k:summary[k] for k in ("clip_count","native_duration_before_audio_seconds","native_frames_before_audio","contact_sha256","actual_voice")}))
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="action",required=True)
    r=sub.add_parser("render");r.add_argument("scene",choices=SCENES);r.add_argument("out",type=Path);r.add_argument("head")
    a=sub.add_parser("aggregate");a.add_argument("input",type=Path);a.add_argument("out",type=Path);a.add_argument("head")
    x=p.parse_args()
    if x.action=="render": render(x.scene,x.out,x.head)
    else: aggregate(x.input,x.out,x.head)
if __name__=="__main__":main()
