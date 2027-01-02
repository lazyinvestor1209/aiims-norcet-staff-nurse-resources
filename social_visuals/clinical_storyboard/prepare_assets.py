"""Explicit isolated setup for source-reviewed CC0 human storytelling assets.
No paid API or account, no modification to user Blender profile, no main assets.
The renderer separately consumes this exact pack; it does not fetch at runtime.
"""
from __future__ import annotations
import argparse,hashlib,json,os,re,stat,subprocess,zipfile
from pathlib import Path
from urllib import request
MPFB_URL="https://github.com/makehumancommunity/mpfb2.git"
MPFB_TAG="v2.0.15";MPFB_COMMIT="f4f4f1ffa8203585730a7ce433b66738777ba168"
PACK_URL="https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip"
PACK_SHA="b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107"
PACK_BYTES=280737770
ASSET_IDS=("young_asian_female","middleage_asian_male","high-poly","brown","eyebrow001","eyelashes01","ponytail01","short04","female_casualsuit01","male_casualsuit04","shoes04")
FOLDERS=("skins/young_asian_female/","skins/middleage_asian_male/","eyes/high-poly/","eyes/materials/","eyebrows/eyebrow001/","eyelashes/eyelashes01/","hair/ponytail01/","hair/short04/","clothes/female_casualsuit01/","clothes/male_casualsuit04/","clothes/shoes04/")
def sha_file(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as f:
  for b in iter(lambda:f.read(131072),b""):h.update(b)
 return h.hexdigest()
def verify_pack(path):
 p=Path(path)
 if p.is_symlink() or not p.is_file() or p.stat().st_size!=PACK_BYTES or sha_file(p)!=PACK_SHA:raise RuntimeError("CC0_PACK_PIN_MISMATCH")
def pack_receipt(path,out,*,extract=False):
 verify_pack(path);out=Path(out)
 if extract:out.mkdir(exist_ok=False)
 elif not out.is_dir():raise RuntimeError("CC0_ASSET_DIRECTORY_MISSING")
 hashes={};manifest={}
 with zipfile.ZipFile(path) as z:
  records=json.loads(z.read("packs/makehuman_system_assets.json"))
  for n in ASSET_IDS:
   entry=records.get(n,{})
   if entry.get("license")!="CC0" or entry.get("author")!="makehuman_system":raise RuntimeError("CC0_ASSET_LICENSE_MISMATCH")
   manifest[n]={"license":entry["license"],"author":entry["author"]}
  total=0
  for v in z.infolist():
   n=v.filename
   if v.is_dir() or not any(n.startswith(x) for x in FOLDERS):continue
   if n.startswith("eyes/materials/") and Path(n).name not in ("brown.mhmat","brown_eye.png","brown.thumb"):continue
   parts=Path(n).parts
   if not parts or Path(n).is_absolute() or ".." in parts or "\\" in n or stat.S_ISLNK(v.external_attr>>16):raise RuntimeError("CC0_PACK_UNSAFE_PATH")
   total+=v.file_size
   if total>100_000_000 or v.file_size>20_000_000:raise RuntimeError("CC0_ASSET_LIMIT")
   dest=out/n;data=z.read(v);expected=hashlib.sha256(data).hexdigest()
   if extract:
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("xb") as f:f.write(data)
   if not dest.is_file() or dest.is_symlink() or not dest.resolve().is_relative_to(out.resolve()) or sha_file(dest)!=expected:raise RuntimeError("CC0_ASSET_BYTES_MISMATCH")
   hashes[n]=expected
 if not hashes:raise RuntimeError("CC0_ASSET_EMPTY")
 return {"schema":1,"pack_url":PACK_URL,"pack_sha256":PACK_SHA,"pack_bytes":PACK_BYTES,"mpfb_tag":MPFB_TAG,"mpfb_commit":MPFB_COMMIT,"asset_licenses":manifest,"selected_file_sha256":hashes,"publication_allowed":False}
def prepare(workspace):
 p=Path(workspace).resolve();p.mkdir(exist_ok=False,parents=True)
 # The exact upstream tool stays out of the JustMockAI repository. Its GPL code
 # is not vendored, redistributed, or mixed into our output assets.
 subprocess.run(["git","clone","--depth","1","--branch",MPFB_TAG,MPFB_URL,str(p/"mpfb2")],check=True,timeout=180)
 actual=subprocess.check_output(["git","-C",str(p/"mpfb2"),"rev-parse","HEAD"],text=True,timeout=20).strip()
 if actual!=MPFB_COMMIT:raise RuntimeError("MPFB_COMMIT_MISMATCH")
 archive=p/"system-assets.zip"
 subprocess.run(["curl","--fail","--silent","--show-error","--proto","=https","--max-time","180","--max-filesize",str(PACK_BYTES),PACK_URL,"-o",str(archive)],check=True,timeout=190)
 receipt=pack_receipt(archive,p/"assets",extract=True)
 for name in ("config","cache","tmp"):(p/name).mkdir()
 # Blender 4.3 isolated extension location. Never touch the user's actual profile.
 ext=p/"config/blender/4.3/extensions/user_default";ext.mkdir(parents=True)
 (ext/"mpfb").symlink_to(p/"mpfb2/src/mpfb",target_is_directory=True)
 (p/"asset-provenance.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
 return receipt
def main():
 ap=argparse.ArgumentParser();ap.add_argument("workspace",type=Path);a=ap.parse_args();r=prepare(a.workspace)
 print("Explicit CC0 assets prepared; no generation/publish.",len(r["selected_file_sha256"]))
if __name__=="__main__":main()
