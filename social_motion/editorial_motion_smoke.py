"""Render and decode a small original 2D SFX-only storyboard, no provider."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path
from editorial_motion import render_frame,validate_story,cue_plan
from test_editorial_motion import sample
from cinematic_mix import mix,write_wav,metrics
from PIL import Image,ImageChops
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)
    b=sample();validate_story("science",b);fps=24; frames=a.out/"frames";frames.mkdir();n=0;start=time.perf_counter()
    for beat in b:
        count=round(beat.seconds*fps)
        for i in range(count):
            render_frame(beat,i/fps).save(frames/f"{n:04d}.png");n+=1
    elapsed=time.perf_counter()-start
    audio,gain=mix(12,cue_plan(b));write_wav(a.out/"sfx.wav",audio)
    mp4=a.out/"editorial-SFX-only-REVIEW.mp4"
    subprocess.run(["ffmpeg","-v","error","-n","-framerate","24","-i",str(frames/"%04d.png"),
      "-i",str(a.out/"sfx.wav"),"-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k",
      "-movflags","+faststart","-t","12",str(mp4)],check=True,timeout=90)
    r=subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(mp4)],timeout=20)
    j=json.loads(r);v=next(s for s in j["streams"] if s["codec_type"]=="video");audi=next(s for s in j["streams"] if s["codec_type"]=="audio")
    assert (v["width"],v["height"],int(v["nb_frames"]),v["r_frame_rate"])==(360,640,n,"24/1")
    assert audi["codec_name"]=="aac" and audi["channels"]==2 and abs(float(j["format"]["duration"])-12)<.1
    contact=Image.new("RGB",(360*3,640*2))
    for i in range(6):
        destination=a.out/f"decoded-{i}.png"
        subprocess.run(["ffmpeg","-v","error","-ss",str(i*2+1.5),"-i",str(mp4),"-frames:v","1",str(destination)],check=True,timeout=15)
        with Image.open(destination) as image:
            assert image.size==(360,640);contact.paste(image,(i%3*360,i//3*640))
    contact.save(a.out/"decoded-contact.png")
    result={"native_2d_only":True,"actual_voice_present":False,"music":False,
            "render_seconds":elapsed,"frames":n,"fps":fps,"duration":12,"size":[360,640],
            "mp4_sha256":sha(mp4),"sfx_sha256":sha(a.out/"sfx.wav"),"decoded_contact_sha256":sha(a.out/"decoded-contact.png"),
            "six_decoded_frames":True,"metrics":metrics(audio),"publish_authorized":False,
            "visual_listening_review_pending":True}
    (a.out/"receipt.json").write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
