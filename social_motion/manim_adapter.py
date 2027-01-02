"""Held opt-in native Manim CE adapter. No provider/network or executable scene input."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any

MANIM_VERSION = "0.19.0"
SCHEMA = 1
MAX_BYTES = 8192
HEX = re.compile(r"^[0-9a-f]{64}$")
NAME = re.compile(r"^[a-z][a-z0-9_-]{2,59}$")
PROFILES = {"native": (720,1280,24,6), "review_smoke": (360,640,24,3)}
TEMPLATES = ("ratio_percent", "speed_distance_time", "client_api_db")
CUES = ("establish", "demonstrate", "reveal")

class Rejected(ValueError):
    """Input or artifact fails an explicit closed gate."""

@dataclass(frozen=True)
class Plan:
    scene_id: str
    template: str
    profile: str
    source_receipt_sha256: str
    params: tuple[tuple[str, int], ...]
    manifest_sha256: str
    canonical_json: bytes

    @property
    def dimensions(self): return PROFILES[self.profile]
    @property
    def cue_frames(self):
        _,_,fps,duration=self.dimensions
        return tuple((name,i*fps*duration//3) for i,name in enumerate(CUES))
    def param(self,key): return dict(self.params)[key]

def exact_object(value, keys):
    if type(value) is not dict or set(value)!=set(keys):
        raise Rejected("unexpected/missing object fields")
    return value

def bounded_int(value,lo,hi):
    if type(value) is not int or not lo<=value<=hi:
        raise Rejected("integer outside supported range")
    return value

def digest(data: bytes)->str:
    return hashlib.sha256(data).hexdigest()

def canonical(value:Any)->bytes:
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")

def parse_json(raw:bytes):
    if type(raw) is not bytes or len(raw)>MAX_BYTES:
        raise Rejected("manifest too large")
    def no_duplicates(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise Rejected("duplicate JSON key")
            d[k]=v
        return d
    try:
        return json.loads(raw.decode("utf8"),object_pairs_hook=no_duplicates,
                          parse_constant=lambda x: (_ for _ in ()).throw(Rejected("nonfinite value")))
    except (UnicodeError, json.JSONDecodeError, RecursionError, ValueError) as exc:
        raise Rejected("invalid JSON") from exc

def validate(raw: bytes, *, expected_source_receipt_sha256: str,
             expected_manifest_sha256: str, allow_smoke=False)->Plan:
    """Trusted caller independently verifies receipt/manifest rights and semantic review.
    The manifest cannot grant its own source approval. Digests bind exact canonical input.
    """
    obj=exact_object(parse_json(raw),("schema","scene_id","template","profile","source","params"))
    if type(obj["schema"]) is not int or obj["schema"]!=SCHEMA:
        raise Rejected("unsupported schema")
    if type(obj["scene_id"]) is not str or NAME.fullmatch(obj["scene_id"]) is None:
        raise Rejected("invalid scene ID")
    if type(obj["template"]) is not str or obj["template"] not in TEMPLATES:
        raise Rejected("unregistered template")
    if type(obj["profile"]) is not str or obj["profile"] not in PROFILES or (obj["profile"]=="review_smoke" and not allow_smoke):
        raise Rejected("profile not allowed")
    src=exact_object(obj["source"],("kind","rights","receipt_sha256"))
    if src["kind"]!="original_template" or src["rights"]!="original_no_external_asset":
        raise Rejected("only reviewed original template scenes are supported")
    for check in (src["receipt_sha256"],expected_source_receipt_sha256,expected_manifest_sha256):
        if type(check) is not str or HEX.fullmatch(check) is None:
            raise Rejected("invalid trusted digest")
    if src["receipt_sha256"]!=expected_source_receipt_sha256:
        raise Rejected("unapproved source receipt")
    template=obj["template"]
    if template=="ratio_percent":
        p=exact_object(obj["params"],("a","b"))
        a,b=bounded_int(p["a"],1,12),bounded_int(p["b"],1,12)
        if a+b>16: raise Rejected("ratio too large for mobile display")
        # Exact answer, no rounding ambiguity or externally supplied answer.
        if (100*a)%(a+b): raise Rejected("noninteger percentage requires a new reviewed template")
        params=(("a",a),("b",b))
    elif template=="speed_distance_time":
        p=exact_object(obj["params"],("metres","seconds"))
        m,s=bounded_int(p["metres"],2,120),bounded_int(p["seconds"],1,20)
        if m%s or m//s>40: raise Rejected("noninteger/too large speed")
        params=(("metres",m),("seconds",s))
    else:
        exact_object(obj["params"],())
        params=()
    data=canonical(obj);actual=digest(data)
    if actual!=expected_manifest_sha256: raise Rejected("manifest digest mismatch")
    return Plan(obj["scene_id"],template,obj["profile"],src["receipt_sha256"],params,actual,data)

def answer(p: Plan)->str:
    if p.template=="ratio_percent":
        a,b=p.param("a"),p.param("b");return f"{100*a//(a+b)}%"
    if p.template=="speed_distance_time": return f'{p.param("metres")//p.param("seconds")} m/s'
    return "Example response"

def safe_env(home:Path,manifest:Path,plan:Plan):
    # No credentials inherited, no network requested. Trusted installed package only.
    env={"PATH":os.defpath,"HOME":str(home),"TMPDIR":str(home),"LANG":"C.UTF-8",
         "LC_ALL":"C.UTF-8","PYTHONNOUSERSITE":"1","JUSTMOCK_MANIM_PLAN":str(manifest),
         "JUSTMOCK_MANIM_MANIFEST_SHA":plan.manifest_sha256,
         "JUSTMOCK_MANIM_SOURCE_SHA":plan.source_receipt_sha256,
         "JUSTMOCK_MANIM_SMOKE":"1" if plan.profile=="review_smoke" else "0"}
    return env

def verify_render(path:Path,plan:Plan,ffprobe:str="ffprobe"):
    w,h,fps,duration=plan.dimensions
    c=subprocess.run([ffprobe,"-v","error","-show_streams","-show_format","-of","json",str(path)],
                     check=True,capture_output=True,text=True,timeout=20)
    o=json.loads(c.stdout);streams=o.get("streams",[])
    if len(streams)!=1 or streams[0].get("codec_type")!="video":
        raise Rejected("silent single-video artifact required")
    s=streams[0]
    if (s.get("codec_name"),s.get("width"),s.get("height"),s.get("avg_frame_rate"),s.get("pix_fmt"))!=("h264",w,h,f"{fps}/1","yuv420p"):
        raise Rejected("wrong video dimensions/codec/fps/pixel format")
    if int(s.get("nb_frames",0))!=fps*duration or abs(float(s.get("duration",0))-duration)>1/fps:
        raise Rejected("unexpected duration or frame count")
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg: raise Rejected("ffmpeg missing")
    subprocess.run([ffmpeg,"-nostdin","-v","error","-xerror","-i",str(path),"-f","null","-"],
                   check=True,capture_output=True,timeout=45)
    return {"bytes":path.stat().st_size,"sha256":digest(path.read_bytes()),"width":w,"height":h,
            "fps":fps,"frames":fps*duration,"seconds":duration,"audio_streams":0,
            "full_decode":True,"codec":"h264","pixel_format":"yuv420p"}

def render_checked(raw:bytes,*,expected_source_receipt_sha256:str,expected_manifest_sha256:str,
                   output_directory:Path, allow_smoke=False):
    plan=validate(raw,expected_source_receipt_sha256=expected_source_receipt_sha256,
                  expected_manifest_sha256=expected_manifest_sha256,allow_smoke=allow_smoke)
    try: installed=importlib.metadata.version("manim")
    except importlib.metadata.PackageNotFoundError as exc: raise Rejected("Manim CE not installed; held, no fallback") from exc
    if installed!=MANIM_VERSION: raise Rejected("unreviewed Manim CE version")
    ffprobe=shutil.which("ffprobe")
    if not ffprobe: raise Rejected("ffprobe missing")
    out=Path(output_directory).resolve(strict=True)
    if not out.is_dir(): raise Rejected("trusted output directory missing")
    final=out/(plan.scene_id+".mp4");receipt=out/(plan.scene_id+".receipt.json")
    if final.exists() or receipt.exists() or final.is_symlink() or receipt.is_symlink():
        raise Rejected("refuse overwrite")
    scene=Path(__file__).resolve().with_name("manim_native_scene.py")
    w,h,fps,duration=plan.dimensions
    start=time.monotonic()
    with tempfile.TemporaryDirectory(prefix="manim-held-",dir=out) as td:
        tmp=Path(td); manifest=tmp/"scene.json";manifest.write_bytes(plan.canonical_json)
        env=safe_env(tmp,manifest,plan)
        # Fixed program and argument grammar. No arbitrary Python/scene path, CLI flags, shell, fonts, TeX, URL or assets from the manifest.
        cmd=[sys.executable,"-m","manim","--renderer","cairo","--disable_caching","--format","mp4",
             "-r",f"{w},{h}","--fps",str(fps),"--media_dir",str(tmp/"media"),"-o","review",
             str(scene),"HeldNativeScene"]
        try: prop=subprocess.run(cmd,cwd=tmp,env=env,check=True,capture_output=True,text=True,timeout=120)
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as exc:
            raise Rejected("Manim render failed; no replacement or publication") from exc
        candidates=[p for p in (tmp/"media").rglob("review.mp4") if p.is_file() and not p.is_symlink()]
        if len(candidates)!=1: raise Rejected("unexpected render output")
        media=candidates[0]
        if not media.resolve().is_relative_to(tmp.resolve()): raise Rejected("output escaped temp")
        info=verify_render(media,plan,ffprobe=ffprobe)
        info.update({"scene_id":plan.scene_id,"template":plan.template,"profile":plan.profile,
                     "manifest_sha256":plan.manifest_sha256,"source_receipt_sha256":plan.source_receipt_sha256,
                     "manim_version":installed,"renderer":"manim_ce_cairo","render_seconds":round(time.monotonic()-start,3),
                     "cue_frames":plan.cue_frames,"cue_status":"visual_only_not_narration_alignment",
                     "visual_review_pending":True,"publication_allowed":False})
        # Exclusive writes, no replacing an existing reviewed artifact.
        with final.open("xb") as f,media.open("rb") as s: shutil.copyfileobj(s,f)
        with receipt.open("x",encoding="utf8") as f: json.dump(info,f,indent=2)
    return info

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest",type=Path);cli.add_argument("--source-sha",required=True)
    cli.add_argument("--manifest-sha",required=True);cli.add_argument("--output",required=True,type=Path)
    cli.add_argument("--allow-smoke",action="store_true")
    a=cli.parse_args()
    if a.manifest.stat().st_size>MAX_BYTES: raise Rejected("manifest too large")
    print(json.dumps(render_checked(a.manifest.read_bytes(),expected_source_receipt_sha256=a.source_sha,
             expected_manifest_sha256=a.manifest_sha,output_directory=a.output,allow_smoke=a.allow_smoke),indent=2))

if __name__=="__main__": main()
