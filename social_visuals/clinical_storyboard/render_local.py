"""Run the actual isolated Blender clinical scene entry point.
This prototype only renders local native storyboard/motion references. It is
not yet an Instagram generation adapter or scheduled workflow.
"""
import argparse,hashlib,json,os,re,subprocess
from pathlib import Path
from .prepare_assets import PACK_BYTES,PACK_SHA,MPFB_COMMIT,ASSET_IDS,sha_file,pack_receipt
def validate_workspace(work):
 p=Path(work).resolve()
 r=json.loads((p/"asset-provenance.json").read_text())
 if r.get("pack_sha256")!=PACK_SHA or r.get("pack_bytes")!=PACK_BYTES or r.get("mpfb_commit")!=MPFB_COMMIT or set(r.get("asset_licenses",{}))!=set(ASSET_IDS):
  raise RuntimeError("CLINICAL_ASSET_PROVENANCE_MISMATCH")
 if not all(x=={"license":"CC0","author":"makehuman_system"} for x in r["asset_licenses"].values()):raise RuntimeError("CLINICAL_LICENSE_MISMATCH")
 if r!=pack_receipt(p/"system-assets.zip",p/"assets"):raise RuntimeError("CLINICAL_ASSET_RECEIPT_CHANGED")
 a=p/"assets";hashes=r.get("selected_file_sha256",{})
 if not hashes or any(not isinstance(h,str) or not re.fullmatch("[a-f0-9]{64}",h) for h in hashes.values()):raise RuntimeError("CLINICAL_FILE_PINS_REQUIRED")
 for rel,h in hashes.items():
  path=a/rel
  if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(a) or sha_file(path)!=h:raise RuntimeError("CLINICAL_ASSET_CHANGED")
 actual=subprocess.check_output(["git","-C",str(p/"mpfb2"),"rev-parse","HEAD"],text=True,timeout=20).strip()
 if actual!=MPFB_COMMIT:raise RuntimeError("CLINICAL_TOOL_CHANGED")
 ext=p/"config/blender/4.3/extensions/user_default/mpfb"
 if ext.resolve()!=p/"mpfb2/src/mpfb":raise RuntimeError("CLINICAL_EXTENSION_SCOPE")
 return p
def render(work,out,width=540,samples=24,mode="sheet",shots=None,topic="hand-hygiene-proof"):
 if topic not in ("hand-hygiene-proof","pressure-injury-proof"):raise ValueError("Unsupported held proof topic")
 p=validate_workspace(work);out=Path(out).resolve()
 if width not in (360,540,720,1080) or type(samples) is not int or not 4<=samples<=64 or mode not in ("sheet","motion-sheet","gltf-bench"):raise ValueError("Invalid proof settings")
 if out.exists():raise RuntimeError("CLINICAL_OUTPUT_ALREADY_EXISTS")
 if shots is not None and (not shots or not all(type(x) is int and 0<=x<5 for x in shots) or len(set(shots))!=len(shots)):raise ValueError("Invalid shots")
 # No application credentials or external service tokens are needed/forwarded.
 env={k:v for k,v in os.environ.items() if k in ("PATH","LANG","LC_ALL","LD_LIBRARY_PATH","DISPLAY","EGL_PLATFORM","LIBGL_ALWAYS_SOFTWARE")}
 env.update({"HOME":str(p),"XDG_CONFIG_HOME":str(p/"config"),"XDG_CACHE_HOME":str(p/"cache"),"TMPDIR":str(p/"tmp"),
   "CLINICAL_ASSETS":str(p/"assets"),"CLINICAL_OUT":str(out),"CLINICAL_WIDTH":str(width),"CLINICAL_ENGINE":"CYCLES",
   "CLINICAL_SAMPLES":str(samples),"CLINICAL_MODE":mode})
 if mode=="gltf-bench" and shots is not None and topic!="pressure-injury-proof":raise ValueError("Hand hygiene GLB benchmark supports its pinned hook shot only")
 if shots is not None:env["CLINICAL_SHOTS"]=",".join(map(str,shots))
 source=Path(__file__).with_name("room.py" if topic=="hand-hygiene-proof" else "pressure_injury_proof.py").resolve()
 expr="import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb',default_set=True,persistent=True); p="+repr(str(source))+"; exec(compile(open(p).read(),p,'exec'),{'__name__':'__main__'})"
 result=subprocess.run(["blender","-b","--factory-startup","--python-expr",expr],cwd=p,env=env,timeout=1800)
 if result.returncode!=0 or not (out/"render-receipt.json").is_file():raise RuntimeError("CLINICAL_RENDER_FAILED")
 receipt=json.loads((out/"render-receipt.json").read_text())
 if mode=="gltf-bench":
  asset=out/"clinical-shot.glb"
  if not asset.is_file() or receipt.get("mode")!="rigged_gltf_benchmark" or receipt.get("duration_frames")!=(72 if topic=="hand-hygiene-proof" else 48*len(shots) if shots is not None else 360) or receipt.get("fps")!=24 or receipt.get("preview_only") is not True or receipt.get("actual_tts") is not False or receipt.get("publication_allowed") is not False:raise RuntimeError("CLINICAL_GLB_RECEIPT_INVALID")
  receipt["asset_sha256"]=sha_file(asset);(out/"render-receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n");return receipt
 names=sorted(out.glob("shot-*.png"));expected=(len(shots) if shots is not None else 5)*(2 if mode=="motion-sheet" else 1)
 if len(names)!=expected or receipt.get("native")!=[width,width*16//9] or receipt.get("preview_only") is not True or receipt.get("actual_tts") is not False or receipt.get("publication_allowed") is not False:raise RuntimeError("CLINICAL_RENDER_RECEIPT_INVALID")
 receipt["frame_sha256"]={x.name:sha_file(x) for x in names}
 (out/"render-receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
 return receipt
def main():
 a=argparse.ArgumentParser();a.add_argument("workspace",type=Path);a.add_argument("out",type=Path);a.add_argument("--width",type=int,default=540);a.add_argument("--samples",type=int,default=24);a.add_argument("--mode",choices=("sheet","motion-sheet","gltf-bench"),default="sheet");a.add_argument("--shots",type=int,nargs="+");a.add_argument("--topic",choices=("hand-hygiene-proof","pressure-injury-proof"),default="hand-hygiene-proof");v=a.parse_args()
 print(json.dumps(render(v.workspace,v.out,v.width,v.samples,v.mode,v.shots,v.topic),indent=2))
if __name__=="__main__":main()

