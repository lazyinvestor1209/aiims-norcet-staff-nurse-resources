"""One bounded original 3s fixture; compare native Manim and Pillow methods offline."""
from pathlib import Path
import argparse,json,subprocess,time,shutil,platform,sys,os
from PIL import Image,ImageDraw,ImageFont
import manim_adapter as a

def fixture():
    receipt=b"Original synthetic ratio fixture; 3:2 means 5 parts and A share 60%; no third-party media or copied creative assets. AI technical fixture, not production content approval."
    source=a.digest(receipt)
    obj={"schema":1,"scene_id":"ratio-smoke","template":"ratio_percent","profile":"review_smoke",
         "source":{"kind":"original_template","rights":"original_no_external_asset","receipt_sha256":source},
         "params":{"a":3,"b":2}}
    raw=a.canonical(obj);return receipt,a.validate(raw,expected_source_receipt_sha256=source,
                                                   expected_manifest_sha256=a.digest(raw),allow_smoke=True)

def pillow_baseline(p,out):
    w,h,fps,seconds=p.dimensions
    ffmpeg=shutil.which("ffmpeg");assert ffmpeg
    font_path="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    if not Path(font_path).is_file():raise RuntimeError("reviewed local font unavailable")
    def f(size):return ImageFont.truetype(font_path,size)
    path=out/"pillow-baseline.mp4";start=time.monotonic()
    pipe=subprocess.Popen([ffmpeg,"-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}",
                           "-r",str(fps),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","fast",
                           "-threads","2","-movflags","+faststart",str(path)],stdin=subprocess.PIPE)
    A,B=p.param("a"),p.param("b")
    for i in range(fps*seconds):
        t=i/fps;im=Image.new("RGB",(w,h),"#0B1322");d=ImageDraw.Draw(im)
        def center(text,y,sz=26,fill="#f0f5f8"):d.text((w//2,y),text,fill=fill,font=f(sz),anchor="mm")
        center(f"A : B = {A} : {B}",138)
        total=A+B;space=min(47,290//total);x0=(w-total*space)//2
        for j in range(total):
            x=x0+j*space;col=(56,192,181) if j<A else (231,155,65)
            if 1<=t<2 and j<A:col=(103,240,201)
            d.rounded_rectangle((x+2,230,x+space-3,276),radius=4,fill=col,outline="#e5edf0",width=1)
        center(f"A = {A}      B = {B}",300,19)
        if t>=1:center(f"Total parts = {total}",365,23)
        if t>=2:center(f"A share = {A}/{total} = {a.answer(p)}",445,23)
        pipe.stdin.write(im.tobytes())
    pipe.stdin.close()
    if pipe.wait()!=0:raise RuntimeError("Pillow baseline encoding failed")
    info=a.verify_render(path,p);info.update({"renderer":"original_pillow_baseline","render_seconds":round(time.monotonic()-start,3),
       "cue_frames":p.cue_frames,"visual_review_pending":True,"publication_allowed":False})
    return info

def contact(path,out):
    # Same decode frame indices from both outputs; no interpolation.
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",str(path),
                    "-vf","select='eq(n,12)+eq(n,36)+eq(n,60)',tile=3x1","-frames:v","1",str(out)],
                   check=True,timeout=30)

def main():
    q=argparse.ArgumentParser();q.add_argument("--output",required=True,type=Path);q.add_argument("--baseline-only",action="store_true")
    args=q.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=False)
    source,plan=fixture();(out/"source-receipt.txt").write_bytes(source);(out/"scene.json").write_bytes(plan.canonical_json)
    b=pillow_baseline(plan,out);contact(out/"pillow-baseline.mp4",out/"pillow-contact.png")
    result={"fixture":"original ratio A:B=3:2","manifest_sha256":plan.manifest_sha256,"source_receipt_sha256":plan.source_receipt_sha256,
        "python":sys.version.split()[0],"platform":platform.platform(),"pillow":b,
        "fairness_note":"Equal 360x640/24fps/3s native outputs and identical semantic fixture, but different drawing animation implementations. Timing includes encode/decode verification; no universal visual/performance superiority claim.",
        "subjective_fidelity_review_pending":True,"production_admission":False}
    if not args.baseline_only:
        result["manim"]=a.render_checked(plan.canonical_json,expected_source_receipt_sha256=plan.source_receipt_sha256,
                                        expected_manifest_sha256=plan.manifest_sha256,output_directory=out,allow_smoke=True)
        contact(out/"ratio-smoke.mp4",out/"manim-contact.png")
    else:
        result["manim"]={"status":"not executed; local dependency unavailable"}
    (out/"benchmark.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
