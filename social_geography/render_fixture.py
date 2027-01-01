"""Offline fixture only: no speech provider and no publisher imports.
Supply a 1080×1920 brand chrome raster from an approved local preview;
in production the verified brand adapter must render chrome directly.
A 53-second synthetic timing fixture and quiet gaps exercise all transitions.
The audio track contains only original planned UI effects, not speech.
"""
from pathlib import Path
import argparse,subprocess,sys
from PIL import Image
from theory_engine import *
# Later integration should import the separately reviewed social_motion module.
# Explicit import path for isolated offline fixture; no copy/provider download.
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--chrome",required=True,type=Path)
    ap.add_argument("--effects-dir",required=True,type=Path)
    ap.add_argument("--out",required=True,type=Path)
    ap.add_argument("--font-regular",required=True)
    ap.add_argument("--font-bold",required=True)
    args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(args.effects_dir.resolve()))
    from effects import Cue as MotionCue, render_effects, write_wav
    with Image.open(args.chrome) as im:art=Artwork(im.convert("RGB"),args.font_regular,args.font_bold)
    rows=load_catalog()
    montage=Image.new("RGB",(540*4,960*6))
    for j,l in enumerate(rows):
        words=[len(s["hi"].split()) for s in l["scenes"]]
        gaps=[(53*sum(words[:i])/sum(words)-.30,53*sum(words[:i])/sum(words)+.30) for i in range(1,6)]
        timing=timeline(l,53,gaps)
        stem=args.out/l["id"]
        wav=stem.with_suffix(".wav")
        write_wav(wav,render_effects(timing.seconds,[MotionCue(c.kind,c.start,c.duration) for c in timing.cues],timing.speech_intervals))
        fps=6; out=stem.with_suffix(".mp4")
        proc=subprocess.Popen(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","540x960","-r",str(fps),"-i","-","-i",str(wav),"-t","55","-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(out)],stdin=subprocess.PIPE)
        for i in range(round(timing.seconds*fps)):
            scene,progress=timing.at(i/fps)
            frame=art.render(l,scene,progress).resize((540,960),Image.Resampling.LANCZOS)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError("Offline encoding failed")
        for i in range(6):
            montage.paste(art.render(l,i,.60).resize((540,960),Image.Resampling.LANCZOS),(j*540,i*960))
        print(l["id"],"55-second fixture",len(timing.cues),"guarded cues")
    montage.resize((1080,2880)).save(args.out/"contact.png")
if __name__=="__main__":main()
