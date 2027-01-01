"""Offline visual-only review: NEVER a publishable narrated Reel.
No credentials, API requests, substitute narration/music, or Instagram code.
"""
from argparse import ArgumentParser
from pathlib import Path
import subprocess
from social_visuals.concept_3d import LESSONS, MotionCard, render

def preview(lesson,target,seconds=55):
    if lesson not in LESSONS or type(seconds) is not int or not 50<=seconds<=60:
        raise ValueError("Select a source-bound concept and 50–60 visual review seconds.")
    target=Path(target)
    if target.exists():raise ValueError("Preview must be fresh.")
    n=seconds*10
    count=len(LESSONS[lesson].scenes)
    size=(540,960)
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-n","-f","rawvideo","-pix_fmt","rgb24","-s","540x960","-r","10","-i","pipe:0","-an","-vf","fps=30","-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast","-crf","23","-movflags","+faststart",str(target)]
    process=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(n):
            where=(i/n)*count
            scene=min(count-1,int(where))
            progress=where-scene
            process.stdin.write(render(MotionCard(lesson,scene),progress,size).tobytes())
        process.stdin.close()
        if process.wait(timeout=30):raise RuntimeError("Visual-only preview failed.")
    except BaseException:
        process.kill();process.wait()
        target.unlink(missing_ok=True)
        raise

if __name__=="__main__":
    p=ArgumentParser(description="Silent, offline original 3D VISUAL REVIEW ONLY")
    p.add_argument("lesson",choices=LESSONS);p.add_argument("output");p.add_argument("--seconds",type=int,default=55)
    a=p.parse_args();preview(a.lesson,a.output,a.seconds)
