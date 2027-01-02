"""PR-only hosted CPU scene rasterization and durable visual artifact assembly.
No provider, credentials, TTS, publication, schedule, or music.
"""
from __future__ import annotations
import argparse,hashlib,json,math,subprocess,time
from pathlib import Path
FPS=24
SHOT_SECONDS=10
COUNT=FPS*SHOT_SECONDS
WIDTH=720
HEIGHT=1280
SOURCE="nursing-pressure-injury-evergreen-v1"
def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(131072),b""):h.update(b)
    return h.hexdigest()
def sample_time(shot,frame):
    if not 0<=shot<5 or not 0<=frame<COUNT:raise ValueError("bounded five-shot timeline")
    # Each segment of the actual 240-frame 24fps GLB is a separate camera/pose track.
    return (shot*48+1+47*(frame/(COUNT-1)))/24
def probe(path):
    raw=subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)])
    return json.loads(raw)
def verify_video(path,count):
    p=probe(path)
    streams=p["streams"]
    if len(streams)!=1 or streams[0]["codec_type"]!="video":raise RuntimeError("visual-stage only expected")
    v=streams[0]
    if (v["codec_name"],v["width"],v["height"],v["r_frame_rate"],int(v["nb_frames"]))!=("h264",WIDTH,HEIGHT,"24/1",count):raise RuntimeError("native profile mismatch")
    if abs(float(p["format"]["duration"])-count/FPS)>.05:raise RuntimeError("duration mismatch")
    subprocess.run(["ffmpeg","-hide_banner","-v","error","-xerror","-i",str(path),"-f","null","-"],check=True,timeout=180)
    return p
def validate_glb(root):
    r=json.loads((root/"render-receipt.json").read_text())
    asset=root/"clinical-shot.glb"
    if (r.get("duration_frames"),r.get("fps"),r.get("preview_only"),r.get("actual_tts"),r.get("publication_allowed"))!=(240,24,True,False,False):
        raise RuntimeError("exact five-shot held GLB required")
    if r.get("asset_sha256")!=sha(asset):raise RuntimeError("GLB digest mismatch")
    return asset,r
def render(root,out,shot,head):
    from .gltf_egl import GLB,Raster
    if not 0<=shot<5:raise ValueError("bounded shot")
    asset,glb_receipt=validate_glb(root)
    out.mkdir(exist_ok=False,parents=True)
    start=time.monotonic();r=Raster(GLB(asset),WIDTH);load=time.monotonic()-start
    if (r.w,r.h)!=(WIDTH,HEIGHT) or not any(q in str(r.renderer).lower() for q in ("llvmpipe","softpipe")):raise RuntimeError("software EGL native render required")
    hashes=set();samples=[];times=[];video=out/"shot.mp4"
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{r.w}x{r.h}","-r",str(FPS),"-i","pipe:0","-an","-c:v","libx264","-threads","2","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",str(video)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for n in range(COUNT):
            st=time.monotonic();im=r.render(sample_time(shot,n));raw=im.tobytes()
            hashes.add(hashlib.sha256(raw).hexdigest())
            if n in (0,COUNT//2,COUNT-1):
                p=out/f"frame-{n:03d}.png";im.save(p)
                samples.append({"frame":n,"sha256":sha(p)})
            proc.stdin.write(raw);times.append(time.monotonic()-st)
            if n%60==0:print(f"Native shot {shot}: {n}/{COUNT}",flush=True)
        proc.stdin.close()
        if proc.wait(timeout=120):raise RuntimeError("encoder failed")
    except BaseException:
        proc.kill();proc.wait();raise
    p=verify_video(video,COUNT)
    if len(hashes)<2:raise RuntimeError("unexpected static native shot")
    (out/"ffprobe.json").write_text(json.dumps(p,indent=2)+"\n")
    receipt={"source_identity":SOURCE,"head_sha":head,"shot":shot,"native":[WIDTH,HEIGHT],"fps":FPS,"frames":COUNT,"unique_raw_frames":len(hashes),"duration_seconds":SHOT_SECONDS,"renderer":r.renderer,"glb_sha256":glb_receipt["asset_sha256"],"mp4_sha256":sha(video),"samples":samples,"load_seconds":load,"mean_frame_and_encode_seconds":sum(times)/len(times),"total_seconds":time.monotonic()-start,"full_decode_passed":True,"actual_tts":False,"publication_allowed":False,"visual_stage_only":True}
    (out/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
def assemble(source,out,head):
    from PIL import Image,ImageDraw,ImageFont
    out.mkdir(exist_ok=False,parents=True);records=[];videos=[];frames=[]
    for i in range(5):
        candidates=[p.parent for p in source.rglob("receipt.json") if json.loads(p.read_text()).get("shot")==i]
        if len(candidates)!=1:raise RuntimeError(f"shot {i}: missing or duplicate artifact")
        d=candidates[0];r=json.loads((d/"receipt.json").read_text());v=d/"shot.mp4"
        if r.get("head_sha")!=head or r.get("source_identity")!=SOURCE or r.get("mp4_sha256")!=sha(v) or r.get("full_decode_passed") is not True or r.get("visual_stage_only") is not True or r.get("publication_allowed") is not False:raise RuntimeError("artifact provenance mismatch")
        verify_video(v,COUNT);records.append(r);videos.append(v.resolve())
        for sm in r["samples"]:
            p=d/f"frame-{sm['frame']:03d}.png"
            if sha(p)!=sm["sha256"]:raise RuntimeError("sample hash mismatch")
            frames.append((i,sm["frame"],p))
    if len({r["glb_sha256"] for r in records})!=1:raise RuntimeError("mixed GLB scene inputs")
    concat=out/"concat.txt"
    if any("'" in str(v) for v in videos):raise ValueError("unexpected artifact path")
    concat.write_text("".join(f"file '{v}'\n" for v in videos))
    final=out/"pressure-injury-five-shot-visual-stage.mp4"
    subprocess.run(["ffmpeg","-hide_banner","-v","error","-f","concat","-safe","0","-i",str(concat),"-c","copy","-movflags","+faststart",str(final)],check=True,timeout=120)
    p=verify_video(final,COUNT*5)
    sheet=Image.new("RGB",(720,5*444),"#eef4f5");d=ImageDraw.Draw(sheet);font=ImageFont.load_default()
    titles=["Bedside setup","Heel contact","Qualitative mechanism","Whole-patient risk","Assessment payoff"]
    for i,n,path in frames:
        im=Image.open(path).convert("RGB");im.thumbnail((230,408))
        x=5+240*(0 if n==0 else 1 if n==COUNT//2 else 2);y=23+444*i
        sheet.paste(im,(x,y));d.text((x,y+410),f"Frame {n}",font=font,fill="#17343a")
        if n==0:d.text((5,y-16),titles[i],font=font,fill="#17343a")
    sheet.save(out/"contact-sheet.jpg",quality=94)
    (out/"ffprobe.json").write_text(json.dumps(p,indent=2)+"\n")
    (out/"receipt.json").write_text(json.dumps({"source_identity":SOURCE,"head_sha":head,"native":[WIDTH,HEIGHT],"fps":FPS,"frames":COUNT*5,"duration_seconds":5*SHOT_SECONDS,"asset_sha256":records[0]["glb_sha256"],"mp4_sha256":sha(final),"contact_sheet_sha256":sha(out/"contact-sheet.jpg"),"shot_receipts":records,"actual_tts":False,"publication_allowed":False,"visual_stage_only":True,"full_decode_passed":True},indent=2)+"\n")
    concat.unlink()
def main():
    a=argparse.ArgumentParser();sub=a.add_subparsers(dest="mode",required=True)
    b=sub.add_parser("render");b.add_argument("root",type=Path);b.add_argument("out",type=Path);b.add_argument("shot",type=int);b.add_argument("head")
    b=sub.add_parser("assemble");b.add_argument("source",type=Path);b.add_argument("out",type=Path);b.add_argument("head")
    v=a.parse_args()
    if len(v.head)!=40 or any(c not in "0123456789abcdef" for c in v.head):raise ValueError("exact head SHA required")
    if v.mode=="render":render(v.root,v.out,v.shot,v.head)
    else:assemble(v.source,v.out,v.head)
if __name__=="__main__":main()
