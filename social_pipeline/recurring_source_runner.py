"""Actual source-only native motion proof on a read-only admitted runner."""
import datetime as dt,json,os,shutil,subprocess,sys
from pathlib import Path
from social_pipeline import recurring_generation as r,generation_preview as g,recurring_runtime_bridge as bridge
from social_pipeline.catalog_scene_director import verify_catalog_direction
from social_pipeline.recurring_source_release import load_gate,bundle,output,hash_file,need,strict_json,ROOT,UTC
def native_motion(candidate,out):
    m=candidate.manifest;indices=verify_catalog_direction(m,candidate.receipt);fps=24;count=48*len(indices);need(1<=len(indices)<=10,"SCENE_COUNT")
    video=out/"native-preview.mp4"
    proc=subprocess.Popen(["ffmpeg","-v","error","-n","-f","rawvideo","-pix_fmt","rgb24","-s","720x1280","-r","24","-i","pipe:0","-an","-c:v","libx264","-threads","2","-preset","veryfast","-crf","22","-pix_fmt","yuv420p","-movflags","+faststart",str(video)],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for i in indices:
            for j in range(48):
                im=candidate.frame(i,j/47);need(im.size==(720,1280),"NATIVE_FRAME_SIZE")
                proc.stdin.write(im.convert("RGB").tobytes())
        proc.stdin.close();need(proc.wait(timeout=120)==0,"NATIVE_ENCODE")
    except BaseException:
        if proc.poll() is None:proc.kill();proc.wait()
        raise
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams","-of","json",str(video)],timeout=120))
    streams=probe["streams"];need(len(streams)==1 and streams[0]["codec_type"]=="video" and streams[0]["codec_name"]=="h264" and streams[0]["width"]==720 and streams[0]["height"]==1280 and int(streams[0]["nb_read_frames"])==count,"NATIVE_VIDEO_PROBE")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(video),"-f","null","-"],check=True,timeout=120)
    g.write_json(out/"native-preview-receipt.json",{"actual_native_frames":count,"fps":fps,"dimensions":[720,1280],"seconds":count/fps,"decoded_full":True,"video_sha256":hash_file(video),"actual_audio":False,"mode":"actual-source-only-short-motion-proof","publication_authorized":False})
def source_read_admitted(account,now,token,admission,reader=bridge.actual_source_read):
    # Both possible dynamic import targets must be admitted and byte-pinned
    # before source selector sees authenticated read-only token. A post-call
    # catalog check alone would be too late for fallback import execution.
    possible={g.ADAPTERS.get(account),g.FALLBACKS.get(account)}
    need(None not in possible and possible.issubset(set(admission["candidate_modules"])),"SOURCE_SELECTOR_TARGET_NOT_ADMITTED")
    return reader(account,now,token)
def main():
    i,a,slot=load_gate();env=os.environ;event=strict_json(Path(env["GITHUB_EVENT_PATH"]).read_bytes());now=dt.datetime.now(UTC)
    release=r.Release(i["account"],dt.datetime.fromisoformat(a["release_at"]),i["head"],i["contract_sha256"],i["schedule_sha256"],i["route_map_sha256"],i["issue_id"])
    intent,verified_slot,_,_=bridge.authorize_event(env,event,release,now);need(verified_slot==slot,"RUNTIME_GATE_DRIFT")
    token=env.pop("SOURCE_READ_TOKEN","");candidate,receipt=source_read_admitted(intent.account,now,token,a)
    need(candidate.receipt["catalog"] in a["candidate_modules"],"CANDIDATE_NOT_IN_RELEASE")
    commit,used,ledger=g.read_ledger(intent.account,token);need(commit==receipt["ledger_commit"],"SOURCE_LEDGER_DRIFT")
    root=Path(sys.argv[1]);root.mkdir(exist_ok=False);work=root/"work";work.mkdir();out=root/"bundle";out.mkdir()
    r.prepare_nominal(intent,release,now,(candidate,),ledger,work)
    for name in ("source.json","manifest.json","visual.json","stage-summary.json"):shutil.copyfile(work/name,out/name)
    for p in sorted(work.glob("scene-*.png")):shutil.copyfile(p,out/p.name)
    native_motion(candidate,out)
    g.require_unchanged_ledger(intent.account,token,commit,used)
    bundle(out,i,slot,env["GITHUB_RUN_ID"],commit,candidate.receipt)
    output("bundle_sha",hash_file(out/"bundle.json"))
    print("Actual official source and native motion preview ready; no narration, no publication.")
if __name__=="__main__":
    try:main()
    except Exception as e:
        import re
        message=str(e);print(message if re.fullmatch("[A-Z0-9_]{1,100}",message) else "SOURCE_NATIVE_HELD",file=sys.stderr);sys.exit(1)
